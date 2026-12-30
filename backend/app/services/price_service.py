"""Price service — fetches NAV/prices from Yahoo Finance, FT, Azvalor, Indexa Capital and Morningstar."""
import warnings
warnings.filterwarnings("ignore")
try:
    import pandas as pd
    warnings.filterwarnings("ignore", category=FutureWarning)
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    if hasattr(pd.errors, "Pandas4Warning"):
        warnings.filterwarnings("ignore", category=pd.errors.Pandas4Warning)
except Exception:
    pass
import asyncio
import re
import csv
import httpx
import urllib.request
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional
import logging

logger = logging.getLogger(__name__)

import sys
from pathlib import Path

# Ensure backend root is in sys.path if invoked from parent directory
_backend_dir = str(Path(__file__).resolve().parent.parent.parent)
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

try:
    from app.models import PriceCache, Transaction
    from app.database import SessionLocal
except ImportError:
    PriceCache, Transaction, SessionLocal = None, None, None

# Simple in-memory cache: {isin: {"price": float, "date": Optional[str], "ts": datetime}}
_price_cache: dict = {}
CACHE_TTL_MINUTES = 15
# Per-source timeout (seconds) so one slow/blocked website never stalls a refresh
SOURCE_TIMEOUT_SEC = 12
# Minimum gap between two forced external scrapes of the same fund
SCRAPE_THROTTLE_SEC = 30
# Max plausible daily move for a mutual fund NAV vs last known NAV (rejects bad scrapes)
MAX_NAV_JUMP = 0.15
_last_scrape: dict[str, datetime] = {}
_inflight_prices: dict[str, asyncio.Task] = {}
_inflight_history: dict[str, asyncio.Task] = {}
_shared_async_client: Optional[httpx.AsyncClient] = None


def _get_async_client() -> httpx.AsyncClient:
    global _shared_async_client
    if _shared_async_client is None or _shared_async_client.is_closed:
        _shared_async_client = httpx.AsyncClient(
            timeout=10.0,
            follow_redirects=True,
            limits=httpx.Limits(max_connections=40, max_keepalive_connections=20),
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
            },
        )
    return _shared_async_client


def _is_cache_valid(isin: str, ttl_minutes: int = CACHE_TTL_MINUTES) -> bool:
    if isin not in _price_cache:
        return False
    age = datetime.now() - _price_cache[isin]["ts"]
    return age.total_seconds() < ttl_minutes * 60


def is_nav_current(latest_date: Optional[str]) -> bool:
    """
    True when `latest_date` is already the newest NAV that can possibly be published right now,
    so scraping external sources again would be pointless.
      - NAV dated today            -> current.
      - NAV older than T-1          -> stale (must scrape).
      - NAV == T-1 (expected date)  -> current until 17:00 on business days, when same-day NAVs
                                       (dated T) may start being published.
    """
    if not latest_date:
        return False
    from datetime import date as _date
    from app.services.market_calendar import get_expected_nav_date, is_market_business_day
    today = _date.today()
    if latest_date >= today.strftime("%Y-%m-%d"):
        return True
    if latest_date < get_expected_nav_date(today):
        return False
    if not is_market_business_day(today):
        return True
    return datetime.now().hour < 17


def _recently_scraped(isin: str) -> bool:
    ts = _last_scrape.get(isin)
    return bool(ts and (datetime.now() - ts).total_seconds() < SCRAPE_THROTTLE_SEC)


async def _with_timeout(coro, seconds: int = SOURCE_TIMEOUT_SEC):
    try:
        return await asyncio.wait_for(coro, timeout=seconds)
    except Exception as e:
        return e


def preload_price_cache_from_db():
    """
    Pre-populate the in-memory _price_cache with the latest prices already stored in PriceCache.
    This guarantees that on server startup, initial price retrieval is instantaneous (<5ms)
    without needing to execute synchronous/asynchronous web scrapes against external sites.
    """
    try:
        from app.database import SessionLocal
        from app.models import PriceCache
        db = SessionLocal()
        try:
            rows = db.query(PriceCache).order_by(PriceCache.date.desc()).all()
            loaded = 0
            for r in rows:
                if r.isin and (r.isin == "TR_TRANSFER" or r.isin.startswith("TR_")):
                    continue
                if r.isin and r.price is not None and r.price > 0 and r.isin not in _price_cache:
                    _price_cache[r.isin] = {
                        "price": float(r.price),
                        "date": r.date,
                        "ts": datetime.now()
                    }
                    loaded += 1
        finally:
            db.close()
        logger.info(f"Preloaded {loaded} assets from SQLite PriceCache table into memory cache.")
    except Exception as e:
        logger.warning(f"Error preloading price cache from DB: {e}")


KNOWN_TICKERS: dict[str, str] = {
    "0192#0011": "0P0001FTQ7.F",  # Indexa Más Rentabilidad Acciones EPSV (Morningstar: 0P0001FTQ7)
    "01920011": "0P0001FTQ7.F",
    "IE00BYX5NX33": "0P0001CLDK.F",  # Fidelity MSCI World Index Fund EUR P Acc
    "LU1372006947": "0P0001AZ4D.F",  # Cobas Lux SICAV - Cobas Selection Fund P EUR Acc
    "ES0146309002": "0P0001DFE8.F",  # Horos Value Internacional FI
    "ES0140794001": "0P0001MABK.F",  # Gamma Global FI (Singular Asset Management)
    "LU1598719752": "0P0001A94B.F",  # Cobas Lux SICAV - Cobas International Fund P EUR Acc
    "LU0996182563": "0P00012PP6.F",  # Amundi Index MSCI World AE-C
    "IE00BYX5M476": "0P0001CJGK.F",  # Fidelity MSCI Emerging Markets Index Fund EUR P Acc
    "IE00BYX5NH74": "0P0001CJGR.F",  # Fidelity MSCI Japan Index Fund EUR P Acc
    "IE000ZYRH0Q7": "0P0001XF40.F",  # iShares Developed World Index (IE) S Acc EUR
    "IE00BM95B621": "0P0001LT4H.F",  # Polar Capital Global Technology Fund R Acc
    "IE00BKSBD942": "0P0001JDIB",  # Polar Capital Healthcare Opportunities Fund R USD Acc (USD -> EUR)
    "LU1623762843": "0P0001FE3K.F",  # Carmignac Portfolio Credit A EUR Acc
    "LU2145461757": "0P0001XYYU.F",  # Robeco Capital Growth - Robeco Smart Energy D EUR
    "LU0302296495": "0P00009PQ4.F",  # DNB Fund - Technology A EUR Acc
    "IE000QAZP7L2": "0P0001XF3Z.F",  # iShares Emerging Markets Index (IE) S Acc EUR
    "LU0261952682": "0P00006DA4.F",  # Fidelity Euro 50 Index Fund A-ACC-EUR
    "IE00B4ND3602": "PPFB.DE",  # iShares Physical Gold ETC (Lang & Schwarz / Xetra)
    "IE0032126645": "0P00000SUJ.F",  # Vanguard U.S. 500 Index EUR Acc
    "IE0007201266": "0P00012I6P.F",  # Vanguard Pacific ex-Japan Stock Index EUR Acc
    "FR0000989626": "0P00000LRT.F",  # Groupama Trésorerie IC
    "LU0840158819": "0P0000YW76.F",  # Storm Fund II - Storm Bond Fund RC EUR
    "US67066G1040": "NVD.DE",  # NVIDIA Corp (Lang & Schwarz / Xetra EUR)
    "IE00B5BMR087": "SXR8.DE",  # iShares Core S&P 500 UCITS ETF (Acc) (Lang & Schwarz / Xetra EUR)
    "BTC-EUR": "BTC-EUR",  # Bitcoin (Coinbase / Kraken real-time EUR)
}

LIVE_TRADED_ISINS: set[str] = {
    "IE00B4ND3602",  # iShares Physical Gold ETC
    "US67066G1040",  # NVIDIA Corp
    "IE00B5BMR087",  # iShares Core S&P 500 UCITS ETF
    "ES0000012411",  # Bonos Gobierno España 5.75% 30-Jul-2032 (LS Exchange real-time Bid + accrued coupon)
    "BTC-EUR",       # Bitcoin (Coinbase / Kraken real-time EUR)
}


def is_live_traded_asset(isin: str, ticker: Optional[str] = None) -> bool:
    """Return True ONLY for exchange-traded stocks, bonds, ETFs, and ETCs (never mutual funds or EPSVs)."""
    if not isin or isin.startswith("0192") or isin.startswith("ES011261") or isin == TR_CASH_ISIN:
        return False
    if isin in LIVE_TRADED_ISINS:
        return True
    eff_ticker = KNOWN_TICKERS.get(isin) or ticker
    if not eff_ticker or eff_ticker.startswith("0P000") or eff_ticker == isin:
        return False
    return eff_ticker.endswith((".DE", ".L", ".AS", ".PA", ".MC"))
# Mutual funds whose official NAV is quoted in USD (must be converted to EUR using EURUSD=X)
USD_DENOMINATED_ISINS: set[str] = {
    "IE00BKSBD942",  # Polar Capital Healthcare Opportunities Fund R USD Acc
}
# Portals that explicitly filter/return EUR-converted NAVs (do NOT divide by EUR/USD again).
# NOTE: finect, ft, investing, yahoo, myinvestor, ariva return the fund's native share-class currency (USD for USD funds).
EUR_ALREADY_SOURCES: set[str] = {"onvista", "quefondos", "comdirect"}
_eurusd_cache: dict[str, tuple[datetime, dict[str, float]]] = {}


def _sync_fetch_eurusd_map(period: str = "1mo") -> dict[str, float]:
    """Fetch EUR/USD closing rates keyed by YYYY-MM-DD."""
    try:
        hist = yf.Ticker("EURUSD=X").history(period=period)
        if not hist.empty:
            return {
                str(idx.date()): float(row["Close"])
                for idx, row in hist.iterrows()
                if float(row["Close"]) > 0
            }
    except Exception as e:
        logger.warning(f"EURUSD=X fetch error ({period}): {e}")
    return {}


async def _get_eurusd_rate(target_date: Optional[str] = None) -> Optional[float]:
    """Return EUR/USD exchange rate for target_date (or latest available close), cached 15 min."""
    now = datetime.now()
    cached = _eurusd_cache.get("1mo")
    if cached and (now - cached[0]).total_seconds() < 900 and cached[1]:
        rates = cached[1]
    else:
        rates = await asyncio.to_thread(_sync_fetch_eurusd_map, "1mo")
        if rates:
            _eurusd_cache["1mo"] = (now, rates)
    if not rates:
        return None
    if target_date and target_date in rates:
        return rates[target_date]
    sorted_dates = sorted(rates.keys())
    if target_date:
        prior = [d for d in sorted_dates if d <= target_date]
        if prior:
            return rates[prior[-1]]
    return rates[sorted_dates[-1]]


def get_previous_business_date() -> str:
    """Return the most recent completed market business date (skipping weekends and TARGET2 holidays)."""
    from app.services.market_calendar import get_expected_nav_date
    return get_expected_nav_date()


def _normalize_business_date(d_str: str) -> str:
    """Normalize any weekend date to the preceding Friday (funds do not liquidate on weekends)."""
    try:
        dt = datetime.strptime(d_str, "%Y-%m-%d").date()
        if dt.weekday() == 5:  # Saturday -> Friday
            return (dt - timedelta(days=1)).strftime("%Y-%m-%d")
        elif dt.weekday() == 6:  # Sunday -> Friday
            return (dt - timedelta(days=2)).strftime("%Y-%m-%d")
    except Exception:
        pass
    return d_str


def _map_morningstar_to_indexa_date(ms_date_str: str) -> str:
    """
    Morningstar publishes EPSV valuations under market trade date T (e.g. Monday 26-10),
    whereas Indexa Capital settles and dates them on the next business day T+1 (e.g. Tuesday 27-10).
    Maps Morningstar date T to Indexa's official business date T+1 (skipping weekends and TARGET2 holidays).
    """
    try:
        from app.services.market_calendar import is_market_business_day
        dt = datetime.strptime(ms_date_str, "%Y-%m-%d").date()
        cand = dt + timedelta(days=1)
        while not is_market_business_day(cand):
            cand += timedelta(days=1)
        return cand.strftime("%Y-%m-%d")
    except Exception:
        return ms_date_str


def _compute_spanish_bond_accrued_pct(trade_dt) -> float:
    """
    Compute accrued coupon interest (% of nominal) for Spanish Government Bond ES0000012411
    (5.75% annual coupon payable every July 30, ICMA Actual/Actual convention, T+2 TARGET2 settlement).
    """
    from datetime import date as _date
    from app.services.market_calendar import is_market_business_day

    if isinstance(trade_dt, datetime):
        d = trade_dt.date()
    elif isinstance(trade_dt, _date):
        d = trade_dt
    else:
        d = datetime.strptime(str(trade_dt)[:10], "%Y-%m-%d").date()

    # Advance T+2 TARGET2 business days to compute bond settlement date
    settle = d
    b_days = 0
    while b_days < 2:
        settle += timedelta(days=1)
        if is_market_business_day(settle):
            b_days += 1

    coupon_this_year = _date(settle.year, 7, 30)
    if settle >= coupon_this_year:
        last_coupon = coupon_this_year
        next_coupon = _date(settle.year + 1, 7, 30)
    else:
        last_coupon = _date(settle.year - 1, 7, 30)
        next_coupon = coupon_this_year

    days_accrued = (settle - last_coupon).days
    days_in_period = (next_coupon - last_coupon).days
    return 5.75 * (days_accrued / float(days_in_period))


async def _fetch_spanish_bond_tr_sell_price() -> tuple[Optional[float], Optional[str], Optional[str], Optional[float], Optional[float], Optional[float]]:
    """
    Fetch real-time Trade Republic sell price (Dirty Bid = Clean Bid on LS Exchange + T+2 accrued coupon)
    per 1 EUR nominal for Spanish Government Bond 5.75% 30-Jul-2032 (ES0000012411).
    Primary venue: LS Exchange (_LSX) / Lang & Schwarz (@_LUSG) via Onvista __NEXT_DATA__ (0 rate limit),
    with automatic fallback to Onvista REST API and Börse Frankfurt JSON API.
    """
    import json as _json
    import zoneinfo

    madrid_tz = zoneinfo.ZoneInfo("Europe/Madrid")
    client = _get_async_client()
    quote_list = []

    # 1. Primary: Onvista web page __NEXT_DATA__ (no API rate limit, real-time _LSX bid/ask)
    try:
        r_web = await client.get(
            "https://www.onvista.de/anleihen/SPANIEN-01-32-30-07-Anleihe-ES0000012411",
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
            },
            timeout=6.0,
        )
        if r_web.status_code == 200 and "__NEXT_DATA__" in r_web.text:
            m_nd = re.search(r'<script id="__NEXT_DATA__" type="application/json">([\s\S]*?)</script>', r_web.text)
            if m_nd:
                nd = _json.loads(m_nd.group(1))
                snap = (((nd.get("props") or {}).get("pageProps") or {}).get("data") or {}).get("snapshot") or {}
                quote_list = (snap.get("quoteList") or {}).get("list") or []
    except Exception as e:
        logger.debug(f"Onvista web bond fetch failed for ES0000012411: {e}")

    # 2. Secondary: Onvista REST snapshot endpoint
    if not quote_list:
        try:
            r_api = await client.get(
                "https://api.onvista.de/api/v1/bonds/3551709/snapshot",
                headers={"Accept": "application/json"},
                timeout=5.0,
            )
            if r_api.status_code == 200:
                quote_list = (r_api.json().get("quoteList") or {}).get("list") or []
        except Exception as e:
            logger.debug(f"Onvista API bond fetch failed for ES0000012411: {e}")

    # Pick Trade Republic's exact execution venue first (_LSX -> @_LUSG -> _GAT -> _TRO -> _FRA)
    venue_rank = {"_LSX": 0, "@_LUSG": 1, "_GAT": 2, "_TRO": 3, "_FRA": 4, "_STU": 5}
    ranked_quotes = []
    for q in quote_list:
        code = (q.get("market") or {}).get("codeMarket")
        bid_val = q.get("bid") or q.get("last")
        if code in venue_rank and bid_val is not None and float(bid_val) > 50.0:
            ranked_quotes.append((venue_rank[code], q))

    if ranked_quotes:
        ranked_quotes.sort(key=lambda x: x[0])
        best_q = ranked_quotes[0][1]
        clean_bid = float(best_q.get("bid") or best_q.get("last"))
        ts_str = best_q.get("datetimeBid") or best_q.get("datetimeLast")
        local_dt = datetime.now(madrid_tz)
        if ts_str:
            try:
                local_dt = datetime.fromisoformat(str(ts_str).replace("Z", "+00:00")).astimezone(madrid_tz)
            except Exception:
                pass
        price_date = local_dt.strftime("%Y-%m-%d")
        quote_time = local_dt.strftime("%H:%M")

        accrued_pct = _compute_spanish_bond_accrued_pct(local_dt.date())
        dirty_price = round((clean_bid + accrued_pct) / 100.0, 6)

        prev_clean = best_q.get("previousLast")
        prev_dirty = None
        chg_abs = None
        chg_pct = None
        if prev_clean is not None and float(prev_clean) > 50.0:
            prev_b_str = get_previous_business_date()
            prev_accrued = _compute_spanish_bond_accrued_pct(prev_b_str) if prev_b_str else accrued_pct
            prev_dirty = round((float(prev_clean) + prev_accrued) / 100.0, 6)
            chg_abs = round(dirty_price - prev_dirty, 6)
            chg_pct = round((chg_abs / prev_dirty) * 100.0, 2) if prev_dirty > 0 else 0.0

        return dirty_price, price_date, quote_time, chg_pct, chg_abs, prev_dirty

    # 3. Fallback: Börse Frankfurt JSON API (bidLimit + accrued coupon)
    try:
        r_bf = await client.get(
            "https://api.boerse-frankfurt.de/v1/data/quote_box/single?isin=ES0000012411",
            headers={"Accept": "application/json"},
            timeout=4.0,
        )
        if r_bf.status_code == 200:
            bf = r_bf.json()
            clean_bid = bf.get("retailBid") or bf.get("bidLimit") or bf.get("lastPrice")
            if clean_bid is not None and float(clean_bid) > 50.0:
                clean_bid = float(clean_bid)
                local_dt = datetime.now(madrid_tz)
                ts_str = bf.get("timestamp") or bf.get("timestampLastPrice")
                if ts_str:
                    try:
                        local_dt = datetime.fromisoformat(str(ts_str).replace("Z", "+00:00")).astimezone(madrid_tz)
                    except Exception:
                        pass
                price_date = local_dt.strftime("%Y-%m-%d")
                quote_time = local_dt.strftime("%H:%M")
                accrued_pct = _compute_spanish_bond_accrued_pct(local_dt.date())
                dirty_price = round((clean_bid + accrued_pct) / 100.0, 6)
                prev_dirty = None
                chg_abs = None
                chg_pct = None
                if bf.get("changeToPrevDayAbsolute") is not None:
                    prev_clean = clean_bid - float(bf["changeToPrevDayAbsolute"])
                    prev_b_str = get_previous_business_date()
                    prev_accrued = _compute_spanish_bond_accrued_pct(prev_b_str) if prev_b_str else accrued_pct
                    prev_dirty = round((prev_clean + prev_accrued) / 100.0, 6)
                    chg_abs = round(dirty_price - prev_dirty, 6)
                    chg_pct = round((chg_abs / prev_dirty) * 100.0, 2) if prev_dirty > 0 else 0.0
                return dirty_price, price_date, quote_time, chg_pct, chg_abs, prev_dirty
    except Exception as e:
        logger.debug(f"Börse Frankfurt fallback failed for ES0000012411: {e}")

    return None, None, None, None, None, None


async def _fetch_btc_eur_realtime() -> tuple[Optional[float], Optional[str], Optional[str], Optional[float], Optional[float], Optional[float]]:
    """
    Fetch real-time 24/7 BTC-EUR spot price, date, local quote time, daily change %,
    daily change abs, and 24h/day open reference from Coinbase (primary) with Kraken fallback.
    """
    import zoneinfo

    madrid_tz = zoneinfo.ZoneInfo("Europe/Madrid")
    client = _get_async_client()
    now_dt = datetime.now(madrid_tz)
    price_date = now_dt.strftime("%Y-%m-%d")
    quote_time = now_dt.strftime("%H:%M")

    # 1. Primary: Coinbase Exchange 24h stats + spot
    try:
        r_stats = await client.get(
            "https://api.exchange.coinbase.com/products/BTC-EUR/stats",
            headers={"Accept": "application/json"},
            timeout=5.0,
        )
        if r_stats.status_code == 200:
            st = r_stats.json()
            last_p = float(st["last"]) if st.get("last") else None
            open_p = float(st["open"]) if st.get("open") else None
            if last_p and last_p > 0:
                price = round(last_p, 2)
                prev_close = round(open_p, 2) if (open_p and open_p > 0) else None
                chg_abs = round(price - prev_close, 2) if prev_close else None
                chg_pct = round((chg_abs / prev_close) * 100.0, 2) if (prev_close and chg_abs is not None) else None
                return price, price_date, quote_time, chg_pct, chg_abs, prev_close
    except Exception as e:
        logger.debug(f"Coinbase stats fetch failed for BTC-EUR: {e}")

    try:
        r_spot = await client.get(
            "https://api.coinbase.com/v2/prices/BTC-EUR/spot",
            headers={"Accept": "application/json"},
            timeout=5.0,
        )
        if r_spot.status_code == 200:
            amt = ((r_spot.json().get("data") or {}).get("amount"))
            if amt and float(amt) > 0:
                return round(float(amt), 2), price_date, quote_time, None, None, None
    except Exception as e:
        logger.debug(f"Coinbase spot fetch failed for BTC-EUR: {e}")

    # 2. Fallback: Kraken public Ticker (XBTEUR)
    try:
        r_kr = await client.get(
            "https://api.kraken.com/0/public/Ticker?pair=XBTEUR",
            headers={"Accept": "application/json"},
            timeout=5.0,
        )
        if r_kr.status_code == 200:
            res = r_kr.json().get("result") or {}
            pair_data = res.get("XXBTZEUR") or (next(iter(res.values())) if res else None)
            if pair_data and pair_data.get("c"):
                last_p = round(float(pair_data["c"][0]), 2)
                open_p = round(float(pair_data["o"]), 2) if pair_data.get("o") else None
                if last_p > 0:
                    chg_abs = round(last_p - open_p, 2) if open_p else None
                    chg_pct = round((chg_abs / open_p) * 100.0, 2) if (open_p and chg_abs is not None) else None
                    return last_p, price_date, quote_time, chg_pct, chg_abs, open_p
    except Exception as e:
        logger.debug(f"Kraken fallback failed for BTC-EUR: {e}")

    return None, None, None, None, None, None


async def _fetch_boerse_frankfurt_price(isin: str) -> tuple[Optional[float], Optional[str], Optional[str], Optional[float], Optional[float], Optional[float]]:
    """
    Fetch real-time trade price, date, local quote time, daily change %, daily change abs,
    and previous close from Börse Frankfurt JSON API.
    Börse Frankfurt is the primary European exchange for German Xetra listings (including Gold ETC IE00B4ND3602).
    """
    url = f"https://api.boerse-frankfurt.de/v1/data/quote_box/single?isin={isin}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json",
    }
    try:
        client = _get_async_client()
        resp = await client.get(url, headers=headers, timeout=4.0)
        if resp.status_code == 200:
            data = resp.json()
            raw_price = data.get("lastPrice") or data.get("retailBid") or data.get("bidLimit")
            if raw_price is not None and float(raw_price) > 0:
                price = round(float(raw_price), 4)
                ts_str = data.get("timestampLastPrice") or data.get("timestamp")
                quote_time = None
                price_date = datetime.now().strftime("%Y-%m-%d")
                if ts_str:
                    try:
                        dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                        import zoneinfo
                        local_dt = dt.astimezone(zoneinfo.ZoneInfo("Europe/Madrid"))
                        price_date = local_dt.strftime("%Y-%m-%d")
                        quote_time = local_dt.strftime("%H:%M")
                    except Exception:
                        quote_time = datetime.now().strftime("%H:%M")
                else:
                    quote_time = datetime.now().strftime("%H:%M")

                chg_pct = None
                chg_abs = None
                prev_close = None
                if data.get("changeToPrevDayInPercent") is not None:
                    try:
                        chg_pct = round(float(data["changeToPrevDayInPercent"]), 2)
                    except Exception:
                        pass
                if data.get("changeToPrevDayAbsolute") is not None:
                    try:
                        chg_abs = round(float(data["changeToPrevDayAbsolute"]), 4)
                        prev_close = round(price - chg_abs, 4)
                    except Exception:
                        pass

                return price, price_date, quote_time, chg_pct, chg_abs, prev_close
    except Exception as e:
        logger.debug(f"Börse Frankfurt quote failed for {isin}: {e}")
    return None, None, None, None, None, None


async def _fetch_btc_eur_realtime() -> tuple[Optional[float], Optional[str], Optional[str], Optional[float], Optional[float], Optional[float]]:
    """
    Fetch real-time 24/7 BTC-EUR spot price, date, local quote time, daily change %,
    daily change abs, and 24h/day open reference from Coinbase (primary) with Kraken fallback.
    """
    import zoneinfo

    madrid_tz = zoneinfo.ZoneInfo("Europe/Madrid")
    client = _get_async_client()
    now_dt = datetime.now(madrid_tz)
    price_date = now_dt.strftime("%Y-%m-%d")
    quote_time = now_dt.strftime("%H:%M")

    # 1. Primary: Coinbase Exchange 24h stats + spot
    try:
        r_stats = await client.get(
            "https://api.exchange.coinbase.com/products/BTC-EUR/stats",
            headers={"Accept": "application/json"},
            timeout=5.0,
        )
        if r_stats.status_code == 200:
            st = r_stats.json()
            last_p = float(st["last"]) if st.get("last") else None
            open_p = float(st["open"]) if st.get("open") else None
            if last_p and last_p > 0:
                price = round(last_p, 2)
                prev_close = round(open_p, 2) if (open_p and open_p > 0) else None
                chg_abs = round(price - prev_close, 2) if prev_close else None
                chg_pct = round((chg_abs / prev_close) * 100.0, 2) if (prev_close and chg_abs is not None) else None
                return price, price_date, quote_time, chg_pct, chg_abs, prev_close
    except Exception as e:
        logger.debug(f"Coinbase stats fetch failed for BTC-EUR: {e}")

    try:
        r_spot = await client.get(
            "https://api.coinbase.com/v2/prices/BTC-EUR/spot",
            headers={"Accept": "application/json"},
            timeout=5.0,
        )
        if r_spot.status_code == 200:
            amt = ((r_spot.json().get("data") or {}).get("amount"))
            if amt and float(amt) > 0:
                return round(float(amt), 2), price_date, quote_time, None, None, None
    except Exception as e:
        logger.debug(f"Coinbase spot fetch failed for BTC-EUR: {e}")

    # 2. Fallback: Kraken public Ticker (XBTEUR)
    try:
        r_kr = await client.get(
            "https://api.kraken.com/0/public/Ticker?pair=XBTEUR",
            headers={"Accept": "application/json"},
            timeout=5.0,
        )
        if r_kr.status_code == 200:
            res = r_kr.json().get("result") or {}
            pair_data = res.get("XXBTZEUR") or (next(iter(res.values())) if res else None)
            if pair_data and pair_data.get("c"):
                last_p = round(float(pair_data["c"][0]), 2)
                open_p = round(float(pair_data["o"]), 2) if pair_data.get("o") else None
                if last_p > 0:
                    chg_abs = round(last_p - open_p, 2) if open_p else None
                    chg_pct = round((chg_abs / open_p) * 100.0, 2) if (open_p and chg_abs is not None) else None
                    return last_p, price_date, quote_time, chg_pct, chg_abs, open_p
    except Exception as e:
        logger.debug(f"Kraken fallback failed for BTC-EUR: {e}")

    return None, None, None, None, None, None



def _get_latest_cached_price(isin: str) -> tuple[Optional[float], Optional[str]]:
    """Safely fetch latest PriceCache entry with a short-lived, self-closing session."""
    if not SessionLocal or not PriceCache:
        return None, None
    s = SessionLocal()
    try:
        entry = s.query(PriceCache).filter(PriceCache.isin == isin, PriceCache.price > 0).order_by(PriceCache.date.desc()).first()
        if entry and entry.price is not None and entry.price > 0:
            return float(entry.price), entry.date
        return None, None
    except Exception as e:
        logger.debug(f"Error checking PriceCache for {isin}: {e}")
        return None, None
    finally:
        s.close()


def _save_cached_price(isin: str, date: str, price: float, source: str = "live") -> float:
    """Safely persist a NAV quote to PriceCache with a short-lived, self-closing session. Returns effective price."""
    if not SessionLocal or not PriceCache or not price or price <= 0:
        return price
    price = round(float(price), 6)
    s = SessionLocal()
    eff_price = price
    try:
        existing = s.query(PriceCache).filter(PriceCache.isin == isin, PriceCache.date == date).first()
        if existing:
            existing_val = round(float(existing.price), 6)
            existing_str = f"{existing_val:.6f}".rstrip("0")
            new_str = f"{price:.6f}".rstrip("0")
            existing_decs = len(existing_str.split(".")[1]) if "." in existing_str else 0
            new_decs = len(new_str.split(".")[1]) if "." in new_str else 0
            # Only preserve existing.price if `price` is a strictly rounded version of `existing_val` (e.g. 2-dec FT vs 4-dec NAV)
            is_rounded_same = (
                new_decs < existing_decs <= 5
                and abs(existing_val - price) <= 0.5 * (10 ** -new_decs) + 1e-6
            )
            if is_rounded_same:
                eff_price = existing_val
            else:
                existing.price = price
                existing.source = source
        else:
            s.add(PriceCache(isin=isin, date=date, price=price, currency="EUR", source=source))
        s.commit()
    except Exception as e:
        try:
            s.rollback()
        except Exception:
            pass
        logger.debug(f"Error saving PriceCache for {isin}: {e}")
    finally:
        s.close()
    return eff_price


def _sync_latest_price_into_history_cache(isin: str, price: Optional[float], price_date: Optional[str]):
    """Keep any in-memory _history_cache series for `isin` synchronized with its newest price."""
    if price is None or price <= 0 or not price_date:
        return
    prefix = f"{isin}:"
    for k, (_, series) in list(_history_cache.items()):
        if k.startswith(prefix) and isinstance(series, list) and series:
            if series[-1]["date"] == price_date:
                series[-1]["price"] = round(float(price), 6)
            elif series[-1]["date"] < price_date:
                series.append({"date": price_date, "price": round(float(price), 6)})


async def _background_refresh_isin(isin: str, ticker: str | None = None):
    """Non-blocking background refresh (Stale-While-Revalidate) for an asset's price."""
    try:
        old_entry = _price_cache.get(isin, {})
        old_p, old_d = old_entry.get("price"), old_entry.get("date")
        new_p, new_d = await _scrape_price_with_date_impl(isin, ticker, db=None, force=True)
        if new_p and (new_p != old_p or new_d != old_d):
            try:
                from app.routers.portfolio import invalidate_computed_portfolio_caches
                invalidate_computed_portfolio_caches()
            except Exception:
                pass
    except Exception as e:
        logger.debug(f"Background refresh error for {isin}: {e}")


# ── Trade Republic Cuenta Remunerada EUR (CASH_TR_EUR) ─────────────────────
# Trade Republic Spain calculates interest daily (Actual/365) on uninvested EUR
# cash at the standard rate (2.50% TIN / 2.53% TAE) and credits net monthly
# interest (after 19% IRPF withholding = 2.025% net TIN) on the 1st of each month.
TR_CASH_ISIN = "CASH_TR_EUR"
TR_CASH_START_DATE = "2026-11-24"
TR_CASH_ANNUAL_TIN = 0.0250
TR_CASH_WITHHOLDING = 0.19


def _compute_tr_cash_schedule(up_to_date_str: str | None = None) -> list[dict]:
    """
    Build the unit NAV step curve for CASH_TR_EUR starting at 1.000000 EUR on
    TR_CASH_START_DATE, automatically compounding net monthly interest on the
    1st of every subsequent month (matching Trade Republic's monthly payouts).
    """
    today_str = up_to_date_str or datetime.now().strftime("%Y-%m-%d")
    start_dt = datetime.strptime(TR_CASH_START_DATE, "%Y-%m-%d")
    end_dt = datetime.strptime(today_str, "%Y-%m-%d")
    if end_dt < start_dt:
        return [{"date": TR_CASH_START_DATE, "price": 1.0}]

    net_annual_rate = TR_CASH_ANNUAL_TIN * (1.0 - TR_CASH_WITHHOLDING)
    unit_nav = 1.0
    series = [{"date": TR_CASH_START_DATE, "price": round(unit_nav, 6)}]

    period_start = start_dt
    payout_dt = datetime(start_dt.year + 1, 1, 1) if start_dt.month == 12 else datetime(start_dt.year, start_dt.month + 1, 1)

    while payout_dt <= end_dt:
        days_accrued = (payout_dt - period_start).days
        if days_accrued > 0:
            unit_nav *= (1.0 + net_annual_rate * (days_accrued / 365.0))
        series.append({"date": payout_dt.strftime("%Y-%m-%d"), "price": round(unit_nav, 6)})
        period_start = payout_dt
        payout_dt = datetime(payout_dt.year + 1, 1, 1) if payout_dt.month == 12 else datetime(payout_dt.year, payout_dt.month + 1, 1)

    if series[-1]["date"] != today_str:
        series.append({"date": today_str, "price": round(unit_nav, 6)})

    return series


async def get_price_with_date(
    isin: str,
    ticker: str | None = None,
    db = None,
    force: bool = False,
) -> tuple[Optional[float], Optional[str]]:
    """
    Get current NAV and date for an asset dynamically with Stale-While-Revalidate (SWR)
    and singleflight in-flight deduplication.
    Order of precedence:
      1. In-memory cache (instant <0.01ms)
      2. Database PriceCache (instant local lookup in <1ms; triggers background scrape if stale)
      3. Live external sources (deduplicated per ISIN when force=True or cold DB)
    """
    if isin == "TR_TRANSFER" or isin.startswith("TR_"):
        _price_cache[isin] = {"price": 0.0, "date": datetime.now().strftime("%Y-%m-%d"), "ts": datetime.now()}
        return 0.0, datetime.now().strftime("%Y-%m-%d")

    if isin == TR_CASH_ISIN:
        # Trade Republic Cuenta Remunerada EUR: starts at 1.000000 EUR on 2026-11-24 and
        # automatically steps up on the 1st of each month with credited monthly net interest.
        today_str = datetime.now().strftime("%Y-%m-%d")
        schedule = _compute_tr_cash_schedule(today_str)
        curr_nav = schedule[-1]["price"]
        if isin not in _price_cache or _price_cache[isin].get("date") != today_str or _price_cache[isin].get("price") != curr_nav:
            _price_cache[isin] = {"price": curr_nav, "date": today_str, "ts": datetime.now()}
            _save_cached_price(isin, today_str, curr_nav, source="tr_cash_accrual")
        return curr_nav, today_str

    ticker = KNOWN_TICKERS.get(isin) or ticker

    is_live_traded = is_live_traded_asset(isin, ticker)

    if not force:
        if is_live_traded:
            # 30-second fresh window for live exchange-traded assets
            if _is_cache_valid(isin, ttl_minutes=0.5):
                return _price_cache[isin]["price"], _price_cache[isin].get("date")
            # Stale-While-Revalidate: serve existing memory/DB quote immediately & refresh in background
            if isin in _price_cache and _price_cache[isin].get("price"):
                if isin not in _inflight_prices:
                    asyncio.create_task(_background_refresh_isin(isin, ticker))
                return _price_cache[isin]["price"], _price_cache[isin].get("date")
            db_p, db_d = _get_latest_cached_price(isin)
            if db_p and db_p > 0:
                _price_cache[isin] = {"price": db_p, "date": db_d, "ts": datetime.now() - timedelta(seconds=25)}
                if isin not in _inflight_prices:
                    asyncio.create_task(_background_refresh_isin(isin, ticker))
                return db_p, db_d
        else:
            # Mutual funds / EPSVs: 15-minute memory cache
            if _is_cache_valid(isin):
                return _price_cache[isin]["price"], _price_cache[isin].get("date")
            # Always check SQLite PriceCache (even when db=None) for instant <1ms response
            db_p, db_d = _get_latest_cached_price(isin)
            if db_p is not None and db_p > 0:
                _price_cache[isin] = {"price": db_p, "date": db_d, "ts": datetime.now()}
                if not is_nav_current(db_d) and not _recently_scraped(isin) and isin not in _inflight_prices:
                    asyncio.create_task(_background_refresh_isin(isin, ticker))
                return db_p, db_d

    # Deduplicate concurrent scrapes for the same ISIN
    if isin in _inflight_prices:
        try:
            return await _inflight_prices[isin]
        except Exception:
            pass

    task = asyncio.create_task(_scrape_price_with_date_impl(isin, ticker, db=db, force=force))
    _inflight_prices[isin] = task
    try:
        return await task
    finally:
        _inflight_prices.pop(isin, None)


async def _scrape_price_with_date_impl(
    isin: str,
    ticker: str | None = None,
    db = None,
    force: bool = False,
) -> tuple[Optional[float], Optional[str]]:
    ticker = KNOWN_TICKERS.get(isin) or ticker
    is_live_traded = is_live_traded_asset(isin, ticker)
    if is_live_traded:
        live_p, live_d, live_time = None, None, None
        live_chg_pct, live_chg_abs, live_prev_close = None, None, None
        # 0. Spanish Government Bond 5.75% 2032 (Trade Republic LS Exchange Bid + accrued coupon)
        if isin == "ES0000012411":
            live_p, live_d, live_time, live_chg_pct, live_chg_abs, live_prev_close = await _fetch_spanish_bond_tr_sell_price()
        # 0b. Bitcoin EUR (Coinbase Exchange / Kraken 24/7 real-time spot)
        elif isin == "BTC-EUR":
            live_p, live_d, live_time, live_chg_pct, live_chg_abs, live_prev_close = await _fetch_btc_eur_realtime()
        # Try primary exchange: Börse Frankfurt for European ETCs/ETFs (IE00B4ND3602, etc.)
        elif isin == "IE00B4ND3602" or (ticker and ticker.endswith(".DE")):
            live_p, live_d, live_time, live_chg_pct, live_chg_abs, live_prev_close = await _fetch_boerse_frankfurt_price(isin)

        # Fallback to Yahoo Finance live quote if Börse Frankfurt didn't return
        if live_p is None and ticker:
            y_price, y_date = await _fetch_yahoo_price(ticker)
            if y_price and y_price > 0:
                live_p = round(y_price, 4)
                live_d = y_date or datetime.now().strftime("%Y-%m-%d")
                live_time = datetime.now().strftime("%H:%M")

        # Additional fallback to US quote converted to EUR for US stocks like NVIDIA
        if live_p is None and isin == "US67066G1040":
            y_price, y_date = await _fetch_yahoo_price("NVDA")
            eurusd, _ = await _fetch_yahoo_price("EURUSD=X")
            if y_price and y_price > 0 and eurusd and eurusd > 0:
                live_p = round(y_price / eurusd, 4)
                live_d = y_date or datetime.now().strftime("%Y-%m-%d")
                live_time = datetime.now().strftime("%H:%M")

        if live_p and live_p > 0:
            price = live_p
            price_date = live_d or datetime.now().strftime("%Y-%m-%d")
            _price_cache[isin] = {
                "price": price,
                "date": price_date,
                "quote_time": live_time or datetime.now().strftime("%H:%M"),
                "daily_change_pct": live_chg_pct,
                "daily_change": live_chg_abs,
                "prev_close": live_prev_close,
                "ts": datetime.now(),
            }
            _save_cached_price(isin, price_date, price, source="live_exchange")
            if live_prev_close and live_prev_close > 0:
                prev_b_date = get_previous_business_date()
                if prev_b_date and prev_b_date < price_date:
                    _save_cached_price(isin, prev_b_date, live_prev_close, source="exchange_prev_close")
            _sync_latest_price_into_history_cache(isin, price, price_date)
            return price, price_date

    # Smart force: if we scraped this fund a few seconds ago, serve the DB value.
    if force and _recently_scraped(isin):
        db_p, db_d = _get_latest_cached_price(isin)
        if db_p and db_p > 0:
            _price_cache[isin] = {"price": db_p, "date": db_d, "ts": datetime.now()}
            return db_p, db_d
    if force:
        _last_scrape[isin] = datetime.now()

    price = None
    price_date = None

    # Check if this is an Indexa EPSV (e.g. 0192#0011)
    if isin.startswith("0192") or isin == "0192#0011":
        y_ticker = KNOWN_TICKERS.get(isin) or "0P0001FTQ7.F"

        # Query Indexa CSV and Morningstar concurrently
        idx_res, ms_res = await asyncio.gather(
            _with_timeout(_fetch_indexa_epsv_official(isin, db=db)),
            _with_timeout(_fetch_yahoo_price(y_ticker)),
            return_exceptions=True,
        )

        idx_price, idx_date = (idx_res if isinstance(idx_res, tuple) and len(idx_res) == 2 else (None, None))
        ms_price, ms_date = (ms_res if isinstance(ms_res, tuple) and len(ms_res) == 2 else (None, None))

        # If Yahoo price didn't return a date, try recent history points
        if (ms_price is None or ms_date is None) and y_ticker:
            try:
                hist = await _with_timeout(asyncio.to_thread(_sync_fetch_yahoo_history, y_ticker, "5d"))
                if isinstance(hist, list) and hist:
                    valid_h = [h for h in hist if h.get("price") and h["price"] > 0]
                    if valid_h:
                        ms_price, ms_date = round(valid_h[-1]["price"], 4), valid_h[-1]["date"]
            except Exception:
                pass

        # Morningstar and Indexa CSV share the same NAV date (T = T) on Mon-Thu;
        # on Fridays Morningstar dates Friday's NAV directly while Indexa's CSV
        # repeats Thursday's value until Sunday/Monday.
        # Compare dates directly without artificially shifting Morningstar forward to T+1.
        ms_eff_date = ms_date

        # If Morningstar has published a strictly newer session with a DIFFERENT price than Indexa CSV:
        if ms_price and ms_price > 0 and ms_eff_date and (not idx_date or ms_eff_date > idx_date):
            if idx_price and abs(round(ms_price, 3) - round(idx_price, 3)) < 1e-4:
                # Same NAV carried forward — keep Indexa's date so the date never advances without a real price update
                price = idx_price
                price_date = idx_date
            else:
                price = round(ms_price, 6)
                price_date = ms_eff_date
                logger.info(f"Indexa EPSV: Anticipating NAV via Morningstar: {price} on {price_date} (ahead of Indexa CSV {idx_date})")
                _save_cached_price(isin, price_date, price, source="morningstar_early")
        elif idx_price and idx_price > 0:
            if ms_price and ms_price > 0 and ms_eff_date == idx_date:
                price = round(ms_price, 6)
            else:
                price = idx_price
            price_date = idx_date
        elif ms_price and ms_price > 0:
            price = round(ms_price, 6)
            price_date = ms_eff_date

        # Check if database PriceCache has a newer confirmed NAV (only if its price actually differs)
        db_p, db_d = _get_latest_cached_price(isin)
        if db_p and db_p > 0 and db_d and (not price_date or db_d > price_date):
            if not price or abs(round(db_p, 3) - round(price, 3)) >= 1e-4:
                price, price_date = db_p, db_d

    # For other non-standard ISINs (e.g. Kutxabank 0201G), look up DB PriceCache
    is_standard_isin = len(isin) == 12 and isin.isalnum()
    if price is None and not is_standard_isin:
        db_p, db_d = _get_latest_cached_price(isin)
        if db_p is not None and db_p >= 0:
            _price_cache[isin] = {"price": db_p, "date": db_d, "ts": datetime.now()}
            return db_p, db_d

    win_source = "live"
    # 1. Try European & Spanish fund providers (Financial Times, Investing.com, Quefondos, Azvalor, Finect, Yahoo) in parallel
    if price is None and is_standard_isin and not is_live_traded and isin != "IE00B4ND3602":
        task_names, tasks = _build_nav_fetch_tasks(isin, ticker)

        results = await asyncio.gather(*[_with_timeout(t) for t in tasks], return_exceptions=True)

        # Reference NAV for sanity validation of scraped values
        ref_price, db_latest_date = _get_latest_cached_price(isin)
        today_str = datetime.now().strftime("%Y-%m-%d")
        is_usd_fund = isin in USD_DENOMINATED_ISINS

        # Candidates with (date, decimal_precision_priority, price, source)
        # Date is strictly priority #1: freshest/most recent liquidation date always wins immediately!
        candidates = []
        for i, res in enumerate(results):
            if isinstance(res, tuple) and len(res) == 2:
                r_price, r_date = res
                if r_price is not None and r_date:
                    # Validation: no future dates, no absurd jumps vs last known NAV
                    if r_date > today_str or r_price <= 0:
                        continue
                    name = task_names[i]
                    if is_usd_fund and name not in EUR_ALREADY_SOURCES:
                        fx_rate = await _get_eurusd_rate(r_date)
                        if not fx_rate or fx_rate <= 0:
                            continue
                        r_price = round(r_price / fx_rate, 4)
                    if ref_price and abs(r_price - ref_price) / ref_price > MAX_NAV_JUMP:
                        logger.warning(f"Rejected implausible NAV {r_price} ({r_date}) for {isin} from {name} (ref {ref_price})")
                        continue
                    prec = NAV_SOURCE_PRIORITY.get(name, 2)
                    candidates.append((r_date, prec, r_price, name))

        if candidates:
            candidates.sort(key=lambda c: (c[0], c[1]), reverse=True)
            best_date, _, best_price, best_source = candidates[0]

            # If the database already has a confirmed newer NAV than the scraped date, do not downgrade
            # UNLESS the DB entry is dated later than all official sources and we have >= 2 official sources
            # agreeing on an earlier latest date (which means the DB entry was a spurious/intraday quote).
            if ref_price and db_latest_date and db_latest_date > best_date:
                agreeing_sources = sum(1 for c in candidates if c[0] == best_date and c[1] >= 4)
                if agreeing_sources >= 2:
                    try:
                        if SessionLocal and PriceCache:
                            s_del = SessionLocal()
                            try:
                                s_del.query(PriceCache).filter(
                                    PriceCache.isin == isin,
                                    PriceCache.date > best_date,
                                ).delete(synchronize_session=False)
                                s_del.commit()
                            finally:
                                s_del.close()
                    except Exception as e:
                        logger.debug(f"Could not purge spurious future/same-day DB NAV for {isin}: {e}")
                    price, price_date = best_price, best_date
                    win_source = f"live_{best_source}"
                    logger.info(f"Purged stale/spurious DB date {db_latest_date} for {isin}; restored consensus NAV {price} ({best_date}) from {best_source}")
                else:
                    price, price_date = ref_price, db_latest_date
                    logger.info(f"Kept existing newer DB NAV {price} ({price_date}) for {isin} over older scraped {best_date}")
            else:
                price, price_date = best_price, best_date
                logger.info(f"Selected {isin} NAV {price} ({best_date}) from source: {best_source}")
                win_source = f"live_{best_source}"

    # If successfully fetched from live provider, persist to DB PriceCache & in-memory cache
    if price is not None:
        fallback_dt = get_previous_business_date() if is_standard_isin else datetime.now().strftime("%Y-%m-%d")
        eff_dt = price_date or fallback_dt
        target_date = _normalize_business_date(eff_dt)
        price_date = target_date
        price = _save_cached_price(isin, target_date, price, source=win_source)

    # 5. Fallback to DB PriceCache if live fetch failed
    if price is None:
        db_p, db_d = _get_latest_cached_price(isin)
        if db_p is not None and db_p >= 0:
            price, price_date = db_p, db_d

    # 6. Fallback: Morningstar by ISIN
    if price is None:
        price = await _fetch_morningstar_price(isin)
        if price:
            price_date = get_previous_business_date()

    if price is not None:
        _price_cache[isin] = {"price": price, "date": price_date, "ts": datetime.now()}
        _sync_latest_price_into_history_cache(isin, price, price_date)

    return price, price_date



async def get_current_price(isin: str, ticker: str | None = None, db = None, force: bool = False) -> Optional[float]:
    """Get current price for an asset (float only)."""
    price, _ = await get_price_with_date(isin, ticker, db=db, force=force)
    return price


async def _fetch_indexa_epsv_official(isin: str, db=None) -> tuple[Optional[float], Optional[str]]:
    """
    Fetch official NAV and date directly from Indexa Capital website:
    https://indexacapital.com/es/esp/stats/download?stat=epsv

    Indexa provides daily official indexes for EPSV portfolios (1 to 10).
    For 'Indexa Más Rentabilidad Acciones EPSV' (ISIN 0192#0011 / 01920011),
    it tracks 100% Cartera 10 (Acciones). With inception index 100.00 = 10.00 EUR NAV,
    NAV = Cartera 10 index / 10.0.
    """
    try:
        url = "https://indexacapital.com/es/esp/stats/download?stat=epsv"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        client = _get_async_client()
        resp = await client.get(url, headers=headers, timeout=15.0)
        if resp.status_code != 200:
            logger.warning(f"Indexa EPSV request returned status {resp.status_code}")
            return None, None

        text = resp.text.lstrip('\ufeff')
        lines = text.splitlines()
        reader = csv.reader(lines, delimiter=';')
        header = next(reader, None)

        # Determine column index: Cartera 10 for Acciones, Cartera 1 for Bonos
        col_idx = 10
        if header:
            for idx, h in enumerate(header):
                if "10" in h:
                    col_idx = idx
                    break

        rows = list(reader)
        # Walk chronologically and keep ONLY rows where the NAV actually changed from the previous row.
        # Indexa's CSV forward-fills weekends, holidays and unpublished days with the previous day's
        # exact value, so without this deduplication the NAV date would falsely advance without a price change.
        effective_points: list[tuple[str, float]] = []
        last_raw_val: Optional[float] = None
        for r in rows:
            if not (r and len(r) > col_idx and r[0].strip() and r[col_idx].strip()):
                continue
            date_str = r[0].strip()
            val_str = r[col_idx].strip().replace(',', '.')
            try:
                raw_val = float(val_str)
            except ValueError:
                continue
            if raw_val <= 0:
                continue
            nav = round(raw_val / 10.0, 4)
            if last_raw_val is not None and abs(raw_val - last_raw_val) < 1e-6:
                continue
            last_raw_val = raw_val
            # Map weekend-dated publication rows (e.g. Sunday holding Friday's NAV) back to Friday
            norm_dt = _normalize_business_date(date_str)
            if effective_points and effective_points[-1][0] == norm_dt:
                effective_points[-1] = (norm_dt, nav)
            else:
                effective_points.append((norm_dt, nav))

        if not effective_points:
            return None, None

        # Persist recent genuine price updates to DB PriceCache
        try:
            from app.models import PriceCache
            from app.database import SessionLocal
            own_db = db is None
            db_s = SessionLocal() if own_db else db
            try:
                for s_dt, s_val in effective_points[-30:]:
                    existing = db_s.query(PriceCache).filter(PriceCache.isin == isin, PriceCache.date == s_dt).first()
                    if not existing:
                        db_s.add(PriceCache(isin=isin, date=s_dt, price=s_val, currency="EUR", source="live_indexa"))
                db_s.commit()
            finally:
                if own_db:
                    db_s.close()
        except Exception as e:
            logger.warning(f"Error persisting Indexa recent points to PriceCache: {e}")

        latest_date, latest_nav = effective_points[-1]
        return latest_nav, latest_date
    except Exception as e:
        logger.warning(f"Error fetching official EPSV price from Indexa Capital: {e}")
    return None, None


async def _fetch_indexa_epsv_history(isin: str, period: str = "max", db=None) -> list[dict]:
    """
    Fetch historical NAVs directly from Indexa Capital official EPSV dataset.
    """
    try:
        url = "https://indexacapital.com/es/esp/stats/download?stat=epsv"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        client = _get_async_client()
        resp = await client.get(url, headers=headers, timeout=15.0)
        if resp.status_code != 200:
            return []

        text = resp.text.lstrip('\ufeff')
        lines = text.splitlines()
        reader = csv.reader(lines, delimiter=';')
        header = next(reader, None)

        col_idx = 10
        if header:
            for idx, h in enumerate(header):
                if "10" in h:
                    col_idx = idx
                    break

        cutoff_date = _get_period_cutoff(period)

        by_date: dict[str, float] = {}
        for r in reader:
            if r and len(r) > col_idx and r[0].strip() and r[col_idx].strip():
                d_str = _normalize_business_date(r[0].strip())  # weekend rows hold the real Friday NAV
                if cutoff_date and d_str < cutoff_date:
                    continue
                val_str = r[col_idx].strip().replace(',', '.')
                try:
                    raw_val = float(val_str)
                    if raw_val > 0:
                        by_date[d_str] = round(raw_val / 10.0, 4)  # later rows override
                except ValueError:
                    continue
        history = [{"date": d, "price": p} for d, p in sorted(by_date.items())]
        today_str = datetime.now().strftime("%Y-%m-%d")
        history = [h for h in history if h["date"] <= today_str]
        return history
    except Exception as e:
        logger.warning(f"Error fetching Indexa EPSV history: {e}")
        return []


AZVALOR_PRODUCT_SLUGS: dict[str, str] = {
    "ES0112611001": "international",
    "ES0112609005": "iberia",
    "ES0112612009": "capital",
    "ES0112613007": "blue-chips",
    "ES0112614005": "managers",
    "ES0112615002": "value-selection",
}


async def _fetch_azvalor_official(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Fetch official NAV and date directly from Azvalor.
    Uses the official client area API (6 decimal precision), with fallback to public web table.
    """
    slug = AZVALOR_PRODUCT_SLUGS.get(isin)
    if not slug and isin.startswith("ES011261"):
        slug = "international"
    if not slug:
        return None, None

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    client = _get_async_client()

    # 1. Try high-precision client area API
    try:
        url = f"https://areacliente.azvalor.com/api/product/{slug}/prices?filename={slug}"
        resp = await client.get(url, headers=headers, timeout=8.0)
        if resp.status_code == 200:
            rows = re.findall(
                r'<ss:Data ss:Type=[\'"]String[\'"]>(\d{2}/\d{2}/\d{4})</ss:Data></ss:Cell>\s*<ss:Cell><ss:Data ss:Type=[\'"]Number[\'"]>([\d\.]+)</ss:Data>',
                resp.text,
            )
            if rows:
                last_d, last_p = rows[-1]
                dt = datetime.strptime(last_d, "%d/%m/%Y").strftime("%Y-%m-%d")
                return float(last_p), dt
    except Exception as e:
        logger.debug(f"Azvalor client API fetch for {isin}: {e}")

    # 2. Fallback to public website table
    try:
        url = "https://www.azvalor.com/valores-liquidativos/"
        resp = await client.get(url, headers=headers, timeout=8.0)
        if resp.status_code == 200:
            rows = re.findall(
                r'<td[^>]*class=[\'"]nombre[\'"][^>]*>\s*([^<]+?)\s*</td>\s*<td[^>]*>\s*(\d{2}/\d{2}/\d{4})\s*</td>\s*<td[^>]*>\s*([\d\.,]+)',
                resp.text,
            )
            kw = slug.replace("-", " ")
            for name, d_str, p_str in rows:
                if kw in name.lower() or slug in name.lower():
                    dt = datetime.strptime(d_str, "%d/%m/%Y").strftime("%Y-%m-%d")
                    clean_p = p_str.replace(".", "").replace(",", ".") if ("," in p_str and "." in p_str) else p_str.replace(",", ".")
                    return float(clean_p), dt
    except Exception as e:
        logger.warning(f"Azvalor public web scraping error for {isin}: {e}")
    return None, None


async def _fetch_azvalor_history(isin: str, period: str = "max", db=None) -> list[dict]:
    """
    Fetch full historical NAV series directly from Azvalor Client Area official dataset.
    """
    slug = AZVALOR_PRODUCT_SLUGS.get(isin)
    if not slug and isin.startswith("ES011261"):
        slug = "international"
    if not slug:
        return []

    try:
        url = f"https://areacliente.azvalor.com/api/product/{slug}/prices?filename={slug}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        client = _get_async_client()
        resp = await client.get(url, headers=headers, timeout=12.0)
        if resp.status_code != 200:
            return []

        rows = re.findall(
            r'<ss:Data ss:Type=[\'"]String[\'"]>(\d{2}/\d{2}/\d{4})</ss:Data></ss:Cell>\s*<ss:Cell><ss:Data ss:Type=[\'"]Number[\'"]>([\d\.]+)</ss:Data>',
            resp.text,
        )
        if not rows:
            return []

        cutoff_date = _get_period_cutoff(period)

        history = []
        for d_str, p_str in rows:
            try:
                dt = datetime.strptime(d_str, "%d/%m/%Y").strftime("%Y-%m-%d")
                if cutoff_date and dt < cutoff_date:
                    continue
                p_val = float(p_str)
                if p_val > 0:
                    history.append({"date": dt, "price": round(p_val, 4)})
            except ValueError:
                continue

        # Persist recent points to PriceCache
        if PriceCache is not None and history:
            try:
                from app.database import SessionLocal
                own_db = db is None
                db_s = SessionLocal() if own_db else db
                try:
                    for pt in history[-30:]:
                        s_dt = pt["date"]
                        s_val = pt["price"]
                        existing = db_s.query(PriceCache).filter(PriceCache.isin == isin, PriceCache.date == s_dt).first()
                        if not existing:
                            db_s.add(PriceCache(isin=isin, date=s_dt, price=s_val, currency="EUR", source="live_azvalor"))
                    db_s.commit()
                finally:
                    if own_db:
                        db_s.close()
            except Exception as e:
                logger.debug(f"Error persisting Azvalor points to PriceCache: {e}")

        return history
    except Exception as e:
        logger.warning(f"Error fetching Azvalor history for {isin}: {e}")
        return []


COBAS_PRODUCT_SLUGS: dict[str, str] = {
    "LU1372006947": "https://www.cobasam.com/productos/cobas-lux-sicav/lux_selection_eur/",
    "LU1598719752": "https://www.cobasam.com/productos/cobas-lux-sicav/lux_international_eur/",
    "LU1598720172": "https://www.cobasam.com/productos/cobas-lux-sicav/lux_selection_eur/",
    "LU1598720503": "https://www.cobasam.com/productos/cobas-lux-sicav/lux_large_cap_eur/",
    "LU1598720925": "https://www.cobasam.com/productos/cobas-lux-sicav/lux_concentrated_eur/",
    "ES0119199000": "https://www.cobasam.com/productos/inversion-libre/cobas_internacional/",
    "ES0119198002": "https://www.cobasam.com/productos/inversion-libre/cobas_seleccion/",
    "ES0119197004": "https://www.cobasam.com/productos/inversion-libre/cobas_grandes_companias/",
    "ES0119196006": "https://www.cobasam.com/productos/inversion-libre/cobas_iberia/",
}


def _fetch_cobas_official_sync(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Fetch official NAV and date directly from Cobas Asset Management (cobasam.com).
    Cobas publishes daily official NAVs on its product pages before external aggregators.
    """
    url = COBAS_PRODUCT_SLUGS.get(isin)
    if not url:
        return None, None
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    }
    try:
        with httpx.Client(timeout=10, follow_redirects=True, headers=headers) as client:
            resp = client.get(url)
            if resp.status_code == 200:
                price = None
                date_str = None

                # 1. Parse via BeautifulSoup if available
                if BeautifulSoup:
                    try:
                        soup = BeautifulSoup(resp.text, "html.parser")
                        num_el = soup.find(class_="number")
                        if num_el:
                            clean = num_el.get_text(strip=True).replace("€", "").strip()
                            clean = clean.replace(".", "").replace(",", ".")
                            price = float(clean)
                        date_el = soup.find(class_="date")
                        if date_el:
                            m_d = re.search(r'(\d{1,2})[-/](\d{1,2})[-/](\d{4})', date_el.get_text(strip=True))
                            if m_d:
                                d, m, y = int(m_d.group(1)), int(m_d.group(2)), int(m_d.group(3))
                                date_str = f"{y:04d}-{m:02d}-{d:02d}"
                    except Exception:
                        pass

                # 2. Regex fallbacks
                if price is None:
                    m = re.search(r'class=[\'"]number[\'"][^>]*>([0-9\.,]+)\s*€', resp.text)
                    if not m:
                        m = re.search(r'([0-9]{2,3}[,\.][0-9]{4,6})\s*€', resp.text)
                    if m:
                        clean = m.group(1).replace(".", "").replace(",", ".")
                        price = float(clean)

                if not date_str:
                    m_d = re.search(r'Fecha valor liquidativo:\s*(\d{1,2})[-/](\d{1,2})[-/](\d{4})', resp.text)
                    if m_d:
                        d, m, y = int(m_d.group(1)), int(m_d.group(2)), int(m_d.group(3))
                        date_str = f"{y:04d}-{m:02d}-{d:02d}"

                if price is not None:
                    return price, date_str
    except Exception as e:
        logger.warning(f"Error fetching official Cobas NAV for {isin}: {e}")
    return None, None


async def _fetch_cobas_official(isin: str) -> tuple[Optional[float], Optional[str]]:
    """Async wrapper for Cobas official NAV scraper."""
    return await asyncio.to_thread(_fetch_cobas_official_sync, isin)


BLACKROCK_PRODUCT_URLS: dict[str, str] = {
    "LU0171307068": "https://www.blackrock.com/es/profesionales/productos/229337/blackrock-world-healthscience-a2-eur-fund",
    "IE000QAZP7L2": "https://www.blackrock.com/es/particulares/productos/345276/",
}


def _fetch_blackrock_official_sync(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Fetch official NAV and date directly from BlackRock España official product page.
    Prefers 6-decimal chart series embedded in the page over the 2-decimal rounded header.
    """
    url = BLACKROCK_PRODUCT_URLS.get(isin)
    if not url:
        return None, None

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    }
    spanish_months = {
        "ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6,
        "jul": 7, "ago": 8, "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dic": 12
    }
    chart_pattern = r'\{x:Date\.UTC\((\d{4}),(\d{1,2}),(\d{1,2})\),y:Number\(\(([0-9.]+)\)\.toFixed\(2\)\)'

    def _extract_nav_series(text: str) -> list[tuple[str, str, str, str]]:
        # Strictly isolate `var navData = [...]` so `var performanceData` (10,000 EUR growth) is never mixed in
        m_nav = re.search(r'var\s+navData\s*=\s*\[(.*?)\];', text, re.DOTALL)
        scope = m_nav.group(1) if m_nav else text
        return re.findall(chart_pattern, scope)

    # 1. Scrape main product page (both embedded 6-decimal `navData` series and header fallback)
    try:
        with httpx.Client(timeout=10, follow_redirects=True, headers=headers) as client:
            resp = client.get(url)
            if resp.status_code == 200:
                html = resp.text
                header_price: Optional[float] = None
                header_date: Optional[str] = None
                m_date = re.search(r'Valor liquidativo a\s+(\d{1,2})\s+([a-zA-ZáéíóúÁÉÍÓÚ]+)\s+(\d{4})', html, re.IGNORECASE)
                nav_block = re.search(r'data-col="fundHeader\.fundNav\.navAmount"[^>]*>.*?<span class="header-nav-data">([^<]+)</span>', html, re.DOTALL)
                if m_date and nav_block:
                    day, month_str, year = m_date.groups()
                    m_clean = month_str.lower()[:3]
                    m_num = spanish_months.get(m_clean, 10)
                    header_date = f"{year}-{m_num:02d}-{int(day):02d}"
                    raw_val = nav_block.group(1).replace("EUR", "").replace("USD", "").replace(".", "").replace(",", ".").strip()
                    val = float(raw_val)
                    if val > 0:
                        header_price = val

                chart_matches = _extract_nav_series(html)
                if chart_matches:
                    y, m, d, p_str = chart_matches[-1]
                    chart_date = f"{y}-{int(m)+1:02d}-{int(d):02d}"
                    chart_price = float(p_str)
                    if chart_price > 0 and (not header_date or chart_date >= header_date):
                        if not header_price or abs(chart_price - header_price) / header_price < 0.05:
                            return chart_price, chart_date

                if header_price and header_date:
                    return header_price, header_date
    except Exception as e:
        logger.debug(f"BlackRock main page scrape error for {isin}: {e}")

    # 2. Scrape official chart AJAX endpoint as fallback
    try:
        ajax_url = f"{url.rstrip('/')}/1497267045692.ajax?tab=chart"
        with httpx.Client(timeout=10, follow_redirects=True, headers=headers) as client:
            resp = client.get(ajax_url)
            if resp.status_code == 200:
                matches = _extract_nav_series(resp.text)
                if matches:
                    y, m, d, p_str = matches[-1]
                    iso_date = f"{y}-{int(m)+1:02d}-{int(d):02d}"
                    return float(p_str), iso_date
    except Exception as e:
        logger.warning(f"BlackRock chart AJAX scrape error for {isin}: {e}")

    return None, None


async def _fetch_blackrock_official(isin: str) -> tuple[Optional[float], Optional[str]]:
    """Async wrapper for BlackRock official NAV scraper."""
    return await asyncio.to_thread(_fetch_blackrock_official_sync, isin)


def _fetch_blackrock_history_sync(isin: str, period: str = "1y") -> list[dict]:
    """
    Fetch full historical NAV series directly from BlackRock official chart data endpoint or embedded page series.
    """
    url = BLACKROCK_PRODUCT_URLS.get(isin)
    if not url:
        return []

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    }
    pattern = r'\{x:Date\.UTC\((\d{4}),(\d{1,2}),(\d{1,2})\),y:Number\(\(([0-9.]+)\)\.toFixed\(2\)\)'
    for target_url in (f"{url.rstrip('/')}/1497267045692.ajax?tab=chart", url):
        try:
            with httpx.Client(timeout=12, follow_redirects=True, headers=headers) as client:
                resp = client.get(target_url)
                if resp.status_code == 200:
                    # Strictly isolate `var navData = [...]` so `var performanceData` (10,000 EUR base) is never mixed in
                    m_nav = re.search(r'var\s+navData\s*=\s*\[(.*?)\];', resp.text, re.DOTALL)
                    if target_url == url and not m_nav:
                        continue
                    scope = m_nav.group(1) if m_nav else resp.text
                    matches = re.findall(pattern, scope)
                    if matches:
                        history = []
                        for y, m, d, p_str in matches:
                            iso_date = f"{y}-{int(m)+1:02d}-{int(d):02d}"
                            history.append({"date": iso_date, "price": float(p_str)})

                        # Extra sanity filter against extreme base-10000 contamination
                        if len(history) >= 5:
                            sorted_p = sorted(p["price"] for p in history)
                            median_p = sorted_p[len(sorted_p) // 2]
                            if median_p > 0:
                                history = [p for p in history if 0.1 * median_p <= p["price"] <= 5.0 * median_p]

                        cutoff = _get_period_cutoff(period)
                        if cutoff:
                            history = [p for p in history if p["date"] >= cutoff]
                        if history:
                            return history
        except Exception as e:
            logger.warning(f"Error fetching BlackRock history for {isin} ({target_url}): {e}")
    return []


async def _fetch_blackrock_history(isin: str, period: str = "1y", db=None) -> list[dict]:
    """Async wrapper for BlackRock official history fetcher."""
    return await asyncio.to_thread(_fetch_blackrock_history_sync, isin, period)


FINECT_SLUGS: dict[str, str] = {
    "ES0112611001": "ES0112611001-Azvalor_internacional_fi",
    "ES0112609005": "ES0112609005-Azvalor_iberia_fi",
    "ES0112612009": "ES0112612009-Azvalor_capital_fi",
    "ES0112613007": "ES0112613007-Azvalor_blue_chips_fi",
    "LU1372006947": "LU1372006947-Cobas_lux_sicav_cobas_selection_fund_eur",
    "LU1598719752": "LU1598719752-Cobas_international_fund_p_eur_acc",
    "LU0302296495": "LU0302296495-Dnb_fund_technology_retail_a",
    "LU1623762843": "LU1623762843-Carmignac_portfolio_credit_a_eur_acc",
    "LU2145461757": "LU2145461757-Robeco_smart_energy_d_eur",
    "IE00BM95B621": "IE00BM95B621-Polar_capital_funds_plc_polar_capital_global_technology_fund_r_eur_acc",
    "IE00BKSBD942": "IE00BKSBD942-Polar_capital_healthcare_opportunities_r_usd",
    "LU0996182563": "LU0996182563-Amundi_index_msci_world_ae_c",
    "IE0032126645": "IE0032126645-Vanguard_us_500_stock_index_eur_acc",
    "FR0000989626": "FR0000989626-Groupama_tresorerie_ic",
    "IE000QAZP7L2": "IE000QAZP7L2-Ishares_emerging_markets_index_ie_s_acc_eur",
    "IE000ZYRH0Q7": "IE000ZYRH0Q7-Ishares_developed_world_index_ie_s_acc_eur",
    "IE00BYX5NX33": "IE00BYX5NX33-Fidelity_msci_world_index_p_acc_eur",
    "IE00BYX5M476": "IE00BYX5M476-Fidelity_msci_emerging_markets_index_p_acc_eur",
    "IE00BYX5NH74": "IE00BYX5NH74-Fidelity_msci_japan_index_p_acc_eur",
    "LU0261952682": "LU0261952682-Fidelity_funds__euro_stoxx_50_tm_aacc_eur",
    "LU0171307068": "LU0171307068-Bgf_world_healthscience_a2",
    "ES0146309002": "ES0146309002-Horos_value_internacional_fi",
    "ES0140794001": "ES0140794001-Gamma_global_fi",
}


MYINVESTOR_API_TOKEN = "a2e8e18ad26a079c576038f0ad4fa18ce0d9e415f5bf6f43f89cf3831a0e4685__"


async def _fetch_myinvestor_price(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Fetch official mutual fund NAV and valuation date directly from MyInvestor's public REST API.
    Endpoint: https://api.myinvestor.es/myinvestor-server/rest/public/fondos/find-fondos
    """
    if not (len(isin) == 12 and isin.isalnum()):
        return None, None
    try:
        client = _get_async_client()
        headers = {
            "Accept": "application/json, text/plain, */*",
            "x-origin-b2b": "myinvestor.es",
            "Origin": "https://myinvestor.es",
            "Referer": "https://myinvestor.es/",
        }
        url = "https://api.myinvestor.es/myinvestor-server/rest/public/fondos/find-fondos"
        params = {
            "tipo": "TODOS",
            "codigo": isin,
            "token": MYINVESTOR_API_TOKEN,
        }
        resp = await client.get(url, params=params, headers=headers, timeout=10.0)
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, list) and data:
                fund = data[0]
                nav = fund.get("valorLiquidativo")
                dt_str = fund.get("fechaValorLiquidativo")
                if nav is not None and float(nav) > 0:
                    date_val = dt_str[:10] if dt_str else None
                    return round(float(nav), 6), date_val
    except Exception as e:
        logger.warning(f"MyInvestor API error for {isin}: {e}")
    return None, None


async def _fetch_ariva_price(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Early NAV from ARIVA.DE (fund-company quote "Fondsgesellschaft").
    Usually 12-24h ahead of FT / Finect / QueFondos / MyInvestor public feeds.
    Marked as lowest precision so any official source for the SAME date overrides it.
    The 4-decimal NAV is rebuilt as previous close + absolute change when consistent with the rounded quote.
    """
    if not (len(isin) == 12 and isin.isalnum()):
        return None, None
    try:
        client = _get_async_client()
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
        }
        resp = await client.get(
            f"https://www.ariva.de/search/search.m?searchname={isin}",
            headers=headers, timeout=8.0, follow_redirects=True,
        )
        if resp.status_code != 200:
            return None, None
        t = resp.text
        # Guard: must be the instrument page of this very ISIN (not a search/login page)
        if f"copyButton(this, '{isin}')" not in t:
            return None, None
        # Only the fund-company quote is a real NAV. Exchange quotes (Stuttgart, gettex, L&S...) are indicative.
        m_mk = re.search(r'id="market-dropdown"[\s\S]{0,800}?class="app-dropdown--state">\s*([^<]+)', t)
        if not m_mk or not m_mk.group(1).strip().lower().startswith("fondsgesellschaft"):
            return None, None
        m_q = re.search(r'instrument-header-quote">\s*([\d\.]+(?:,\d+)?)', t)
        m_d = re.search(r'instrument-header-last-time">\s*<span>(\d{2})\.(\d{2})\.(\d{2})</span>', t)
        if not m_q or not m_d:
            return None, None
        quote_raw = m_q.group(1)
        quote = float(quote_raw.replace(".", "").replace(",", "."))
        decimals = len(quote_raw.split(",")[1]) if "," in quote_raw else 0
        date_iso = f"20{m_d.group(3)}-{m_d.group(2)}-{m_d.group(1)}"
        price = quote
        m_close = re.search(r'id="close_for_push_[^"]+">\s*([\d\.]+)\s*<', t)
        m_chg = re.search(r'instrument-header-abs-change">\s*<span[^>]*>\s*([\-\+]?[\d\.]*,?\d+)', t)
        if m_close and m_chg:
            rebuilt = float(m_close.group(1)) + float(m_chg.group(1).replace(".", "").replace(",", "."))
            if abs(rebuilt - quote) <= 0.5 * (10 ** -decimals) + 1e-6:
                price = round(rebuilt, 4)
        if price > 0:
            return price, date_iso
    except Exception as e:
        logger.debug(f"ARIVA fetch error for {isin}: {e}")
    return None, None


_ONVISTA_IDS: dict[str, str] = {
    "IE0032126645": "7871243",
    "LU0261952682": "25573432",
    "IE00BYX5NH74": "134056262",
    "LU0171307068": "16536325",
    "LU0302296495": "29370671",
    "IE000QAZP7L2": "214954797",
    "IE0007201266": "72862739",
}


async def _fetch_onvista_nav(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Official fund-company NAV ("KVG" market, WM Datenservice) from onvista.
    Typically published the same evening, often 12-24h before FT / Morningstar / MyInvestor feeds.
    Exchange quotes (gettex, Stuttgart...) in the same payload are indicative and are ignored on purpose.
    A fund can expose several KVG notations (share classes / legacy): the newest date wins and, on a tie,
    the value closest to the last known NAV. If still ambiguous without a reference, the source abstains.
    """
    if not (len(isin) == 12 and isin.isalnum()):
        return None, None
    try:
        import json as _json
        client = _get_async_client()
        web_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
        }
        quote_list = []
        # 1. Primary: single HTTP GET to www.onvista.de/fonds/Fonds-{isin} (__NEXT_DATA__ JSON, no API rate limit)
        r_web = await client.get(
            f"https://www.onvista.de/fonds/Fonds-{isin}",
            headers=web_headers, timeout=10.0, follow_redirects=True,
        )
        if r_web.status_code == 200 and "__NEXT_DATA__" in r_web.text:
            m_nd = re.search(r'<script id="__NEXT_DATA__" type="application/json">([\s\S]*?)</script>', r_web.text)
            if m_nd:
                nd = _json.loads(m_nd.group(1))
                pp = (nd.get("props") or {}).get("pageProps") or {}
                snap = (pp.get("data") or {}).get("snapshot") or {}
                quote_list = (snap.get("quoteList") or {}).get("list") or []

        # 2. Fallback: api.onvista.de snapshot endpoint
        if not quote_list:
            api_headers = {
                "User-Agent": web_headers["User-Agent"],
                "Accept": "application/json",
                "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
            }
            ent = _ONVISTA_IDS.get(isin)
            if not ent:
                r = await client.get(
                    "https://api.onvista.de/api/v1/instruments/search",
                    params={"searchValue": isin, "limit": 5}, headers=api_headers, timeout=8.0,
                )
                if r.status_code == 200:
                    hit = next(
                        (e for e in r.json().get("list", [])
                         if str(e.get("isin") or "").upper() == isin and e.get("entityType") == "FUND"),
                        None,
                    )
                    if hit:
                        ent = str(hit["entityValue"])
                        _ONVISTA_IDS[isin] = ent
            if ent:
                r = await client.get(f"https://api.onvista.de/api/v1/funds/{ent}/snapshot", headers=api_headers, timeout=10.0)
                if r.status_code == 200:
                    quote_list = (r.json().get("quoteList") or {}).get("list") or []

        points = []
        for it in quote_list:
            m = it.get("market") or {}
            q = it.get("quote") or it
            if m.get("codeMarket") != "@_WM" and str(m.get("nameContributor") or "") != "KVG":
                continue
            if q.get("isoCurrency") not in (None, "EUR"):
                continue
            last, dt = q.get("last"), q.get("datetimeLast")
            if last is None or not dt or float(last) <= 0:
                continue
            points.append((str(dt)[:10], float(last)))
        if not points:
            return None, None
        newest = max(d for d, _ in points)
        vals = sorted({round(v, 6) for d, v in points if d == newest})
        if len(vals) == 1:
            return vals[0], newest
        ref, _ = _get_latest_cached_price(isin)
        if not ref:
            return None, None
        return min(vals, key=lambda v: abs(v - ref)), newest
    except Exception as e:
        logger.debug(f"onvista NAV fetch error for {isin}: {e}")
    return None, None


async def _fetch_morningstar_nav(isin: str) -> tuple[Optional[float], Optional[str]]:
    """Official NAV + valuation date from Morningstar's open screener endpoint (all UCITS universes)."""
    if not (len(isin) == 12 and isin.isalnum()):
        return None, None
    try:
        client = _get_async_client()
        r = await client.get(
            "https://lt.morningstar.com/api/rest.svc/klr5zyak8x/security/screener",
            params={
                "outputType": "json", "version": "1", "languageId": "es-ES", "currencyId": "EUR",
                "universeIds": "FOALL$$ALL",
                "securityDataPoints": "SecId|Name|ISIN|ClosePrice|ClosePriceDate",
                "filters": f"ISIN:IN:{isin}", "page": "1", "pageSize": "5",
            },
            headers={"Accept": "application/json"}, timeout=8.0,
        )
        if r.status_code != 200:
            return None, None
        for row in r.json().get("rows", []):
            if str(row.get("ISIN") or "").upper() == isin and row.get("ClosePrice") and row.get("ClosePriceDate"):
                return float(row["ClosePrice"]), str(row["ClosePriceDate"])[:10]
    except Exception as e:
        logger.debug(f"Morningstar NAV fetch error for {isin}: {e}")
    return None, None


SINGULAR_FUND_INDICES: dict[str, int] = {
    "ES0140794001": 24,  # Gamma Global, FI - Clase A
    "ES0140794019": 33,  # Gamma Global, FI - Clase Z
    "ES0157626005": 22,  # Lambda Universal, FI
    "ES0156506000": 23,  # Kappa, FI
    "ES0175902008": 25,  # Sigma Internacional, FI
}


async def _fetch_singular_official(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Fetch official 6-decimal NAV and valuation date directly from Singular Asset Management JSON API:
    https://www.singularam.es/wp-content/fund-datasheet/main.php?fndIndx=24&fm=...&to=...
    """
    fnd_idx = SINGULAR_FUND_INDICES.get(isin)
    if fnd_idx is None:
        return None, None
    try:
        now = datetime.now()
        fm_str = (now - timedelta(days=20)).strftime("%Y%m%d")
        to_str = (now + timedelta(days=1)).strftime("%Y%m%d")
        url = f"https://www.singularam.es/wp-content/fund-datasheet/main.php?fndIndx={fnd_idx}&fm={fm_str}&to={to_str}"
        client = _get_async_client()
        resp = await client.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                "Accept": "application/json, text/javascript, */*; q=0.01",
                "Referer": "https://www.singularam.es/gamma-global-fi-clase-a/",
            },
            timeout=10.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            prices = data.get("prices") or {}
            price_val = prices.get("price")
            dt_raw = str(prices.get("dateAsString") or "").strip()
            if price_val and float(price_val) > 0 and len(dt_raw) == 8 and dt_raw.isdigit():
                date_iso = f"{dt_raw[:4]}-{dt_raw[4:6]}-{dt_raw[6:8]}"
                return round(float(price_val), 6), _normalize_business_date(date_iso)
    except Exception as e:
        logger.debug(f"Singular AM official fetch error for {isin}: {e}")
    return None, None


HOROS_API_IDS: dict[str, str] = {
    "ES0146309002": "5a017ae36ccb761f259a0435",  # Horos Value Internacional FI
    "ES0146311008": "5acf59f6bf4c77472b24604e",  # Horos Value Iberia FI
}

HOROS_SHEET_IDS: dict[str, str] = {
    "ES0146309002": "1MpvXGcQcwhTX54UGoerorUKsQGgqDY-Mho9RWZ20E60",
}


async def _fetch_horos_official(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Fetch official daily NAV directly from Horos Asset Management (horosam.com JSON API),
    with automatic fallback to Horos's official public Google Sheet NAV ledger.
    """
    api_id = HOROS_API_IDS.get(isin)
    if not api_id:
        return None, None
    client = _get_async_client()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://horosam.com/fondos-de-inversion/horos-value-internacional/",
    }
    try:
        resp = await client.get(
            f"https://horosam.com/api/pricesLast_{api_id}.json",
            headers=headers,
            timeout=10.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            price_val = data.get("price")
            dt_raw = str(data.get("dateAsString") or "").strip()
            if price_val and float(price_val) > 0 and len(dt_raw) == 8 and dt_raw.isdigit():
                date_iso = f"{dt_raw[:4]}-{dt_raw[4:6]}-{dt_raw[6:8]}"
                return round(float(price_val), 6), _normalize_business_date(date_iso)
    except Exception as e:
        logger.debug(f"Horos AM JSON API error for {isin}: {e}")

    # Fallback: official Horos public Google Sheet CSV
    sheet_id = HOROS_SHEET_IDS.get(isin)
    if sheet_id:
        try:
            resp = await client.get(
                f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv",
                headers=headers,
                timeout=12.0,
            )
            if resp.status_code == 200 and resp.text:
                rows = list(csv.reader(resp.text.splitlines()))
                for row in reversed(rows[1:]):
                    if len(row) >= 2 and row[0].strip() and row[1].strip():
                        m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", row[0].strip())
                        if not m:
                            continue
                        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
                        dt_obj = datetime(y, mo, d)
                        if dt_obj.weekday() >= 5:
                            continue
                        val = float(row[1].strip().replace(",", "."))
                        if val > 0:
                            return round(val, 6), dt_obj.strftime("%Y-%m-%d")
        except Exception as e:
            logger.debug(f"Horos AM Google Sheet fallback error for {isin}: {e}")
    return None, None


async def _fetch_horos_history(isin: str) -> list[dict]:
    """Fetch complete official historical NAV ledger directly from horosam.com."""
    api_id = HOROS_API_IDS.get(isin)
    if not api_id:
        return []
    client = _get_async_client()
    try:
        resp = await client.get(
            f"https://horosam.com/api/pricesPure_{api_id}.json",
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "application/json",
                "Referer": "https://horosam.com/fondos-de-inversion/horos-value-internacional/",
            },
            timeout=12.0,
        )
        if resp.status_code == 200:
            arr = resp.json()
            if isinstance(arr, list):
                pts: dict[str, float] = {}
                for item in arr:
                    dt_raw = str(item.get("dateAsString") or "").strip()
                    p_val = item.get("price")
                    if p_val and float(p_val) > 0 and len(dt_raw) == 8 and dt_raw.isdigit():
                        d_iso = f"{dt_raw[:4]}-{dt_raw[4:6]}-{dt_raw[6:8]}"
                        try:
                            if datetime.strptime(d_iso, "%Y-%m-%d").weekday() >= 5:
                                continue
                        except ValueError:
                            continue
                        pts[d_iso] = round(float(p_val), 4)
                if pts:
                    return [{"date": d, "price": p} for d, p in sorted(pts.items())]
    except Exception as e:
        logger.debug(f"Horos AM history error for {isin}: {e}")
    return []


async def _fetch_comdirect_nav(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Fetch official KAG (Fondsgesellschaft) fund NAV in EUR from comdirect.de.
    Ignores intraday secondary-market exchange quotes (e.g. gettex/Quotrix).
    """
    if not (len(isin) == 12 and isin.isalnum()):
        return None, None
    try:
        client = _get_async_client()
        url = f"https://www.comdirect.de/inf/fonds/{isin}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
        }
        resp = await client.get(url, headers=headers, timeout=10.0)
        if resp.status_code != 200:
            return None, None
        m = re.search(
            r'Börse:\s*([^,]+),\s*Kurs:\s*([\d.,]+)\s*EUR,\s*Stand:\s*vom\s*(\d{2})\.(\d{2})\.(\d{4})',
            resp.text,
        )
        if not m:
            return None, None
        boerse, raw_price, dd, mm, yyyy = m.groups()
        if boerse.strip().lower() != "fondsgesellschaft":
            return None, None
        price = float(raw_price.replace(".", "").replace(",", "."))
        if price > 0:
            return round(price, 6), f"{yyyy}-{mm}-{dd}"
    except Exception as e:
        logger.debug(f"comdirect NAV fetch error for {isin}: {e}")
    return None, None


# Tie-break priority between sources reporting the SAME date (the date itself always wins first).
NAV_SOURCE_PRIORITY: dict[str, float] = {
    "myinvestor": 8, "singular": 7.5, "horos": 7.5, "azvalor": 7, "cobas": 7, "blackrock": 7,
    "onvista": 6.5, "quefondos": 6, "finect": 6, "morningstar": 5.5,
    "ft": 5, "yahoo": 4, "investing": 3, "comdirect": 2.5, "ariva": 1,
}


def _build_nav_fetch_tasks(isin: str, ticker: str | None) -> tuple[list[str], list]:
    """Every NAV source that applies to `isin`, as (names, coroutines) to be awaited together."""
    pairs = [
        ("myinvestor", _fetch_myinvestor_price(isin)),
        ("ft", _fetch_ft_official(isin)),
        ("investing", _fetch_investing_price(isin)),
        ("quefondos", _fetch_quefondos_price(isin)),
        ("finect", _fetch_finect_price(isin)),
        ("onvista", _fetch_onvista_nav(isin)),
        ("morningstar", _fetch_morningstar_nav(isin)),
        ("comdirect", _fetch_comdirect_nav(isin)),
        ("ariva", _fetch_ariva_price(isin)),
    ]
    if isin in SINGULAR_FUND_INDICES:
        pairs.append(("singular", _fetch_singular_official(isin)))
    if isin in HOROS_API_IDS:
        pairs.append(("horos", _fetch_horos_official(isin)))
    if isin.startswith("ES011261"):
        pairs.append(("azvalor", _fetch_azvalor_official(isin)))
    if isin in COBAS_PRODUCT_SLUGS or isin.startswith("ES011919") or isin == "LU1598719752":
        pairs.append(("cobas", _fetch_cobas_official(isin)))
    if isin in BLACKROCK_PRODUCT_URLS or isin == "LU0171307068":
        pairs.append(("blackrock", _fetch_blackrock_official(isin)))
    if ticker:
        pairs.append(("yahoo", _fetch_yahoo_price(ticker)))
    return [n for n, _ in pairs], [c for _, c in pairs]


async def get_nav_source_report(isin: str, ticker: str | None = None) -> dict:
    """Diagnostics: what each NAV source reports right now for `isin`, and which one the pipeline would pick."""
    ticker = KNOWN_TICKERS.get(isin) or ticker
    names, tasks = _build_nav_fetch_tasks(isin, ticker)
    results = await asyncio.gather(*[_with_timeout(t) for t in tasks], return_exceptions=True)
    ref_price, ref_date = _get_latest_cached_price(isin)
    is_usd_fund = isin in USD_DENOMINATED_ISINS
    rows = []
    for name, res in zip(names, results):
        price, date = res if isinstance(res, tuple) and len(res) == 2 else (None, None)
        if price and date and is_usd_fund and name not in EUR_ALREADY_SOURCES:
            fx_rate = await _get_eurusd_rate(date)
            if fx_rate and fx_rate > 0:
                price = round(price / fx_rate, 4)
            else:
                price = None
        plausible = bool(price) and (not ref_price or abs(price - ref_price) / ref_price <= MAX_NAV_JUMP)
        rows.append({"source": name, "price": price, "date": date, "plausible": plausible,
                     "priority": NAV_SOURCE_PRIORITY.get(name, 2)})
    valid = [r for r in rows if r["price"] and r["date"] and r["plausible"]]
    valid.sort(key=lambda r: (r["date"], r["priority"]), reverse=True)
    return {
        "isin": isin, "stored": {"price": ref_price, "date": ref_date},
        "selected": valid[0] if valid else None,
        "sources": sorted(rows, key=lambda r: (r["date"] or "", r["priority"]), reverse=True),
    }


async def _fetch_finect_price(isin: str) -> tuple[Optional[float], Optional[str]]:
    """Fetch NAV and date from Finect Spanish fund portal."""
    slug = FINECT_SLUGS.get(isin, isin)
    try:
        url = f"https://www.finect.com/fondos-inversion/{slug}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        client = _get_async_client()
        resp = await client.get(url, headers=headers, timeout=8.0)
        if resp.status_code == 200:
            m_quote = re.search(r'lastQuote.*?(?:datetime|date).*?(\d{4}-\d{2}-\d{2}).*?price.*?([\d\.]+)', resp.text)
            if m_quote:
                d_str, p_str = m_quote.group(1), m_quote.group(2)
                return float(p_str), d_str
            # Fallback to schema Offer price
            m_price = re.search(r'["\']@type["\']:\s*["\']Offer["\'].*?["\']price["\']:\s*["\']([\d\.]+)["\']', resp.text)
            if m_price:
                return float(m_price.group(1)), None
    except Exception as e:
        logger.debug(f"Finect fetch error for {isin}: {e}")
    return None, None


INVESTING_FUND_SLUGS: dict[str, str] = {
    "ES0112611001": "azvalor-internacional-fi",
    "ES0112609005": "azvalor-iberia-fi",
    "ES0112612009": "azvalor-capital-fi",
    "ES0112613007": "azvalor-blue-chips-fi",
    "ES0112614005": "azvalor-managers-fi",
    "LU0302296495": "dnb-fund-technology-retail-a-eure",
    "LU0996182563": "amundi-msci-wrld-ae-c",
    "LU2145461757": "robeco-smart-energy-equities-d-eur",
    "IE00BM95B621": "polar-capital-funds-plc---polar-c",
    "LU1623762843": "carmignac-portfolio-credit-a-eur",
    "LU1598719752": "cobas-lux-sicav---cobas-internati",
    "IE00BYX5NX33": "fidelity-msci-world-index-eur-p-a",
    "IE00BYX5M476": "fidelity-msci-emerging-markets-in",
    "IE00BYX5NH74": "fidelity-msci-japan-index-eur-p-a",
    "LU0261952682": "fidelity-funds---euro-stoxx-50-fu",
    "IE000ZYRH0Q7": "ishares-developed-world-index-d-a",
    "IE000QAZP7L2": "ishares-emerging-market-index-s-e",
}


def _fetch_investing_sync(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Synchronous fetch for Investing.com using standard urllib.request with mobile Safari headers.
    This seamlessly passes Cloudflare's bot heuristics where HTTP/2 / async clients get blocked.
    """
    slug = INVESTING_FUND_SLUGS.get(isin, isin.lower())
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    }
    for domain in ["m.es.investing.com", "es.investing.com"]:
        url = f"https://{domain}/funds/{slug}"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=6) as resp:
                if resp.status == 200:
                    html = resp.read().decode("utf-8", "ignore")
                    m_p = re.search(r'class=[\'"]lastInst pid-\d+-last[\'"]>\s*([\d\.,]+)', html)
                    m_d = re.search(r'class=[\'"]pid-\d+-time[\'"]>([^<]+)<', html)
                    if m_p:
                        raw_p = m_p.group(1).strip()
                        if "." in raw_p and "," in raw_p:
                            clean_p = raw_p.replace(".", "").replace(",", ".")
                        elif "," in raw_p:
                            clean_p = raw_p.replace(",", ".")
                        else:
                            clean_p = raw_p
                        price = float(clean_p)

                        date_str = None
                        if m_d:
                            t_str = m_d.group(1).strip()
                            if "/" in t_str:
                                parts = t_str.split("/")
                                if len(parts) == 2:
                                    day, month = int(parts[0]), int(parts[1])
                                    now = datetime.now()
                                    year = now.year
                                    if month == 12 and now.month == 1:
                                        year -= 1
                                    date_str = f"{year:04d}-{month:02d}-{day:02d}"
                                elif len(parts) == 3:
                                    date_str = f"{parts[2]}-{int(parts[1]):02d}-{int(parts[0]):02d}"
                            elif ":" in t_str:
                                date_str = get_previous_business_date()
                        return price, date_str
        except Exception:
            pass
    return None, None


async def _fetch_investing_price(isin: str) -> tuple[Optional[float], Optional[str]]:
    """Fetch latest NAV and date from Investing.com (es.investing.com)."""
    return await asyncio.to_thread(_fetch_investing_sync, isin)


async def _fetch_ft_official(isin: str) -> tuple[Optional[float], Optional[str]]:
    """
    Fetch latest official NAV and date from Financial Times Markets fund tearsheets.
    FT receives direct daily NAV feeds reported by European fund managers (Fidelity, Blackrock, DNB, etc.).
    """
    if isin == "IE00B4ND3602":
        return None, None

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    client = _get_async_client()
    ft_urls = (
        [
            f"https://markets.ft.com/data/funds/tearsheet/summary?s={isin}:USD",
            f"https://markets.ft.com/data/funds/tearsheet/summary?s={isin}",
        ]
        if isin in USD_DENOMINATED_ISINS
        else [
            f"https://markets.ft.com/data/funds/tearsheet/summary?s={isin}:EUR",
            f"https://markets.ft.com/data/funds/tearsheet/summary?s={isin}",
        ]
    )
    for url in ft_urls:
        try:
            resp = await client.get(url, headers=headers, timeout=8.0)
            if resp.status_code == 200 and "mod-ui-data-list__value" in resp.text:
                p_match = re.search(r'class="mod-ui-data-list__value">([0-9\.,]+)</span>', resp.text)
                d_match = re.search(r'as of ([A-Za-z]+ \d{1,2} \d{4})', resp.text)
                if p_match:
                    price = float(p_match.group(1).replace(",", ""))
                    date_str = None
                    if d_match:
                        try:
                            date_str = datetime.strptime(d_match.group(1), "%b %d %Y").strftime("%Y-%m-%d")
                        except Exception:
                            date_str = None
                    return price, date_str
        except Exception as e:
            logger.warning(f"Financial Times tearsheet error for {isin} ({url}): {e}")
    return None, None


def _sync_fetch_yahoo_price(ticker: str) -> tuple[Optional[float], Optional[str]]:
    """Synchronous worker for Yahoo Finance price fetch with fast chart quote priority for live assets."""
    is_live_asset = bool(ticker and (ticker.endswith(".DE") or ticker.endswith(".L") or ("." not in ticker and not ticker.startswith("0P000"))))

    # 1. Try fast Yahoo chart quote first (<50ms, accurate regular price) ONLY for live-traded assets
    if is_live_asset:
        try:
            from app.routers.market import _fetch_yahoo_chart_quote
            cq = _fetch_yahoo_chart_quote(ticker)
            if cq and cq.get("price") and float(cq["price"]) > 0:
                price = float(cq["price"])
                dt_str = datetime.now().strftime("%Y-%m-%d")
                return price, dt_str
        except Exception as e:
            logger.debug(f"Fast chart quote fallback for {ticker}: {e}")

    # 2. Try yfinance fast_info and history (yields true historical trade date from bar index)
    try:
        t = yf.Ticker(ticker)
        info = getattr(t, "fast_info", None)
        live_price = getattr(info, "last_price", None) or getattr(info, "regular_market_price", None) if info else None

        hist = t.history(period="5d")
        if len(hist) > 0:
            last_date = str(hist.index[-1].date())
            price = float(hist["Close"].iloc[-1]) if ticker.startswith("0P000") else (float(live_price) if (live_price is not None and live_price > 0) else float(hist["Close"].iloc[-1]))
            return price, last_date
        elif live_price and live_price > 0:
            return float(live_price), datetime.now().strftime("%Y-%m-%d") if is_live_asset else get_previous_business_date()
    except Exception as e:
        logger.warning(f"Yahoo Finance error for {ticker}: {e}")

    # 3. If ticker is PPFB.DE, try EGLN.L (same iShares Physical Gold ETC in EUR on London)
    if ticker == "PPFB.DE":
        try:
            from app.routers.market import _fetch_yahoo_chart_quote
            cq = _fetch_yahoo_chart_quote("EGLN.L")
            if cq and cq.get("price") and float(cq["price"]) > 0:
                price = float(cq["price"])
                dt_str = datetime.now().strftime("%Y-%m-%d")
                return price, dt_str
        except Exception:
            pass

    return None, None


async def _fetch_yahoo_price(ticker: str) -> tuple[Optional[float], Optional[str]]:
    """Fetch latest price and date from Yahoo Finance offloaded to a worker thread."""
    return await asyncio.to_thread(_sync_fetch_yahoo_price, ticker)


async def _fetch_quefondos_price(isin: str) -> tuple[Optional[float], Optional[str]]:
    """Fetch NAV and date from Quefondos public fund page."""
    try:
        url = f"https://www.quefondos.com/es/fondos/ficha/index.html?isin={isin}"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        client = _get_async_client()
        resp = await client.get(url, headers=headers, timeout=8.0)
        if resp.status_code == 200:
            price = None
            date_str = None

            m_price = re.search(r"Valor liquidativo:.*?([\d\.]+,\d+)\s*EUR", resp.text, re.DOTALL | re.IGNORECASE)
            if m_price:
                price = float(m_price.group(1).replace(".", "").replace(",", "."))

            m_date = re.search(r"Valor liquidativo:.*?Fecha:.*?(\d{2}/\d{2}/\d{4})", resp.text, re.DOTALL | re.IGNORECASE)
            if m_date:
                parts = m_date.group(1).split("/")
                if len(parts) == 3:
                    date_str = f"{parts[2]}-{parts[1]}-{parts[0]}"
            else:
                dates = re.findall(r"\b(\d{2}/\d{2}/\d{4})\b", resp.text)
                if dates:
                    parts = dates[0].split("/")
                    if len(parts) == 3:
                        date_str = f"{parts[2]}-{parts[1]}-{parts[0]}"

            if price is not None:
                return price, date_str
    except Exception as e:
        logger.warning(f"Quefondos error for {isin}: {e}")
    return None, None


async def _fetch_morningstar_price(isin: str) -> Optional[float]:
    """
    Fetch NAV from Morningstar public endpoint.
    Uses the public search + quote endpoint (no auth required).
    """
    if not (len(isin) == 12 and isin.isalnum()):
        return None
    try:
        client = _get_async_client()
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json, text/html, */*",
        }
        api_url = f"https://api.morningstar.com/v2/search/securities?term={isin}&limit=1"
        resp = await client.get(api_url, headers=headers, timeout=10.0)
        if resp.status_code == 200:
            data = resp.json()
            results = data.get("results", [])
            if results:
                return float(results[0].get("nav", 0) or 0) or None
    except Exception as e:
        logger.warning(f"Morningstar error for {isin}: {e}")
    return None


def _sync_fetch_yahoo_history(ticker: str, yf_period: str) -> list[dict]:
    """Fetch history from yfinance in a synchronous worker thread to avoid event loop blocking."""
    try:
        t = yf.Ticker(ticker)
        hist = t.history(period=yf_period)
        if not hist.empty and len(hist) > 1:
            return [
                {"date": str(idx.date()), "price": round(float(row["Close"]), 4)}
                for idx, row in hist.iterrows()
                if float(row["Close"]) > 0
            ]
    except Exception as e:
        logger.debug(f"Yahoo history error for {ticker}: {e}")
    return []


def _get_period_cutoff(period: str) -> str | None:
    now = datetime.now()
    if period in ["5d", "1w"]:
        return (now - timedelta(days=7)).strftime("%Y-%m-%d")
    elif period in ["1m", "1mo"]:
        return (now - timedelta(days=30)).strftime("%Y-%m-%d")
    elif period in ["3m", "3mo"]:
        return (now - timedelta(days=90)).strftime("%Y-%m-%d")
    elif period in ["6m", "6mo"]:
        return (now - timedelta(days=180)).strftime("%Y-%m-%d")
    elif period == "ytd":
        return f"{now.year}-01-01"
    elif period in ["1y", "12mo"]:
        return (now - timedelta(days=365)).strftime("%Y-%m-%d")
    elif period in ["2y"]:
        return (now - timedelta(days=730)).strftime("%Y-%m-%d")
    elif period in ["3y"]:
        return (now - timedelta(days=365 * 3)).strftime("%Y-%m-%d")
    elif period in ["5y"]:
        return (now - timedelta(days=365 * 5)).strftime("%Y-%m-%d")
    return None


_history_cache: dict[str, tuple[datetime, list[dict]]] = {}


def _merge_db_recent_prices_into_history(isin: str, res: list[dict], is_live_traded: bool = False) -> list[dict]:
    """Merge any newer or authoritative points from DB PriceCache into historical series."""
    try:
        from app.database import SessionLocal
        from app.models import PriceCache
        db_s = SessionLocal()
        try:
            recent_prices = db_s.query(PriceCache).filter(PriceCache.isin == isin).all()
            existing_dates = {h["date"]: idx for idx, h in enumerate(res)}
            for rp in recent_prices:
                if rp.price is not None and rp.price > 0:
                    if is_live_traded and rp.source not in ("live_yahoo", "history_sync"):
                        continue
                    if rp.date in existing_dates:
                        res[existing_dates[rp.date]]["price"] = round(rp.price, 4)
                    else:
                        res.append({"date": rp.date, "price": round(rp.price, 4)})
            res.sort(key=lambda x: x["date"])
        finally:
            db_s.close()
    except Exception:
        pass
    return res


async def _fetch_full_price_history_impl(isin: str, ticker: str | None = None) -> list[dict]:
    """
    Fetch FULL ("max") historical series for an asset once.
    All shorter periods (5d, 1m, 3m, 6m, ytd, 1y, 2y, 5y, all) are sliced in-memory in <0.02ms!
    """
    ticker = KNOWN_TICKERS.get(isin) or ticker
    max_key = f"{isin}:{ticker}:max"

    if isin == "TR_TRANSFER":
        res = [
            {"date": "2025-08-01", "price": 1.0},
            {"date": "2025-10-29", "price": 1.0},
            {"date": "2026-01-01", "price": 0.0},
            {"date": "2026-01-15", "price": 0.0},
            {"date": datetime.now().strftime("%Y-%m-%d"), "price": 0.0},
        ]
        _history_cache[max_key] = (datetime.now(), res)
        return res

    if isin == "ES0000012411":
        pts: dict[str, float] = {"2026-10-26": 1.12806}
        try:
            if SessionLocal and PriceCache:
                db_s = SessionLocal()
                try:
                    rows = db_s.query(PriceCache).filter(PriceCache.isin == isin).order_by(PriceCache.date.asc()).all()
                    for r in rows:
                        if r.price and r.price > 0 and r.source != "purchase_fixed":
                            pts[r.date] = round(float(r.price), 6)
                finally:
                    db_s.close()
        except Exception:
            pass
        curr_p, curr_d = await get_price_with_date(isin)
        prev_c = _price_cache.get(isin, {}).get("prev_close")
        prev_b = get_previous_business_date()
        if prev_c and prev_c > 0 and prev_b and (not curr_d or prev_b < curr_d):
            pts.setdefault(prev_b, round(float(prev_c), 6))
        if curr_p and curr_p > 0:
            pts[curr_d or datetime.now().strftime("%Y-%m-%d")] = round(float(curr_p), 6)
        res = [{"date": d, "price": p} for d, p in sorted(pts.items())]
        _history_cache[max_key] = (datetime.now(), res)
        return res

    if isin == TR_CASH_ISIN:
        res = _compute_tr_cash_schedule()
        _history_cache[max_key] = (datetime.now(), res)
        return res

    # 0. Indexa EPSV official CSV dataset (full ledger since 2018)
    if isin.startswith("0192") or isin == "0192#0011":
        indexa_hist = await _fetch_indexa_epsv_history(isin, period="max")
        if indexa_hist:
            indexa_hist = _merge_db_recent_prices_into_history(isin, indexa_hist)
            _history_cache[max_key] = (datetime.now(), indexa_hist)
            return indexa_hist

        y_ticker = ticker or KNOWN_TICKERS.get(isin) or "0P0001FTQ7.F"
        try:
            raw_hist = await asyncio.to_thread(_sync_fetch_yahoo_history, y_ticker, "max")
            if raw_hist:
                res = []
                for h in raw_hist:
                    if h.get("price") and h["price"] > 0:
                        mapped_d = _map_morningstar_to_indexa_date(h["date"])
                        res.append({"date": mapped_d, "price": round(h["price"], 4)})
                res = _merge_db_recent_prices_into_history(isin, res)
                _history_cache[max_key] = (datetime.now(), res)
                return res
        except Exception as e:
            logger.debug(f"Yahoo history error for Indexa {y_ticker}: {e}")

    # 0b. Azvalor official client portal (full dataset)
    if isin.startswith("ES011261"):
        az_hist = await _fetch_azvalor_history(isin, period="max")
        if az_hist:
            az_hist = _merge_db_recent_prices_into_history(isin, az_hist)
            _history_cache[max_key] = (datetime.now(), az_hist)
            return az_hist

    # 0b2. Horos AM official JSON ledger (full dataset since 2018)
    if isin in HOROS_API_IDS:
        horos_hist = await _fetch_horos_history(isin)
        if horos_hist:
            horos_hist = _merge_db_recent_prices_into_history(isin, horos_hist)
            _history_cache[max_key] = (datetime.now(), horos_hist)
            return horos_hist

    # 0c. BlackRock official chart data (full dataset)
    if isin in BLACKROCK_PRODUCT_URLS or isin == "LU0171307068":
        blk_hist = await _fetch_blackrock_history(isin, period="max")
        if blk_hist:
            blk_hist = _merge_db_recent_prices_into_history(isin, blk_hist)
            _history_cache[max_key] = (datetime.now(), blk_hist)
            return blk_hist

    # 1. Yahoo Finance full history ("max") offloaded to thread
    if ticker:
        try:
            res = await asyncio.to_thread(_sync_fetch_yahoo_history, ticker, "max")
            if res:
                if isin in USD_DENOMINATED_ISINS:
                    fx_map = await asyncio.to_thread(_sync_fetch_eurusd_map, "max")
                    if fx_map:
                        fx_dates = sorted(fx_map.keys())
                        converted = []
                        fx_idx = 0
                        for pt in res:
                            d = pt["date"]
                            while fx_idx + 1 < len(fx_dates) and fx_dates[fx_idx + 1] <= d:
                                fx_idx += 1
                            rate = fx_map.get(d) or fx_map[fx_dates[fx_idx]]
                            if rate and rate > 0:
                                converted.append({"date": d, "price": round(pt["price"] / rate, 4)})
                        if converted:
                            res = converted
                is_live_traded = is_live_traded_asset(isin, ticker)
                res = _merge_db_recent_prices_into_history(isin, res, is_live_traded=is_live_traded)
                _history_cache[max_key] = (datetime.now(), res)
                return res
        except Exception as e:
            logger.debug(f"Yahoo history error for {ticker}: {e}")

    # 2. Fallback: PriceCache & Transactions in DB
    try:
        from app.database import SessionLocal
        from app.models import PriceCache, Transaction
        points_dict = {}
        db = SessionLocal()
        try:
            txs = db.query(Transaction).filter(Transaction.isin == isin).order_by(Transaction.date.asc()).all()
            for tx in txs:
                is_traspaso = "traspaso" in (tx.notes or "").lower() or "coste fiscal" in (tx.notes or "").lower()
                if is_traspaso:
                    continue
                p = tx.price or (tx.amount / tx.shares if tx.shares > 0 else 0)
                if p > 0:
                    d_str = str(tx.date)[:10]
                    points_dict[d_str] = round(float(p), 4)

            cached_rows = db.query(PriceCache).filter(PriceCache.isin == isin).order_by(PriceCache.date.asc()).all()
            for row in cached_rows:
                if row.price is not None and row.price >= 0:
                    points_dict[row.date] = round(float(row.price), 4)
        finally:
            db.close()

        current, current_date = await get_price_with_date(isin, ticker)
        if current is not None and current >= 0:
            t_date = current_date or datetime.now().strftime("%Y-%m-%d")
            points_dict[t_date] = round(float(current), 4)

        if points_dict:
            sorted_pts = [{"date": d, "price": p} for d, p in sorted(points_dict.items())]
            _history_cache[max_key] = (datetime.now(), sorted_pts)
            return sorted_pts
    except Exception as e:
        logger.warning(f"Error querying historical records for {isin}: {e}")

    current = await get_current_price(isin, ticker)
    if current is not None and current >= 0:
        res = [{"date": datetime.now().strftime("%Y-%m-%d"), "price": round(float(current), 4)}]
        _history_cache[max_key] = (datetime.now(), res)
        return res

    return []


async def get_price_history(
    isin: str,
    ticker: str | None = None,
    period: str = "1y",
) -> list[dict]:
    """
    Get historical prices for charting.
    Returns list of {"date": "YYYY-MM-DD", "price": float}.
    Always caches full 'max' series per asset with singleflight deduplication so any period slice is <0.02ms.
    """
    ticker = KNOWN_TICKERS.get(isin) or ticker
    cache_key = f"{isin}:{ticker}:{period}"
    max_key = f"{isin}:{ticker}:max"

    # 1. Direct hit in history cache for requested period
    if cache_key in _history_cache:
        ts, cached_data = _history_cache[cache_key]
        if (datetime.now() - ts).total_seconds() < 3600:
            return cached_data

    cutoff = _get_period_cutoff(period)

    # 2. Check if 'max' (full inception history) is cached -> guaranteed complete, slice immediately!
    if max_key in _history_cache:
        ts, max_data = _history_cache[max_key]
        if (datetime.now() - ts).total_seconds() < 3600 and max_data:
            sliced = max_data if cutoff is None else [p for p in max_data if p["date"] >= cutoff]
            _history_cache[cache_key] = (ts, sliced)
            return sliced

    # 3. Singleflight deduplication: if another coroutine is already fetching 'max' history for this ISIN, await it!
    inflight_task = _inflight_history.get(isin)
    if inflight_task is None or inflight_task.done():
        inflight_task = asyncio.create_task(_fetch_full_price_history_impl(isin, ticker))
        _inflight_history[isin] = inflight_task

    try:
        full_data = await asyncio.shield(inflight_task)
    finally:
        if _inflight_history.get(isin) is inflight_task and inflight_task.done():
            _inflight_history.pop(isin, None)

    if not full_data:
        return []

    sliced = full_data if cutoff is None else [p for p in full_data if p["date"] >= cutoff]
    _history_cache[cache_key] = (datetime.now(), sliced)
    return sliced
