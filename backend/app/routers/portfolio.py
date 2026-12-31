from app.services.backtest_service import get_historical_market_monthly_df, calculate_portfolio_backtest
"""Portfolio router — summary, positions, performance."""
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
from fastapi import APIRouter, Depends, HTTPException, Header
from fastapi.responses import StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import logging

from app.database import get_db, SessionLocal
from app.models import Asset, Transaction, PriceCache, UserGoal
from app.schemas import PortfolioSummary, PositionOut, PerformancePoint, UpdatePriceRequest, UserGoalOut, UserGoalUpdate
from app.services.price_service import get_current_price, get_price_with_date, get_price_history, _price_cache, KNOWN_TICKERS
from app.services.finance_engine import (
    calculate_positions,
    calculate_portfolio_value_series,
    calculate_portfolio_nav_series,
    calculate_twr,
    calculate_cagr,
    calculate_volatility,
    calculate_max_drawdown,
    calculate_sharpe,
    calculate_period_return,
    calculate_xirr,
    calculate_position_xirr,
    calculate_enhanced_kpis,
    is_internal_traspaso,
    calculate_traspaso_balances,
)
from app.routers.auth import get_current_user_id, get_optional_user_id

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])
logger = logging.getLogger(__name__)


def _get_all_transactions(db: Session, user_id: str = "asier", broker: str | None = None) -> list[dict]:
    query = db.query(Transaction)
    if user_id:
        query = query.filter(Transaction.user_id == user_id)
    if broker and broker.lower() not in ["all", "todos"]:
        b_clean = broker.lower().replace("_", "").replace("-", "")
        if b_clean in ("traderepublic", "tr"):
            query = query.filter(Transaction.broker.in_(["traderepublic", "trade_republic"]))
        else:
            query = query.filter(Transaction.broker == broker.lower())
    rows = query.order_by(Transaction.date).all()
    assets_map = {a.isin: a.name for a in db.query(Asset).all()}
    return [
        {
            "id": t.id,
            "isin": t.isin,
            "asset_name": assets_map.get(t.isin) or t.notes or t.isin,
            "name": assets_map.get(t.isin) or t.notes or t.isin,
            "type": t.type,
            "shares": t.shares,
            "price": t.price,
            "amount": t.amount,
            "date": t.date,
            "broker": t.broker or "myinvestor",
            "notes": t.notes,
        }
        for t in rows
    ]


def _get_asset(db: Session, isin: str) -> Asset | None:
    return db.query(Asset).filter(Asset.isin == isin).first()


_summary_cache: dict[str, tuple[datetime, PortfolioSummary]] = {}
_positions_cache: dict[str, tuple[datetime, list[PositionOut]]] = {}
_gap_checked_isins: set[str] = set()


@router.get("/summary", response_model=PortfolioSummary)
async def get_portfolio_summary(user_id: str = Depends(get_current_user_id), broker: str | None = None, db: Session = Depends(get_db)):
    """Return overall portfolio KPIs."""
    cache_key = f"{user_id}:{broker or 'all'}"
    if cache_key in _summary_cache:
        ts, cached_summary = _summary_cache[cache_key]
        if (datetime.now() - ts).total_seconds() < 20:
            return cached_summary

    transactions = _get_all_transactions(db, user_id, broker=broker)
    if not transactions:
        return PortfolioSummary(
            total_value=0,
            total_invested=0,
            total_pnl=0,
            total_pnl_pct=0,
            num_positions=0,
            last_updated=datetime.now().isoformat(),
        )

    positions = calculate_positions(transactions)
    all_assets = {a.isin: a for a in db.query(Asset).all()}
    active_positions = {
        isin: pos for isin, pos in positions.items()
        if pos["shares"] > 0.0001
        and isin != "TR_TRANSFER"
        and not isin.startswith("TR_")
    }

    async def _fetch_pos_val(isin, pos):
        asset = all_assets.get(isin)
        ticker = asset.ticker if asset else None
        price = await get_current_price(isin, ticker)
        effective_price = price if (price is not None and price >= 0) else pos["avg_cost"]
        return round(pos["shares"] * effective_price, 2), round(pos["invested_amount"], 2)

    pos_results = await asyncio.gather(*[_fetch_pos_val(isin, pos) for isin, pos in active_positions.items()], return_exceptions=True)
    total_value = sum(r[0] for r in pos_results if isinstance(r, tuple))
    total_invested = sum(r[1] for r in pos_results if isinstance(r, tuple))

    # Account for cash in transit and deferred fiscal cost basis in transit during internal fund transfers (traspasos)
    all_user_tx = transactions if not broker or broker.lower() in ["all", "todos"] else _get_all_transactions(db, user_id, broker=None)
    global_tb = calculate_traspaso_balances(all_user_tx)
    if broker and broker.lower() not in ["all", "todos"]:
        b_clean = broker.lower().replace("_", "").replace("-", "")
        traspaso_balances = {k: v for k, v in global_tb.items() if k.lower().replace("_", "").replace("-", "") == b_clean}
    else:
        traspaso_balances = global_tb

    cash_in_transit = sum(d["market_value"] for d in traspaso_balances.values())
    cost_in_transit = sum(d["cost_basis"] for d in traspaso_balances.values())
    total_value += cash_in_transit
    total_invested += cost_in_transit

    total_pnl = total_value - total_invested
    total_pnl_pct = (total_pnl / total_invested * 100) if total_invested > 0 else 0
    num_pos = len(active_positions) + len(traspaso_balances)

    enhanced = calculate_enhanced_kpis(transactions, total_value)

    summary_out = PortfolioSummary(
        total_value=round(total_value, 2),
        total_invested=round(total_invested, 2),
        total_pnl=round(total_pnl, 2),
        total_pnl_pct=round(total_pnl_pct, 2),
        num_positions=num_pos,
        last_updated=datetime.now().isoformat(),
        irr=enhanced.get("irr"),
        realized_pnl=enhanced.get("realized_pnl"),
        monthly_pace=enhanced.get("monthly_pace"),
        contribution_streak_months=enhanced.get("contribution_streak_months"),
        total_contributions_count=enhanced.get("total_contributions_count"),
    )
    _summary_cache[cache_key] = (datetime.now(), summary_out)
    return summary_out


@router.get("/goal", response_model=UserGoalOut)
def get_user_goal(user_id: str = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """Retrieve user portfolio net worth goal."""
    goal = db.query(UserGoal).filter(UserGoal.user_id == user_id).first()
    if not goal:
        goal = UserGoal(user_id=user_id, name="Patrimonio neto", target_amount=100000.0)
        db.add(goal)
        db.commit()
        db.refresh(goal)
    return goal


@router.put("/goal", response_model=UserGoalOut)
def update_user_goal(goal_in: UserGoalUpdate, user_id: str = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """Update user portfolio net worth goal."""
    goal = db.query(UserGoal).filter(UserGoal.user_id == user_id).first()
    if not goal:
        goal = UserGoal(
            user_id=user_id,
            name=goal_in.name or "Patrimonio neto",
            target_amount=goal_in.target_amount,
            target_date=goal_in.target_date,
        )
        db.add(goal)
    else:
        goal.target_amount = goal_in.target_amount
        if goal_in.name:
            goal.name = goal_in.name
        if goal_in.target_date is not None:
            goal.target_date = goal_in.target_date
    db.commit()
    db.refresh(goal)
    return goal



@router.get("/positions", response_model=list[PositionOut])
async def get_positions(user_id: str = Depends(get_current_user_id), broker: str | None = None, refresh: bool = False, db: Session = Depends(get_db)):
    """Return all current positions with live prices, valuation dates, and broker tags."""
    cache_key = f"{user_id}:{broker or 'all'}"
    if refresh:
        _price_cache.clear()
        _positions_cache.clear()
        _summary_cache.clear()
    elif cache_key in _positions_cache:
        ts, cached_positions = _positions_cache[cache_key]
        if (datetime.now() - ts).total_seconds() < 20:
            return cached_positions

    transactions = _get_all_transactions(db, user_id, broker=broker)
    if not transactions:
        return []

    positions = calculate_positions(transactions)
    active_positions = {isin: pos for isin, pos in positions.items() if pos["shares"] > 0.0001}
    all_assets = {a.isin: a for a in db.query(Asset).all()}

    # Batch-load recent PriceCache rows for all active ISINs in a single DB query (avoids 15+ SessionLocal calls)
    cached_by_isin: dict[str, list[PriceCache]] = {}
    if active_positions:
        all_cached_rows = (
            db.query(PriceCache)
            .filter(PriceCache.isin.in_(list(active_positions.keys())), PriceCache.price > 0)
            .order_by(PriceCache.isin, PriceCache.date.desc())
            .all()
        )
        for row in all_cached_rows:
            lst = cached_by_isin.setdefault(row.isin, [])
            if len(lst) < 15:
                lst.append(row)

    result = []
    total_value = 0.0

    async def _fetch_position_bundle(isin, pos):
        asset = all_assets.get(isin)
        name = asset.name if asset else isin
        if isin == "TR_TRANSFER" or isin.startswith("TR_"):
            return None
        ticker = asset.ticker if asset else None
        pos_txs = [t for t in transactions if t["isin"] == isin]
        pos_broker = pos_txs[-1].get("broker", "myinvestor") if pos_txs else "myinvestor"

        price, price_date = await get_price_with_date(isin, ticker, force=refresh)

        effective_price = price if (price is not None and price >= 0) else pos["avg_cost"]
        current_value = pos["shares"] * effective_price
        pnl = current_value - pos["invested_amount"]
        pnl_pct = (pnl / pos["invested_amount"] * 100) if pos["invested_amount"] > 0 else 0.0

        daily_change = None
        daily_change_pct = None
        p_prev = None
        p_prev_date = None

        isin_cps = cached_by_isin.get(isin, [])
        if price_date:
            for cp in isin_cps:
                if cp.date < price_date:
                    p_prev = cp.price
                    p_prev_date = cp.date
                    break
        if p_prev is None and len(isin_cps) >= 2:
            p_prev = isin_cps[1].price
            p_prev_date = isin_cps[1].date

        # Detectar si hay un hueco temporal con respecto a la sesión anterior
        expected_prev_date = None
        if price_date:
            try:
                dt_curr = datetime.strptime(price_date, "%Y-%m-%d").date()
                if dt_curr.weekday() == 0:  # Lunes -> Viernes anterior (-3 días)
                    expected_prev_date = (dt_curr - timedelta(days=3)).strftime("%Y-%m-%d")
                elif dt_curr.weekday() == 6:  # Domingo -> Viernes anterior (-2 días)
                    expected_prev_date = (dt_curr - timedelta(days=2)).strftime("%Y-%m-%d")
                elif dt_curr.weekday() == 5:  # Sábado -> Viernes anterior (-1 día)
                    expected_prev_date = (dt_curr - timedelta(days=1)).strftime("%Y-%m-%d")
                else:
                    expected_prev_date = (dt_curr - timedelta(days=1)).strftime("%Y-%m-%d")
            except Exception:
                pass

        has_gap = (p_prev is None or p_prev <= 0) or (p_prev_date and expected_prev_date and p_prev_date < expected_prev_date)
        eff_ticker = ticker or KNOWN_TICKERS.get(isin)

        if has_gap and isin not in _gap_checked_isins:
            _gap_checked_isins.add(isin)
            try:
                h = []
                if isin == "ES0112611001" or isin.startswith("ES011261"):
                    from app.services.price_service import _fetch_azvalor_history
                    h = await _fetch_azvalor_history(isin, "1m")
                elif eff_ticker:
                    h = await get_price_history(isin, eff_ticker, "5d")

                if h:
                    prev_points = [
                        pt for pt in h
                        if pt.get("date") and (not price_date or pt["date"] < price_date) and pt.get("price", 0) > 0
                    ]
                    if prev_points:
                        latest_h = prev_points[-1]
                        if not p_prev_date or latest_h["date"] > p_prev_date:
                            p_prev = latest_h["price"]
                            p_prev_date = latest_h["date"]
                            sync_db = SessionLocal()
                            try:
                                sync_db.add(PriceCache(
                                    isin=isin,
                                    date=p_prev_date,
                                    price=p_prev,
                                    currency="EUR",
                                    source="history_sync"
                                ))
                                sync_db.commit()
                            except Exception:
                                sync_db.rollback()
                            finally:
                                sync_db.close()
                    elif (p_prev is None or p_prev <= 0) and len(h) >= 2 and h[-2].get("price", 0) > 0:
                        p_prev = h[-2]["price"]
            except Exception:
                pass

        from app.services.price_service import _price_cache as _svc_pc
        live_info = _price_cache.get(isin, {}) or _svc_pc.get(isin, {})
        live_chg_pct = live_info.get("daily_change_pct")
        live_prev = live_info.get("prev_close")

        if live_prev and live_prev > 0 and (p_prev is None or isin == "US67066G1040"):
            p_prev = live_prev

        if p_prev and p_prev > 0 and effective_price and effective_price > 0:
            daily_change = round(effective_price - p_prev, 4)
            daily_change_pct = round((effective_price - p_prev) / p_prev * 100, 2)

        if live_chg_pct is not None and (daily_change_pct is None or isin == "US67066G1040"):
            daily_change_pct = round(float(live_chg_pct), 2)
            if live_info.get("daily_change") is not None:
                daily_change = round(float(live_info["daily_change"]), 4)

        weekly_change = None
        weekly_change_pct = None
        p_week = None
        if price_date:
            try:
                dt_curr = datetime.strptime(price_date, "%Y-%m-%d").date()
                target_week_date = (dt_curr - timedelta(days=7)).strftime("%Y-%m-%d")
                candidates = [cp for cp in isin_cps if cp.date <= target_week_date and cp.price > 0]
                if candidates:
                    p_week = candidates[0].price
                elif len(isin_cps) >= 2:
                    p_week = isin_cps[-1].price
            except Exception:
                pass
        if p_week is None and len(isin_cps) >= 2:
            p_week = isin_cps[-1].price

        if p_week and p_week > 0 and effective_price and effective_price > 0:
            weekly_change = round(effective_price - p_week, 4)
            weekly_change_pct = round((effective_price - p_week) / p_week * 100, 2)

        from app.services.market_calendar import get_expected_nav_date
        fallback_date = p_prev_date or get_expected_nav_date()
        pos_irr = calculate_position_xirr(pos.get("transactions", []), current_value, as_of_date=price_date or fallback_date)

        from app.services.price_service import _price_cache as _svc_pc, is_live_traded_asset
        quote_time = _price_cache.get(isin, {}).get("quote_time") or _svc_pc.get(isin, {}).get("quote_time")
        if not quote_time and is_live_traded_asset(isin, eff_ticker):
            quote_time = datetime.now().strftime("%H:%M")

        return {
            "isin": isin,
            "name": name,
            "ticker": ticker,
            "domain": getattr(asset, "domain", None) if asset else None,
            "asset_type": asset.asset_type if asset else "fund",
            "currency": asset.currency if asset else "EUR",
            "shares": round(pos["shares"], 6),
            "avg_cost": round(pos["avg_cost"], 4),
            "current_price": round(effective_price, 4),
            "current_value": round(current_value, 2),
            "invested_amount": round(pos["invested_amount"], 2),
            "unrealized_pnl": round(pnl, 2),
            "unrealized_pnl_pct": round(pnl_pct, 2),
            "daily_change": daily_change,
            "daily_change_pct": daily_change_pct,
            "weekly_change": weekly_change,
            "weekly_change_pct": weekly_change_pct,
            "broker": pos_broker,
            "ter": getattr(asset, "ter", None) if asset else None,
            "last_updated": price_date or fallback_date,
            "price_date": price_date or fallback_date,
            "quote_time": quote_time,
            "irr": pos_irr,
        }


    tasks = [_fetch_position_bundle(isin, pos) for isin, pos in active_positions.items()]
    fetched = await asyncio.gather(*tasks, return_exceptions=True)

    position_data = []
    for item in fetched:
        if isinstance(item, dict):
            total_value += item["current_value"]
            position_data.append(item)


    # Account for cash in transit and deferred fiscal cost basis during internal fund transfers (traspasos)
    all_user_tx = transactions if not broker or broker.lower() in ["all", "todos"] else _get_all_transactions(db, user_id, broker=None)
    global_tb = calculate_traspaso_balances(all_user_tx)
    if broker and broker.lower() not in ["all", "todos"]:
        b_clean = broker.lower().replace("_", "").replace("-", "")
        traspaso_balances = {k: v for k, v in global_tb.items() if k.lower().replace("_", "").replace("-", "") == b_clean}
    else:
        traspaso_balances = global_tb
    for b, b_data in sorted(traspaso_balances.items()):
        b_market = b_data["market_value"]
        b_cost = b_data["cost_basis"]
        if b_market > 0.01:
            today_str = datetime.now().strftime("%Y-%m-%d")
            b_pnl = b_market - b_cost
            b_pnl_pct = (b_pnl / b_cost * 100) if b_cost > 0 else 0.0
            item = {
                "isin": "CASH_TRASPASO",
                "name": f"Liquidez en Traspaso ({b.upper()} - En tránsito)",
                "ticker": "CASH",
                "domain": f"{b}.es" if b in ("bbva", "myinvestor", "indexa") else None,
                "asset_type": "fund",
                "currency": "EUR",
                "shares": round(b_market, 2),
                "avg_cost": round(b_cost / b_market, 4) if b_market > 0 else 1.0,
                "current_price": 1.0,
                "current_value": round(b_market, 2),
                "invested_amount": round(b_cost, 2),
                "unrealized_pnl": round(b_pnl, 2),
                "unrealized_pnl_pct": round(b_pnl_pct, 2),
                "daily_change": 0.0,
                "daily_change_pct": 0.0,
                "broker": b,
                "ter": 0.0,
                "last_updated": today_str,
                "price_date": today_str,
                "irr": None,
            }
            total_value += item["current_value"]
            position_data.append(item)

    # Add weight
    for p in position_data:
        if total_value > 0:
            p["weight"] = round(p["current_value"] / total_value * 100, 2)
        else:
            p["weight"] = 0.0
        result.append(PositionOut(**p))

    sorted_out = sorted(result, key=lambda x: x.current_value or 0, reverse=True)
    _positions_cache[cache_key] = (datetime.now(), sorted_out)
    return sorted_out


_latest_nav_alert: dict | None = None


async def check_portfolio_navs(user_id: str = "asier", db: Session = None) -> dict:
    global _latest_nav_alert
    transactions = _get_all_transactions(db, user_id)
    positions = calculate_positions(transactions)
    active = {isin: pos for isin, pos in positions.items() if pos["shares"] > 0.0001 and not isin.startswith("TR_")}

    # Read previous price cache before scraping to detect exact changes
    prev_prices = {}
    for isin in active.keys():
        c_list = db.query(PriceCache).filter(PriceCache.isin == isin).order_by(PriceCache.date.desc()).limit(2).all()
        if c_list:
            prev_prices[isin] = {
                "price": c_list[0].price,
                "date": c_list[0].date,
                "older_price": c_list[1].price if len(c_list) > 1 else None,
                "older_date": c_list[1].date if len(c_list) > 1 else None,
            }

    sem = asyncio.Semaphore(6)

    async def _fetch_one(isin, pos):
        from app.database import SessionLocal
        task_db = SessionLocal()
        try:
            asset = _get_asset(task_db, isin)
            ticker = asset.ticker if asset else None
            async with sem:
                p, p_date = await get_price_with_date(isin, ticker, db=task_db, force=True)
        finally:
            task_db.close()
        prev = prev_prices.get(isin, {})
        prev_p = prev.get("price")
        prev_d = prev.get("date")

        from app.services.price_service import is_live_traded_asset
        eff_ticker = KNOWN_TICKERS.get(isin) or ticker
        is_live_asset = is_live_traded_asset(isin, eff_ticker)

        if not is_live_asset and p and p_date and prev_d and p_date < prev_d:
            # Mutual funds: scraped date is strictly older than what we already have in our confirmed price history
            p = prev_p
            p_date = prev_d
            is_updated = False
            ref_p = prev.get("older_price") or prev_p
            ref_d = prev.get("older_date") or prev_d
            diff = 0.0
            diff_pct = 0.0
        else:
            is_updated = False
            if p and p > 0:
                if not prev_d:
                    is_updated = True
                elif is_live_asset:
                    if prev_p and abs(p - prev_p) > 0.0001:
                        is_updated = True
                    elif p_date and prev_d and p_date > prev_d:
                        is_updated = True
                elif p_date and prev_d and p_date > prev_d:
                    is_updated = True
                elif p_date and prev_d and p_date == prev_d and prev_p and abs(p - prev_p) > 0.0001:
                    is_updated = True

            if isin in ("ES0000012411", "TR_TRANSFER") or isin.startswith(("TR_", "CASH_")):
                is_updated = False

            # Base reference for diff
            if is_updated:
                if p_date and prev_d and p_date > prev_d:
                    ref_p = prev_p
                    ref_d = prev_d
                else:
                    ref_p = prev.get("older_price") or prev_p
                    ref_d = prev.get("older_date") or prev_d
            else:
                ref_p = prev.get("older_price") or prev_p
                ref_d = prev.get("older_date") or prev_d

            diff = round(p - ref_p, 4) if (p and ref_p and ref_p > 0) else 0.0
            diff_pct = round((p - ref_p) / ref_p * 100, 2) if (p and ref_p and ref_p > 0) else 0.0

        pos_txs = [t for t in transactions if t["isin"] == isin]
        broker = pos_txs[-1].get("broker", "myinvestor") if pos_txs else "myinvestor"

        return isin, {
            "isin": isin,
            "name": asset.name if asset else isin,
            "broker": broker,
            "price": p,
            "price_date": p_date,
            "previous_price": ref_p,
            "previous_date": ref_d,
            "is_updated": is_updated,
            "is_live": is_live_asset,
            "diff": diff,
            "diff_pct": diff_pct,
        }

    tasks = [_fetch_one(isin, pos) for isin, pos in active.items()]
    items = await asyncio.gather(*tasks, return_exceptions=True)
    results = {}
    updated_items = []
    all_items = []
    for res in items:
        if isinstance(res, tuple):
            isin_key, data = res
            results[isin_key] = data
            all_items.append(data)
            # Live-traded assets (ETC/ETF) tick continuously: they are refreshed via polling,
            # not announced as "new NAV published" notifications.
            if data.get("is_updated") and not data.get("is_live"):
                updated_items.append(data)

    logger.info(f"Refreshed prices for {len(results)} assets: {len(updated_items)} new NAVs")
    invalidate_computed_portfolio_caches()
    res_payload = {
        "status": "ok",
        "updated_at": datetime.now().isoformat(),
        "count": len(results),
        "results": results,
        "updated_count": len(updated_items),
        "updated_items": updated_items,
        "all_items": all_items,
    }

    new_alert = None
    if len(updated_items) > 0:
        import time
        now_ts = time.time()
        new_alert = {
            "id": f"nav_{int(now_ts*1000)}",
            "created_at_ts": now_ts,
            "timestamp": datetime.now().strftime("%H:%M"),
            "updatedCount": len(updated_items),
            "totalCount": len(all_items),
            "items": updated_items,
            "allCheckedItems": all_items,
        }
        _latest_nav_alert = new_alert
    elif not _latest_nav_alert and len(all_items) > 0:
        import time
        now_ts = time.time()
        new_alert = {
            "id": f"nav_{int(now_ts*1000)}",
            "created_at_ts": now_ts,
            "timestamp": datetime.now().strftime("%H:%M"),
            "updatedCount": 0,
            "totalCount": len(all_items),
            "items": all_items,
            "allCheckedItems": all_items,
        }
        _latest_nav_alert = new_alert
    elif _latest_nav_alert and len(all_items) > 0:
        _latest_nav_alert["allCheckedItems"] = all_items
        _latest_nav_alert["totalCount"] = len(all_items)

    res_payload["alert"] = new_alert
    res_payload["alert_id"] = new_alert.get("id") if new_alert else None
    return res_payload


@router.post("/refresh-prices")
async def refresh_portfolio_prices(user_id: str = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """
    Force re-scraping of all active positions from official gestora websites,
    Financial Times tearsheets, and Quefondos. Clears in-memory price cache.
    """
    from app.services.price_service import _price_cache, _last_scrape
    _price_cache.clear()
    _last_scrape.clear()
    invalidate_computed_portfolio_caches()
    return await check_portfolio_navs(user_id=user_id, db=db)


@router.get("/nav-sources")
async def get_nav_sources(isin: str, user_id: str = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """Diagnostics: NAV/date reported by every source for an ISIN and which one the pipeline selects."""
    from app.services.price_service import get_nav_source_report
    asset = db.query(Asset).filter(Asset.isin == isin).first()
    return await get_nav_source_report(isin, asset.ticker if asset else None)


@router.get("/latest-nav-alert")
def get_latest_nav_alert(since: str | None = None, db: Session = Depends(get_db)):
    """
    Return latest detected NAV update notification if newer than 'since' and fresh.
    Prevents popping up stale alerts when opening the app hours after a background scan.
    """
    global _latest_nav_alert
    if not _latest_nav_alert:
        try:
            transactions = _get_all_transactions(db, "asier")
            positions = calculate_positions(transactions)
            active = {isin: pos for isin, pos in positions.items() if pos["shares"] > 0.0001 and not isin.startswith("TR_")}
            all_assets = {a.isin: a for a in db.query(Asset).all()}
            items = []
            for isin, pos in active.items():
                c_list = db.query(PriceCache).filter(PriceCache.isin == isin).order_by(PriceCache.date.desc()).limit(2).all()
                if c_list:
                    p = c_list[0].price
                    p_date = c_list[0].date
                    prev_p = c_list[1].price if len(c_list) > 1 else None
                    prev_d = c_list[1].date if len(c_list) > 1 else None
                    diff = round(p - prev_p, 4) if prev_p else 0.0
                    diff_pct = round((p - prev_p) / prev_p * 100, 2) if (prev_p and prev_p > 0) else 0.0
                    pos_txs = [t for t in transactions if t["isin"] == isin]
                    broker = pos_txs[-1].get("broker", "myinvestor") if pos_txs else "myinvestor"
                    asset = all_assets.get(isin)
                    items.append({
                        "isin": isin,
                        "name": asset.name if asset else isin,
                        "broker": broker,
                        "price": p,
                        "price_date": p_date,
                        "previous_price": prev_p,
                        "previous_date": prev_d,
                        "is_updated": False,
                        "is_live": False,
                        "diff": diff,
                        "diff_pct": diff_pct,
                    })
            if items:
                items.sort(key=lambda x: (x.get("price_date") or "", abs(x.get("diff_pct") or 0)), reverse=True)
                import time
                now_ts = time.time()
                _latest_nav_alert = {
                    "id": f"nav_{int(now_ts*1000)}",
                    "created_at_ts": now_ts,
                    "timestamp": datetime.now().strftime("%H:%M"),
                    "updatedCount": len(items),
                    "totalCount": len(items),
                    "items": items,
                    "allCheckedItems": items,
                }
        except Exception as e:
            logger.warning(f"Could not build fallback NAV alert: {e}")

    if not _latest_nav_alert:
        return {"has_update": False, "alert": None}

    # Already seen by this client (exact ID match or client timestamp is newer)
    if since:
        if _latest_nav_alert.get("id") == since:
            return {"has_update": False, "alert": None}
        created_at = _latest_nav_alert.get("created_at_ts")
        if created_at:
            try:
                clean_since = since.replace("nav_", "").replace("ts_", "")
                since_ts = float(clean_since) / 1000.0 if len(clean_since) >= 13 else float(clean_since)
                if created_at <= since_ts:
                    return {"has_update": False, "alert": None}
            except Exception:
                pass

    # Freshness check: alerts older than 30 minutes (1800s) are historical/stale
    # and must NOT trigger automatic invasive popups upon opening the app.
    import time
    created_at = _latest_nav_alert.get("created_at_ts")
    is_stale = False
    if created_at:
        age_seconds = time.time() - created_at
        if age_seconds > 1800:
            is_stale = True

    return {"has_update": True, "alert": _latest_nav_alert, "is_stale": is_stale}


@router.post("/update-price")
async def update_price(req: UpdatePriceRequest, user_id: str = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """Update or override a fund NAV manually with an exact date."""
    target_date = req.date or datetime.now().strftime("%Y-%m-%d")
    existing = db.query(PriceCache).filter(PriceCache.isin == req.isin, PriceCache.date == target_date).first()
    if existing:
        existing.price = req.price
    else:
        db.add(PriceCache(isin=req.isin, date=target_date, price=req.price, currency="EUR"))
    db.commit()

    _price_cache[req.isin] = {"price": req.price, "date": target_date, "ts": datetime.now()}
    from app.services.price_service import _sync_latest_price_into_history_cache
    _sync_latest_price_into_history_cache(req.isin, req.price, target_date)
    invalidate_computed_portfolio_caches()

    global _latest_nav_alert
    asset = _get_asset(db, req.isin)
    import time
    now_ts = time.time()
    _latest_nav_alert = {
        "id": f"nav_{int(now_ts*1000)}",
        "created_at_ts": now_ts,
        "timestamp": datetime.now().strftime("%H:%M"),
        "updatedCount": 1,
        "totalCount": 1,
        "items": [{
            "isin": req.isin,
            "name": asset.name if asset else req.isin,
            "price": req.price,
            "price_date": target_date,
            "is_updated": True,
        }],
        "allCheckedItems": [],
    }

    return {"ok": True, "isin": req.isin, "price": req.price, "date": target_date}


_perf_cache: dict[str, tuple[datetime, list[dict]]] = {}
_bench_cache: dict[str, tuple[datetime, dict]] = {}
_analytics_cache: dict[str, tuple[datetime, dict]] = {}


def invalidate_computed_portfolio_caches():
    """Clear derived portfolio response caches while keeping freshly scraped asset prices warm in memory."""
    _summary_cache.clear()
    _positions_cache.clear()
    _perf_cache.clear()
    _bench_cache.clear()
    _analytics_cache.clear()
    try:
        from app.routers.market import _sim_portfolio_cache, _etf_intraday_cache
        _sim_portfolio_cache.clear()
        _etf_intraday_cache.clear()
    except Exception:
        pass


def clear_portfolio_caches():
    """Clear all portfolio caches (e.g., on transaction mutation) and reload known prices from SQLite."""
    invalidate_computed_portfolio_caches()
    _gap_checked_isins.clear()
    try:
        from app.services.price_service import preload_price_cache_from_db
        preload_price_cache_from_db()
    except Exception:
        pass


@router.get("/performance", response_model=list[PerformancePoint])
async def get_performance(
    period: str = "1y",
    user_id: str = Depends(get_current_user_id),
    broker: str | None = None,
    start_date: str | None = None,
    db: Session = Depends(get_db),
):
    effective_start = start_date
    if not effective_start and period not in ("all", "max"):
        now = datetime.now()
        if period in ("1m", "1mo"):
            effective_start = (now - timedelta(days=30)).strftime("%Y-%m-%d")
        elif period in ("3m", "3mo"):
            effective_start = (now - timedelta(days=90)).strftime("%Y-%m-%d")
        elif period in ("6m", "6mo"):
            effective_start = (now - timedelta(days=180)).strftime("%Y-%m-%d")
        elif period == "ytd":
            effective_start = f"{now.year}-01-01"
        elif period in ("1y", "12mo"):
            effective_start = (now - timedelta(days=365)).strftime("%Y-%m-%d")
        elif period == "2y":
            effective_start = (now - timedelta(days=730)).strftime("%Y-%m-%d")
        elif period == "3y":
            effective_start = (now - timedelta(days=1095)).strftime("%Y-%m-%d")
        elif period == "5y":
            effective_start = (now - timedelta(days=1825)).strftime("%Y-%m-%d")

    cache_key = f"{user_id}:{broker}:{period}:{effective_start}"
    if cache_key in _perf_cache:
        ts, cached = _perf_cache[cache_key]
        if (datetime.now() - ts).total_seconds() < 600:
            return [PerformancePoint(**v) for v in cached]

    raw_transactions = _get_all_transactions(db, user_id, broker=broker)
    if not raw_transactions:
        return []

    # Filter out external non-portfolio cash transfer records (e.g. TR_TRANSFER)
    transactions = [
        t for t in raw_transactions
        if not (t.get("isin") or "").startswith("TR_")
    ]
    if not transactions:
        transactions = raw_transactions

    positions = calculate_positions(transactions)

    all_assets = {a.isin: a for a in db.query(Asset).all()}

    # Fetch price history for all assets concurrently, ensuring latest date uses current price
    async def _fetch_perf_bundle(isin):
        asset = all_assets.get(isin)
        ticker = asset.ticker if asset else None
        (history_res, price_res) = await asyncio.gather(
            get_price_history(isin, ticker, period),
            get_price_with_date(isin, ticker),
            return_exceptions=True
        )
        history = [dict(h) for h in history_res] if isinstance(history_res, list) else []
        curr_p, curr_p_date = price_res if isinstance(price_res, tuple) else (None, None)
        return isin, history, curr_p, curr_p_date

    all_isins = set(t["isin"] for t in transactions if not (t.get("isin") or "").startswith("TR_"))
    bundles = await asyncio.gather(*[_fetch_perf_bundle(isin) for isin in all_isins], return_exceptions=True)

    price_history = {}
    for item in bundles:
        if not isinstance(item, tuple):
            continue
        isin, history, curr_p, curr_p_date = item
        if history:
            latest_date = curr_p_date or datetime.now().strftime("%Y-%m-%d")
            if curr_p is not None and curr_p >= 0:
                if history[-1]["date"] == latest_date:
                    history[-1]["price"] = round(curr_p, 6)
                elif history[-1]["date"] < latest_date:
                    history.append({"date": latest_date, "price": round(curr_p, 6)})
            price_history[isin] = history
        elif curr_p is not None and curr_p >= 0:
            price_history[isin] = [{"date": curr_p_date or datetime.now().strftime("%Y-%m-%d"), "price": round(curr_p, 6)}]

    all_user_tx = _get_all_transactions(db, user_id, broker=None)
    asset_types = {isin: a.asset_type for isin, a in all_assets.items()}
    value_series = calculate_portfolio_value_series(
        transactions,
        price_history,
        start_date=effective_start,
        all_transactions=all_user_tx,
        broker=broker,
        asset_types=asset_types,
    )

    # Sync latest point exactly with current portfolio summary to prevent UI discrepancies
    try:
        summary = await get_portfolio_summary(user_id=user_id, broker=broker, db=db)
        if value_series and summary:
            value_series[-1]["value"] = summary.total_value
            value_series[-1]["invested"] = summary.total_invested
    except Exception as e:
        logger.warning(f"Error syncing latest performance point with summary: {e}")

    # Ensure value_series has at least 2 points for smooth time-series rendering in charting engines
    if len(value_series) == 1:
        first_pt = value_series[0]
        try:
            pt_date = datetime.strptime(first_pt["date"], "%Y-%m-%d")
            prev_date = (pt_date - timedelta(days=1)).strftime("%Y-%m-%d")
        except Exception:
            prev_date = "2026-10-25"
        base_pt = {
            "date": prev_date,
            "value": 0.0,
            "invested": 0.0,
            "daily_return": 0.0,
            "net_inflow": 0.0,
            "brokers": {b: {"value": 0.0, "invested": 0.0} for b in first_pt.get("brokers", {}).keys()},
            "asset_classes": {ac: {"value": 0.0, "invested": 0.0} for ac in first_pt.get("asset_classes", {}).keys()},
        }
        value_series.insert(0, base_pt)

    _perf_cache[cache_key] = (datetime.now(), value_series)
    return [PerformancePoint(**v) for v in value_series]


def _get_ecb_deposit_rate(date_str: str) -> float:
    """Returns official annualized ECB deposit facility rate (%) for a given YYYY-MM-DD date."""
    if date_str < "2022-07-27":
        return 0.00  # Floored at 0.0%
    elif date_str < "2022-09-14":
        return 0.00
    elif date_str < "2022-11-02":
        return 0.75
    elif date_str < "2022-12-21":
        return 1.50
    elif date_str < "2023-02-08":
        return 2.00
    elif date_str < "2023-03-22":
        return 2.50
    elif date_str < "2023-05-10":
        return 3.00
    elif date_str < "2023-06-21":
        return 3.25
    elif date_str < "2023-08-02":
        return 3.50
    elif date_str < "2023-09-20":
        return 3.75
    elif date_str < "2024-06-12":
        return 4.00
    elif date_str < "2024-09-18":
        return 3.75
    elif date_str < "2024-10-23":
        return 3.50
    elif date_str < "2024-12-18":
        return 3.25
    else:
        return 3.00


@router.get("/benchmark-comparison")
async def get_benchmark_comparison(
    period: str = "1y",
    user_id: str = Depends(get_current_user_id),
    broker: str | None = None,
    db: Session = Depends(get_db),
):
    """
    Returns time-weighted portfolio returns alongside S&P 500 and MSCI World,
    neutralizing the impact of cash inflows and outflows.
    """
    cache_key = f"{user_id}:{broker}:{period}"
    if cache_key in _bench_cache:
        ts, cached = _bench_cache[cache_key]
        if (datetime.now() - ts).total_seconds() < 600:
            return cached

    raw_transactions = _get_all_transactions(db, user_id, broker=broker)
    if not raw_transactions:
        return {"period": period, "points": [], "summary": None}

    transactions = [
        t for t in raw_transactions
        if not (t.get("isin") or "").startswith("TR_")
    ]
    if not transactions:
        transactions = raw_transactions

    now = datetime.now()
    effective_start = None
    if period in ("1m", "1mo"):
        effective_start = (now - timedelta(days=30)).strftime("%Y-%m-%d")
    elif period in ("3m", "3mo"):
        effective_start = (now - timedelta(days=90)).strftime("%Y-%m-%d")
    elif period in ("6m", "6mo"):
        effective_start = (now - timedelta(days=180)).strftime("%Y-%m-%d")
    elif period == "ytd":
        effective_start = f"{now.year}-01-01"
    elif period == "1y":
        effective_start = (now - timedelta(days=365)).strftime("%Y-%m-%d")
    elif period == "2y":
        effective_start = (now - timedelta(days=730)).strftime("%Y-%m-%d")
    elif period == "5y":
        effective_start = (now - timedelta(days=1825)).strftime("%Y-%m-%d")

    price_history = {}
    all_isins = set(t["isin"] for t in transactions)
    all_assets = {a.isin: a for a in db.query(Asset).all()}

    async def _fetch_bench_asset(isin):
        asset = all_assets.get(isin)
        ticker = asset.ticker if asset else None
        (history_res, price_res) = await asyncio.gather(
            get_price_history(isin, ticker, period),
            get_current_price(isin, ticker),
            return_exceptions=True
        )
        history = [dict(h) for h in history_res] if isinstance(history_res, list) else []
        curr_p = price_res if isinstance(price_res, (int, float)) else None
        return isin, history, curr_p

    bench_bundles = await asyncio.gather(*[_fetch_bench_asset(isin) for isin in all_isins], return_exceptions=True)
    for res in bench_bundles:
        if not isinstance(res, tuple):
            continue
        isin, history, curr_p = res
        if history:
            if curr_p and curr_p > 0:
                history[-1]["price"] = round(curr_p, 4)
            price_history[isin] = history
        elif curr_p and curr_p > 0:
            price_history[isin] = [{"date": datetime.now().strftime("%Y-%m-%d"), "price": round(curr_p, 4)}]

    # 1. Compute true unitized Time-Weighted Return (TWR) using True NAV Engine
    all_user_tx = _get_all_transactions(db, user_id, broker=None)
    val_series = calculate_portfolio_value_series(
        transactions,
        price_history,
        start_date=effective_start,
        all_transactions=all_user_tx,
        broker=broker,
    )
    val_map = {p["date"]: p for p in val_series}

    nav_series = calculate_portfolio_nav_series(
        transactions,
        price_history,
        all_transactions=all_user_tx,
        broker=broker,
    )
    if effective_start:
        nav_points = [p for p in nav_series if p["date"] >= effective_start and p["date"] in val_map]
    else:
        nav_points = [p for p in nav_series if p["date"] in val_map]

    if not nav_points:
        return {"period": period, "points": [], "summary": None}

    base_nav = nav_points[0]["nav"]
    twr_points = []
    for pt in nav_points:
        d = pt["date"]
        v_info = val_map.get(d, {"value": 0.0, "invested": 0.0})
        twr_val = round((pt["nav"] / base_nav - 1.0) * 100.0, 2)
        twr_points.append({
            "date": d,
            "value": v_info["value"],
            "invested": v_info["invested"],
            "twr": twr_val,
        })

    # 2. Fetch S&P 500, MSCI World, NASDAQ 100, Euro Stoxx 50 and Nikkei 225 concurrently
    bench_results = await asyncio.gather(
        get_price_history("^GSPC", "^GSPC", period),
        get_price_history("URTH", "URTH", period),
        get_price_history("QQQ", "QQQ", period),
        get_price_history("^STOXX50E", "^STOXX50E", period),
        get_price_history("^N225", "^N225", period),
        return_exceptions=True
    )
    sp_hist = bench_results[0] if isinstance(bench_results[0], list) else []
    msci_hist = bench_results[1] if isinstance(bench_results[1], list) else []
    nasdaq_hist = bench_results[2] if isinstance(bench_results[2], list) else []
    stoxx_hist = bench_results[3] if isinstance(bench_results[3], list) else []
    nikkei_hist = bench_results[4] if isinstance(bench_results[4], list) else []

    sp_dict = {p["date"]: p["price"] for p in sp_hist if p.get("price")}
    msci_dict = {p["date"]: p["price"] for p in msci_hist if p.get("price")}
    nasdaq_dict = {p["date"]: p["price"] for p in nasdaq_hist if p.get("price")}
    stoxx_dict = {p["date"]: p["price"] for p in stoxx_hist if p.get("price")}
    nikkei_dict = {p["date"]: p["price"] for p in nikkei_hist if p.get("price")}

    sp_dates = sorted(sp_dict.keys())
    msci_dates = sorted(msci_dict.keys())
    nasdaq_dates = sorted(nasdaq_dict.keys())
    stoxx_dates = sorted(stoxx_dict.keys())
    nikkei_dates = sorted(nikkei_dict.keys())

    def _find_price(target_date: str, price_map: dict[str, float], all_dates: list[str]) -> float | None:
        if target_date in price_map:
            return price_map[target_date]
        prev_dates = [d for d in all_dates if d <= target_date]
        if prev_dates:
            return price_map[prev_dates[-1]]
        return None

    start_date = twr_points[0]["date"]
    sp_base = _find_price(start_date, sp_dict, sp_dates) or (sp_dict[sp_dates[0]] if sp_dates else None)
    msci_base = _find_price(start_date, msci_dict, msci_dates) or (msci_dict[msci_dates[0]] if msci_dates else None)
    nasdaq_base = _find_price(start_date, nasdaq_dict, nasdaq_dates) or (nasdaq_dict[nasdaq_dates[0]] if nasdaq_dates else None)
    stoxx_base = _find_price(start_date, stoxx_dict, stoxx_dates) or (stoxx_dict[stoxx_dates[0]] if stoxx_dates else None)
    nikkei_base = _find_price(start_date, nikkei_dict, nikkei_dates) or (nikkei_dict[nikkei_dates[0]] if nikkei_dates else None)

    aligned_points = []
    last_sp_ret = 0.0
    last_msci_ret = 0.0
    last_nasdaq_ret = 0.0
    last_stoxx_ret = 0.0
    last_nikkei_ret = 0.0
    bce_cum_factor = 1.0
    prev_d = None

    for pt in twr_points:
        d = pt["date"]

        # 1. ECB risk-free rate compounding
        if prev_d is not None:
            try:
                days_delta = (datetime.strptime(d, "%Y-%m-%d") - datetime.strptime(prev_d, "%Y-%m-%d")).days
                if days_delta > 0:
                    annual_rate = _get_ecb_deposit_rate(d) / 100.0
                    bce_cum_factor *= ((1.0 + annual_rate) ** (days_delta / 365.25))
            except Exception:
                pass
        prev_d = d
        bce_ret = round((bce_cum_factor - 1.0) * 100.0, 2)

        # 2. S&P 500
        sp_p = _find_price(d, sp_dict, sp_dates)
        if sp_p and sp_base and sp_base > 0:
            sp_ret = round((sp_p / sp_base - 1.0) * 100.0, 2)
            last_sp_ret = sp_ret
        else:
            sp_ret = last_sp_ret

        # 3. MSCI World
        msci_p = _find_price(d, msci_dict, msci_dates)
        if msci_p and msci_base and msci_base > 0:
            msci_ret = round((msci_p / msci_base - 1.0) * 100.0, 2)
            last_msci_ret = msci_ret
        else:
            msci_ret = last_msci_ret

        # 4. NASDAQ 100
        nasdaq_p = _find_price(d, nasdaq_dict, nasdaq_dates)
        if nasdaq_p and nasdaq_base and nasdaq_base > 0:
            nasdaq_ret = round((nasdaq_p / nasdaq_base - 1.0) * 100.0, 2)
            last_nasdaq_ret = nasdaq_ret
        else:
            nasdaq_ret = last_nasdaq_ret

        # 5. Euro Stoxx 50
        stoxx_p = _find_price(d, stoxx_dict, stoxx_dates)
        if stoxx_p and stoxx_base and stoxx_base > 0:
            stoxx_ret = round((stoxx_p / stoxx_base - 1.0) * 100.0, 2)
            last_stoxx_ret = stoxx_ret
        else:
            stoxx_ret = last_stoxx_ret

        # 6. Nikkei 225
        nikkei_p = _find_price(d, nikkei_dict, nikkei_dates)
        if nikkei_p and nikkei_base and nikkei_base > 0:
            nikkei_ret = round((nikkei_p / nikkei_base - 1.0) * 100.0, 2)
            last_nikkei_ret = nikkei_ret
        else:
            nikkei_ret = last_nikkei_ret

        aligned_points.append({
            "date": d,
            "value": pt["value"],
            "invested": pt["invested"],
            "portfolio_twr": pt["twr"],
            "sp500": sp_ret,
            "msci_world": msci_ret,
            "bce_rate": bce_ret,
            "nasdaq100": nasdaq_ret,
            "eurostoxx50": stoxx_ret,
            "nikkei225": nikkei_ret,
        })

    if len(aligned_points) == 1:
        pt0 = aligned_points[0]
        try:
            pt_date = datetime.strptime(pt0["date"], "%Y-%m-%d")
            prev_date = (pt_date - timedelta(days=1)).strftime("%Y-%m-%d")
        except Exception:
            prev_date = "2026-10-25"
        aligned_points.insert(0, {
            "date": prev_date,
            "value": 0.0,
            "invested": 0.0,
            "portfolio_twr": 0.0,
            "sp500": 0.0,
            "msci_world": 0.0,
            "bce_rate": 0.0,
            "nasdaq100": 0.0,
            "eurostoxx50": 0.0,
            "nikkei225": 0.0,
        })

    final_twr = aligned_points[-1]["portfolio_twr"] if aligned_points else 0.0
    final_sp = aligned_points[-1]["sp500"] if aligned_points else 0.0
    final_msci = aligned_points[-1]["msci_world"] if aligned_points else 0.0
    final_bce = aligned_points[-1]["bce_rate"] if aligned_points else 0.0
    final_nasdaq = aligned_points[-1]["nasdaq100"] if aligned_points else 0.0
    final_stoxx = aligned_points[-1]["eurostoxx50"] if aligned_points else 0.0
    final_nikkei = aligned_points[-1]["nikkei225"] if aligned_points else 0.0

    result = {
        "period": period,
        "points": aligned_points,
        "summary": {
            "portfolio_twr": final_twr,
            "sp500": final_sp,
            "msci_world": final_msci,
            "bce_rate": final_bce,
            "nasdaq100": final_nasdaq,
            "eurostoxx50": final_stoxx,
            "nikkei225": final_nikkei,
            "alpha_sp500": round(final_twr - final_sp, 2),
            "alpha_msci": round(final_twr - final_msci, 2),
            "alpha_bce": round(final_twr - final_bce, 2),
        }
    }
    _bench_cache[cache_key] = (datetime.now(), result)
    return result



_backtest_cache: dict[str, tuple[datetime, dict]] = {}

@router.get("/backtest")
async def get_portfolio_backtest(
    timeframe: str = "10y",
    user_id: str = Depends(get_optional_user_id),
    broker: str | None = None,
    db: Session = Depends(get_db),
):
    """Historical portfolio backtest and stress-testing."""
    cache_key = f"{user_id}:{broker or 'all'}:{timeframe}"
    if cache_key in _backtest_cache:
        ts, cached = _backtest_cache[cache_key]
        if (datetime.now() - ts).total_seconds() < 1800 and not cached.get("error"):
            return cached

    pos_objs = await get_positions(user_id=user_id, broker=broker, db=db)
    if not pos_objs:
        pos_objs = await get_positions(user_id="asier", broker=None, db=db)

    pos_dicts = [p.model_dump() for p in pos_objs] if pos_objs else []
    df = await get_historical_market_monthly_df()
    res = calculate_portfolio_backtest(pos_dicts, df, timeframe=timeframe)
    if not res.get("error"):
        _backtest_cache[cache_key] = (datetime.now(), res)
    return res


@router.get("/analytics")
async def get_analytics(period: str = "1y", user_id: str = Depends(get_current_user_id), broker: str | None = None, db: Session = Depends(get_db)):
    """Return all computed risk/return metrics."""
    cache_key = f"{user_id}:{broker}:{period}"
    if cache_key in _analytics_cache:
        ts, cached = _analytics_cache[cache_key]
        if (datetime.now() - ts).total_seconds() < 600:
            return cached

    transactions = _get_all_transactions(db, user_id, broker=broker)
    if not transactions:
        return {}

    # Filter out external non-portfolio cash transfer records (e.g. TR_TRANSFER)
    transactions = [
        t for t in transactions
        if not (t.get("isin") or "").startswith("TR_")
    ]
    if not transactions:
        return {}

    positions = calculate_positions(transactions)
    price_history = {}
    all_isins = set(t["isin"] for t in transactions)
    all_assets = {a.isin: a for a in db.query(Asset).all()}
    # Analytics computes multi-horizon returns (1d, 1w, 1m, 3m, 6m, 1y, ytd).
    # Ensure at least 2y of price history so all horizons can be computed reliably.
    history_period = "max" if period == "max" else "2y"

    async def _fetch_analytics_bundle(isin):
        asset = all_assets.get(isin)
        ticker = asset.ticker if asset else None
        (history_res, price_res) = await asyncio.gather(
            get_price_history(isin, ticker, history_period),
            get_price_with_date(isin, ticker),
            return_exceptions=True
        )
        history = [dict(h) for h in history_res] if isinstance(history_res, list) else []
        curr_p, curr_date = price_res if isinstance(price_res, tuple) else (None, None)
        return isin, history, curr_p, curr_date

    analytics_bundles = await asyncio.gather(*[_fetch_analytics_bundle(isin) for isin in all_isins], return_exceptions=True)

    price_history = {}
    for item in analytics_bundles:
        if not isinstance(item, tuple):
            continue
        isin, history, curr_p, curr_date = item
        if history:
            if curr_p and curr_p > 0:
                last_dt = history[-1]["date"]
                target_dt = curr_date or datetime.now().strftime("%Y-%m-%d")
                if target_dt > last_dt:
                    history.append({"date": target_dt, "price": round(curr_p, 4)})
                else:
                    history[-1]["price"] = round(curr_p, 4)
            price_history[isin] = history
        elif curr_p and curr_p > 0:
            price_history[isin] = [{"date": curr_date or datetime.now().strftime("%Y-%m-%d"), "price": round(curr_p, 4)}]

    all_user_tx = _get_all_transactions(db, user_id, broker=None)
    value_series = calculate_portfolio_value_series(
        transactions,
        price_history,
        all_transactions=all_user_tx,
        broker=broker,
    )
    nav_series = calculate_portfolio_nav_series(
        transactions,
        price_history,
        all_transactions=all_user_tx,
        broker=broker,
    )

    current_val = value_series[-1]["value"] if value_series else 0.0
    current_invested = value_series[-1]["invested"] if value_series else 0.0
    net_profit = round(current_val - current_invested, 2)
    net_profit_pct = round((net_profit / current_invested * 100), 2) if current_invested > 0 else 0.0

    annualized_ret = calculate_xirr(transactions, current_val)
    vol = calculate_volatility(nav_series)
    max_dd = calculate_max_drawdown(nav_series)
    twr = calculate_twr(nav_series, transactions)

    # Realistic Sharpe ratio based on annualized return vs 2.5% risk free
    sharpe = None
    if annualized_ret is not None and vol and vol > 0:
        sharpe = round((annualized_ret - 2.5) / vol, 2)

    series_for_returns = nav_series if nav_series and len(nav_series) >= 2 else value_series
    days_ytd = max(1, (datetime.now() - datetime(datetime.now().year, 1, 1)).days)

    # Determine consensus reporting NAV date across active positions (majority or mode, excluding weekends)
    # Mutual funds report with a 1-day lag (T+1). An isolated asset with today's date or an intraday quote
    # must not prematurely advance the portfolio's NAV session to today before funds actually report.
    active_isins = [
        isin for isin, pos in positions.items()
        if not (isin == "TR_TRANSFER" or isin.startswith("TR_") or pos.get("shares", 0) <= 0.0001)
    ]
    fund_dates = []
    for isin in active_isins:
        if isin.startswith("CASH") or positions.get(isin, {}).get("asset_type") == "cash":
            continue
        p = price_history.get(isin, [])
        f_date = p[-1]["date"] if p and p[-1].get("date") else None
        if not f_date and db is not None:
            f_date = db.query(PriceCache.date).filter(
                PriceCache.isin == isin,
                PriceCache.price > 0,
                ~func.strftime("%w", PriceCache.date).in_(["0", "6"])
            ).order_by(PriceCache.date.desc()).scalar()
        if f_date:
            try:
                if datetime.strptime(f_date, "%Y-%m-%d").weekday() not in (5, 6):
                    fund_dates.append(f_date)
            except Exception:
                fund_dates.append(f_date)

    from app.services.market_calendar import get_effective_portfolio_nav_date
    latest_nav_date, _ = get_effective_portfolio_nav_date(
        fund_dates,
        total_active_positions=len(active_isins)
    )

    weighted_1d = 0.0
    active_val = 0.0
    updated_positions_count = 0
    total_positions_count = 0

    for isin, pos in positions.items():
        if isin == "TR_TRANSFER" or isin.startswith("TR_") or pos.get("shares", 0) <= 0.0001:
            continue
        total_positions_count += 1
        p = price_history.get(isin, [])
        eff_p = p[-1]["price"] if p and p[-1].get("price") is not None and p[-1]["price"] >= 0 else pos.get("avg_cost", 0)
        pos_val = pos["shares"] * eff_p
        active_val += pos_val

        # Find previous trading session price from price_history
        p_prev = None
        fund_latest_date = p[-1]["date"] if p else None
        if p:
            prev_points = [
                pt for pt in p
                if pt.get("date") and (not fund_latest_date or pt["date"] < fund_latest_date) and pt.get("price", 0) > 0
            ]
            if prev_points:
                p_prev = prev_points[-1]["price"]
            elif len(p) >= 2 and p[-2].get("price", 0) > 0:
                p_prev = p[-2]["price"]

        if (p_prev is None or p_prev <= 0) and db is not None:
            query = db.query(PriceCache).filter(
                PriceCache.isin == isin,
                PriceCache.price > 0,
            )
            if fund_latest_date:
                query = query.filter(PriceCache.date < fund_latest_date)
            prev_cp = query.order_by(PriceCache.date.desc()).first()
            if prev_cp:
                p_prev = prev_cp.price
            else:
                all_cps = db.query(PriceCache).filter(
                    PriceCache.isin == isin,
                    PriceCache.price > 0
                ).order_by(PriceCache.date.desc()).limit(2).all()
                if len(all_cps) >= 2:
                    p_prev = all_cps[1].price

        # Count position as updated if it is cash (always 1.00 EUR) or its latest NAV date >= consensus NAV date
        asset_daily_pct = 0.0
        fund_latest_date = p[-1]["date"] if p else None
        is_cash_pos = isin.startswith("CASH") or pos.get("asset_type") == "cash"
        if is_cash_pos:
            updated_positions_count += 1
        elif fund_latest_date and fund_latest_date >= latest_nav_date:
            updated_positions_count += 1
            if p_prev and p_prev > 0 and eff_p > 0:
                asset_daily_pct = (eff_p - p_prev) / p_prev * 100

        weighted_1d += pos_val * asset_daily_pct

    portfolio_daily_ret = round(weighted_1d / active_val, 2) if active_val > 0 else None
    ret_1d = portfolio_daily_ret if portfolio_daily_ret is not None else calculate_period_return(series_for_returns, 1)

    enhanced = calculate_enhanced_kpis(transactions, current_val)

    res = {
        "annualized_return": annualized_ret,
        "irr": annualized_ret,
        "realized_pnl": enhanced.get("realized_pnl"),
        "monthly_pace": enhanced.get("monthly_pace"),
        "contribution_streak_months": enhanced.get("contribution_streak_months"),
        "total_contributions_count": enhanced.get("total_contributions_count"),
        "net_profit": net_profit,
        "net_profit_pct": net_profit_pct,
        "total_value": round(current_val, 2),
        "total_invested": round(current_invested, 2),
        "twr": twr,
        "cagr": annualized_ret or calculate_cagr(nav_series),
        "volatility": vol,
        "max_drawdown": max_dd,
        "sharpe_ratio": sharpe,
        "return_1d": ret_1d,
        "updated_positions_count": updated_positions_count,
        "total_positions_count": total_positions_count,
        "latest_nav_date": latest_nav_date,
        "return_1w": calculate_period_return(series_for_returns, 7),
        "return_ytd": calculate_period_return(series_for_returns, days_ytd),
        "return_1m": calculate_period_return(series_for_returns, 30),
        "return_3m": calculate_period_return(series_for_returns, 90),
        "return_6m": calculate_period_return(series_for_returns, 180),
        "return_1y": calculate_period_return(series_for_returns, 365),
    }
    _analytics_cache[cache_key] = (datetime.now(), res)
    return res


# ── Excel Export Endpoints ───────────────────────────────────────────────────

def _resolve_export_user_id(authorization: object | None = None, token: object | None = None) -> str:
    """Resuelve el usuario autenticado para la descarga, ya sea por Header Bearer o por query param token.
    Si no hay token o es inválido, recurre al usuario por defecto 'asier' para garantizar la descarga sin errores."""
    auth_str = authorization if isinstance(authorization, str) else None
    tok_str = token if isinstance(token, str) else None
    raw = None
    if auth_str and auth_str.startswith("Bearer "):
        raw = auth_str.split(" ", 1)[1]
    elif tok_str:
        raw = tok_str
    if raw:
        from app.services.auth_service import verify_access_token
        try:
            uid = verify_access_token(raw)
            if uid:
                return uid
        except Exception:
            pass
    return "asier"


@router.get("/export/positions-excel")
async def export_positions_excel_endpoint(
    broker: str | None = None,
    authorization: str | None = Header(None),
    token: str | None = None,
    db: Session = Depends(get_db),
):
    """Exporta las posiciones actuales con todas sus métricas a formato Excel (.xlsx)."""
    from app.services.excel_export import generate_positions_excel
    user_id = _resolve_export_user_id(authorization, token)
    positions = await get_positions(user_id=user_id, broker=broker, refresh=False, db=db)
    buf = generate_positions_excel(positions, broker=broker)
    today_str = datetime.now().strftime("%Y-%m-%d")
    b_tag = f"_{broker.lower()}" if broker and broker.lower() not in ("all", "todos") else ""
    filename = f"Cartera_Posiciones{b_tag}_{today_str}.xlsx"
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/export/performance-excel")
async def export_performance_excel_endpoint(
    broker: str | None = None,
    period: str = "all",
    authorization: str | None = Header(None),
    token: str | None = None,
    db: Session = Depends(get_db),
):
    """Exporta el histórico de rendimientos diarios (serie temporal, plusvalías y flujos) a Excel (.xlsx)."""
    from app.services.excel_export import generate_performance_excel
    user_id = _resolve_export_user_id(authorization, token)
    perf = await get_performance(period=period, user_id=user_id, broker=broker, db=db)
    buf = generate_performance_excel(perf, broker=broker, period=period)
    today_str = datetime.now().strftime("%Y-%m-%d")
    b_tag = f"_{broker.lower()}" if broker and broker.lower() not in ("all", "todos") else ""
    p_tag = f"_{period.lower()}" if period and period.lower() != "all" else ""
    filename = f"Historico_Rendimiento{b_tag}{p_tag}_{today_str}.xlsx"
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/export/transactions-excel")
async def export_transactions_excel_endpoint(
    broker: str | None = None,
    authorization: str | None = Header(None),
    token: str | None = None,
    db: Session = Depends(get_db),
):
    """Exporta todas las operaciones y movimientos a Excel (.xlsx)."""
    from app.services.excel_export import generate_transactions_excel
    from app.routers.transactions import get_transactions
    user_id = _resolve_export_user_id(authorization, token)
    txs = get_transactions(user_id=user_id, broker=broker, db=db)
    buf = generate_transactions_excel(txs, broker=broker)
    today_str = datetime.now().strftime("%Y-%m-%d")
    b_tag = f"_{broker.lower()}" if broker and broker.lower() not in ("all", "todos") else ""
    filename = f"Operaciones_Historial{b_tag}_{today_str}.xlsx"
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/export/full-portfolio-excel")
async def export_full_portfolio_excel_endpoint(
    broker: str | None = None,
    period: str = "all",
    authorization: str | None = Header(None),
    token: str | None = None,
    db: Session = Depends(get_db),
):
    """Genera un libro Excel multi-hoja con Resumen Ejecutivo, Posiciones, Histórico Diario y Operaciones."""
    from app.services.excel_export import generate_full_portfolio_excel
    from app.routers.transactions import get_transactions
    user_id = _resolve_export_user_id(authorization, token)
    positions_task = get_positions(user_id=user_id, broker=broker, refresh=False, db=db)
    summary_task = get_portfolio_summary(user_id=user_id, broker=broker, db=db)
    perf_task = get_performance(period=period, user_id=user_id, broker=broker, db=db)
    positions, summary, perf = await asyncio.gather(positions_task, summary_task, perf_task)
    txs = get_transactions(user_id=user_id, broker=broker, db=db)

    buf = generate_full_portfolio_excel(summary, positions, perf, txs, broker=broker, period=period)
    today_str = datetime.now().strftime("%Y-%m-%d")
    b_tag = f"_{broker.lower()}" if broker and broker.lower() not in ("all", "todos") else ""
    filename = f"Cartera_Informe_Completo{b_tag}_{today_str}.xlsx"
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
