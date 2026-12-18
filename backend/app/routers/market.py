"""
Market data router — real-time stock quotes via Yahoo Finance.
Includes pre/post market prices, market state, and data freshness timestamps.
"""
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
from fastapi import APIRouter, Depends
from typing import Optional
import asyncio
import logging
import time
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import PriceCache
from app.routers.portfolio import _get_all_transactions, _get_asset
from app.services.finance_engine import calculate_positions

import math

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/market", tags=["market"])


def _clean_float(v, default=None):
    """Safely convert a value to float, converting NaN/Inf to default (None)."""
    if v is None:
        return default
    try:
        val = float(v)
        if math.isnan(val) or math.isinf(val):
            return default
        return val
    except (ValueError, TypeError):
        return default


def _sanitize_for_json(obj):
    """Recursively converts NaN and Inf floats to None for RFC 8259 JSON compliance."""
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    elif isinstance(obj, dict):
        return {k: _sanitize_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [_sanitize_for_json(v) for v in obj]
    return obj

# ── Curated stock universe with metadata ───────────────────────────────────────
STOCK_UNIVERSE = [
    # ── Tecnología ─────────────────────────────────────────────
    {"ticker": "AAPL",   "name": "Apple",              "domain": "apple.com",          "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 3450000000000},
    {"ticker": "MSFT",   "name": "Microsoft",          "domain": "microsoft.com",      "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 3120000000000},
    {"ticker": "NVDA",   "name": "Nvidia",             "domain": "nvidia.com",         "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 3100000000000},
    {"ticker": "GOOGL",  "name": "Alphabet",           "domain": "google.com",         "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 2050000000000},
    {"ticker": "META",   "name": "Meta",               "domain": "meta.com",           "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 1480000000000},
    {"ticker": "AVGO",   "name": "Broadcom",           "domain": "broadcom.com",       "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 780000000000},
    {"ticker": "ORCL",   "name": "Oracle",             "domain": "oracle.com",         "sector": "Tecnología",    "index": ["SP500"],             "default_market_cap": 380000000000},
    {"ticker": "ASML.AS","name": "ASML",               "domain": "asml.com",           "sector": "Tecnología",    "index": ["DAX","NASDAQ100"],   "default_market_cap": 320000000000},
    {"ticker": "CRM",    "name": "Salesforce",         "domain": "salesforce.com",     "sector": "Tecnología",    "index": ["SP500"],             "default_market_cap": 280000000000},
    {"ticker": "AMD",    "name": "AMD",                "domain": "amd.com",            "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 240000000000},
    {"ticker": "SAP.DE", "name": "SAP",                "domain": "sap.com",            "sector": "Tecnología",    "index": ["DAX"],               "default_market_cap": 240000000000},
    {"ticker": "ADBE",   "name": "Adobe",              "domain": "adobe.com",          "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 220000000000},
    {"ticker": "IBM",    "name": "IBM",                "domain": "ibm.com",            "sector": "Tecnología",    "index": ["SP500"],             "default_market_cap": 210000000000},
    {"ticker": "CSCO",   "name": "Cisco",              "domain": "cisco.com",          "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 200000000000},
    {"ticker": "QCOM",   "name": "Qualcomm",           "domain": "qualcomm.com",       "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 190000000000},
    {"ticker": "AMAT",   "name": "Applied Materials",  "domain": "appliedmaterials.com","sector": "Tecnología",   "index": ["SP500","NASDAQ100"], "default_market_cap": 160000000000},
    {"ticker": "PLTR",   "name": "Palantir",           "domain": "palantir.com",       "sector": "Tecnología",    "index": ["SP500"],             "default_market_cap": 140000000000},
    {"ticker": "MU",     "name": "Micron",             "domain": "micron.com",         "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 120000000000},
    {"ticker": "INTC",   "name": "Intel",              "domain": "intel.com",          "sector": "Tecnología",    "index": ["SP500","NASDAQ100"], "default_market_cap": 110000000000},
    {"ticker": "AMS.MC", "name": "Amadeus IT",         "domain": "amadeus.com",        "sector": "Tecnología",    "index": ["IBEX35"],            "default_market_cap": 30000000000},

    # ── Consumo Cíclico y Defensivo ───────────────────────────
    {"ticker": "AMZN",   "name": "Amazon",             "domain": "amazon.com",         "sector": "Consumo",       "index": ["SP500","NASDAQ100"], "default_market_cap": 1950000000000},
    {"ticker": "TSLA",   "name": "Tesla",              "domain": "tesla.com",          "sector": "Consumo",       "index": ["SP500","NASDAQ100"], "default_market_cap": 760000000000},
    {"ticker": "WMT",    "name": "Walmart",            "domain": "walmart.com",        "sector": "Consumo",       "index": ["SP500"],             "default_market_cap": 680000000000},
    {"ticker": "COST",   "name": "Costco",             "domain": "costco.com",         "sector": "Consumo",       "index": ["SP500","NASDAQ100"], "default_market_cap": 410000000000},
    {"ticker": "HD",     "name": "Home Depot",         "domain": "homedepot.com",      "sector": "Consumo",       "index": ["SP500"],             "default_market_cap": 390000000000},
    {"ticker": "PG",     "name": "Procter & Gamble",   "domain": "pg.com",             "sector": "Consumo",       "index": ["SP500"],             "default_market_cap": 380000000000},
    {"ticker": "MC.PA",  "name": "LVMH",              "domain": "lvmh.com",           "sector": "Consumo",       "index": ["CAC40"],             "default_market_cap": 350000000000},
    {"ticker": "KO",     "name": "Coca-Cola",          "domain": "coca-colacompany.com","sector": "Consumo",      "index": ["SP500"],             "default_market_cap": 280000000000},
    {"ticker": "PEP",    "name": "PepsiCo",            "domain": "pepsico.com",        "sector": "Consumo",       "index": ["SP500","NASDAQ100"], "default_market_cap": 210000000000},
    {"ticker": "MCD",    "name": "McDonald's",         "domain": "mcdonalds.com",      "sector": "Consumo",       "index": ["SP500"],             "default_market_cap": 210000000000},
    {"ticker": "PM",     "name": "Philip Morris",      "domain": "pmi.com",            "sector": "Consumo",       "index": ["SP500"],             "default_market_cap": 190000000000},
    {"ticker": "ITX.MC", "name": "Inditex",            "domain": "inditex.com",        "sector": "Consumo",       "index": ["IBEX35"],            "default_market_cap": 160000000000},

    # ── Financiero ─────────────────────────────────────────────
    {"ticker": "BRK-B",  "name": "Berkshire Hathaway", "domain": "berkshirehathaway.com","sector": "Financiero",  "index": ["SP500"],             "default_market_cap": 980000000000},
    {"ticker": "JPM",    "name": "JPMorgan Chase",     "domain": "jpmorganchase.com",  "sector": "Financiero",    "index": ["SP500"],             "default_market_cap": 640000000000},
    {"ticker": "V",      "name": "Visa",               "domain": "visa.com",           "sector": "Financiero",    "index": ["SP500"],             "default_market_cap": 570000000000},
    {"ticker": "MA",     "name": "Mastercard",         "domain": "mastercard.com",     "sector": "Financiero",    "index": ["SP500"],             "default_market_cap": 460000000000},
    {"ticker": "BAC",    "name": "Bank of America",    "domain": "bankofamerica.com",  "sector": "Financiero",    "index": ["SP500"],             "default_market_cap": 320000000000},
    {"ticker": "WFC",    "name": "Wells Fargo",        "domain": "wellsfargo.com",     "sector": "Financiero",    "index": ["SP500"],             "default_market_cap": 240000000000},
    {"ticker": "AXP",    "name": "American Express",   "domain": "americanexpress.com","sector": "Financiero",    "index": ["SP500"],             "default_market_cap": 190000000000},
    {"ticker": "GS",     "name": "Goldman Sachs",      "domain": "goldmansachs.com",   "sector": "Financiero",    "index": ["SP500"],             "default_market_cap": 180000000000},
    {"ticker": "MS",     "name": "Morgan Stanley",     "domain": "morganstanley.com",  "sector": "Financiero",    "index": ["SP500"],             "default_market_cap": 170000000000},
    {"ticker": "BLK",    "name": "BlackRock",          "domain": "blackrock.com",      "sector": "Financiero",    "index": ["SP500"],             "default_market_cap": 150000000000},
    {"ticker": "ALV.DE", "name": "Allianz",            "domain": "allianz.com",        "sector": "Financiero",    "index": ["DAX"],               "default_market_cap": 120000000000},
    {"ticker": "SAN.MC", "name": "Santander",          "domain": "santander.com",      "sector": "Financiero",    "index": ["IBEX35"],            "default_market_cap": 80000000000},
    {"ticker": "BBVA.MC","name": "BBVA",               "domain": "bbva.com",           "sector": "Financiero",    "index": ["IBEX35"],            "default_market_cap": 65000000000},

    # ── Salud ──────────────────────────────────────────────────
    {"ticker": "LLY",    "name": "Eli Lilly",          "domain": "lilly.com",          "sector": "Salud",         "index": ["SP500"],             "default_market_cap": 820000000000},
    {"ticker": "UNH",    "name": "UnitedHealth",       "domain": "unitedhealthgroup.com","sector": "Salud",       "index": ["SP500"],             "default_market_cap": 520000000000},
    {"ticker": "JNJ",    "name": "Johnson & Johnson",  "domain": "jnj.com",            "sector": "Salud",         "index": ["SP500"],             "default_market_cap": 390000000000},
    {"ticker": "ABBV",   "name": "AbbVie",             "domain": "abbvie.com",         "sector": "Salud",         "index": ["SP500"],             "default_market_cap": 340000000000},
    {"ticker": "MRK",    "name": "Merck",              "domain": "merck.com",          "sector": "Salud",         "index": ["SP500"],             "default_market_cap": 260000000000},
    {"ticker": "AZN",    "name": "AstraZeneca",        "domain": "astrazeneca.com",    "sector": "Salud",         "index": ["SP500","NASDAQ100"], "default_market_cap": 240000000000},
    {"ticker": "AMGN",   "name": "Amgen",              "domain": "amgen.com",          "sector": "Salud",         "index": ["SP500","NASDAQ100"], "default_market_cap": 170000000000},
    {"ticker": "PFE",    "name": "Pfizer",             "domain": "pfizer.com",         "sector": "Salud",         "index": ["SP500"],             "default_market_cap": 150000000000},
    {"ticker": "GILD",   "name": "Gilead",             "domain": "gilead.com",         "sector": "Salud",         "index": ["SP500","NASDAQ100"], "default_market_cap": 120000000000},

    # ── Industrial ─────────────────────────────────────────────
    {"ticker": "GE",     "name": "GE Aerospace",       "domain": "ge.com",             "sector": "Industrial",    "index": ["SP500"],             "default_market_cap": 210000000000},
    {"ticker": "CAT",    "name": "Caterpillar",        "domain": "caterpillar.com",    "sector": "Industrial",    "index": ["SP500"],             "default_market_cap": 190000000000},
    {"ticker": "RTX",    "name": "RTX Corp",           "domain": "rtx.com",            "sector": "Industrial",    "index": ["SP500"],             "default_market_cap": 170000000000},
    {"ticker": "SIE.DE", "name": "Siemens",            "domain": "siemens.com",        "sector": "Industrial",    "index": ["DAX"],               "default_market_cap": 160000000000},
    {"ticker": "UNP",    "name": "Union Pacific",      "domain": "up.com",             "sector": "Industrial",    "index": ["SP500"],             "default_market_cap": 150000000000},
    {"ticker": "HON",    "name": "Honeywell",          "domain": "honeywell.com",      "sector": "Industrial",    "index": ["SP500","NASDAQ100"], "default_market_cap": 140000000000},
    {"ticker": "BA",     "name": "Boeing",             "domain": "boeing.com",         "sector": "Industrial",    "index": ["SP500"],             "default_market_cap": 130000000000},

    # ── Comunicación ───────────────────────────────────────────
    {"ticker": "NFLX",   "name": "Netflix",            "domain": "netflix.com",        "sector": "Comunicación",  "index": ["SP500","NASDAQ100"], "default_market_cap": 310000000000},
    {"ticker": "DIS",    "name": "Disney",             "domain": "thewaltdisneycompany.com","sector": "Comunicación","index": ["SP500"],         "default_market_cap": 210000000000},
    {"ticker": "VZ",     "name": "Verizon",            "domain": "verizon.com",        "sector": "Comunicación",  "index": ["SP500"],             "default_market_cap": 170000000000},
    {"ticker": "T",      "name": "AT&T",               "domain": "att.com",            "sector": "Comunicación",  "index": ["SP500"],             "default_market_cap": 140000000000},
    {"ticker": "TEF.MC", "name": "Telefónica",         "domain": "telefonica.com",     "sector": "Comunicación",  "index": ["IBEX35"],            "default_market_cap": 25000000000},

    # ── Energía & Utilidades ───────────────────────────────────
    {"ticker": "XOM",    "name": "ExxonMobil",         "domain": "exxonmobil.com",     "sector": "Energía",       "index": ["SP500"],             "default_market_cap": 490000000000},
    {"ticker": "CVX",    "name": "Chevron",            "domain": "chevron.com",        "sector": "Energía",       "index": ["SP500"],             "default_market_cap": 280000000000},
    {"ticker": "SHEL",   "name": "Shell",              "domain": "shell.com",          "sector": "Energía",       "index": ["SP500"],             "default_market_cap": 220000000000},
    {"ticker": "COP",    "name": "ConocoPhillips",     "domain": "conocophillips.com", "sector": "Energía",       "index": ["SP500"],             "default_market_cap": 130000000000},
    {"ticker": "NEE",    "name": "NextEra Energy",     "domain": "nexteraenergy.com",  "sector": "Energía",       "index": ["SP500"],             "default_market_cap": 160000000000},
    {"ticker": "IBE.MC", "name": "Iberdrola",          "domain": "iberdrola.com",      "sector": "Energía",       "index": ["IBEX35"],            "default_market_cap": 90000000000},
    {"ticker": "REP.MC", "name": "Repsol",             "domain": "repsol.com",         "sector": "Energía",       "index": ["IBEX35"],            "default_market_cap": 20000000000},

    # ── ETFs Cartera (Réplicas de Fondos) ──────────────────────
    {"ticker": "SPY",    "name": "SPDR S&P 500 ETF Trust",            "domain": "ssga.com",      "sector": "ETF Cartera", "index": ["ETFs", "SP500"],      "default_market_cap": 580000000000},
    {"ticker": "URTH",   "name": "iShares MSCI World ETF",            "domain": "ishares.com",   "sector": "ETF Cartera", "index": ["ETFs", "MSCI World"], "default_market_cap": 4500000000},
    {"ticker": "ACWI",   "name": "iShares MSCI ACWI ETF",             "domain": "ishares.com",   "sector": "ETF Cartera", "index": ["ETFs", "MSCI World"], "default_market_cap": 22000000000},
    {"ticker": "XLK",    "name": "Technology Select Sector SPDR",     "domain": "ssga.com",      "sector": "ETF Cartera", "index": ["ETFs", "SP500"],      "default_market_cap": 72000000000},
    {"ticker": "COWZ",   "name": "Pacer US Cash Cows 100 ETF",        "domain": "paceretfs.com", "sector": "ETF Cartera", "index": ["ETFs"],               "default_market_cap": 24000000000},
    {"ticker": "EEM",    "name": "iShares MSCI Emerging Markets ETF", "domain": "ishares.com",   "sector": "ETF Cartera", "index": ["ETFs", "Emergentes"], "default_market_cap": 20000000000},
    {"ticker": "EWJ",    "name": "iShares MSCI Japan ETF",            "domain": "ishares.com",   "sector": "ETF Cartera", "index": ["ETFs"],               "default_market_cap": 14000000000},
    {"ticker": "FEZ",    "name": "SPDR EURO STOXX 50 ETF",            "domain": "ssga.com",      "sector": "ETF Cartera", "index": ["ETFs", "EUROSTOXX", "Euro 50"], "default_market_cap": 4000000000},
    {"ticker": "EFV",    "name": "iShares MSCI EAFE Value ETF",       "domain": "ishares.com",   "sector": "ETF Cartera", "index": ["ETFs"],               "default_market_cap": 17000000000},
    {"ticker": "AVDV",   "name": "Avantis Int. Small Cap Value ETF",  "domain": "avantisinvestors.com", "sector": "ETF Cartera", "index": ["ETFs"],        "default_market_cap": 7500000000},
    {"ticker": "SHYG",   "name": "iShares 0-5Y High Yield Corp Bond", "domain": "ishares.com",   "sector": "ETF Cartera", "index": ["ETFs"],               "default_market_cap": 6500000000},
    {"ticker": "IGSB",   "name": "iShares 1-5Y Investment Grade Corp","domain": "ishares.com",   "sector": "ETF Cartera", "index": ["ETFs"],               "default_market_cap": 21000000000},
    {"ticker": "IXJ",    "name": "iShares Global Healthcare ETF",     "domain": "ishares.com",   "sector": "ETF Cartera", "index": ["ETFs"],               "default_market_cap": 4000000000},
    {"ticker": "BWX",    "name": "SPDR International Treasury Bond",  "domain": "ssga.com",      "sector": "ETF Cartera", "index": ["ETFs"],               "default_market_cap": 1200000000},
    {"ticker": "IAU",    "name": "iShares Gold Trust",                "domain": "ishares.com",   "sector": "ETF Cartera", "index": ["ETFs", "Materias Primas"], "default_market_cap": 32000000000},

    # ── Materias Primas, Cripto & Divisas ──────────────────────
    {"ticker": "GC=F",     "name": "Oro (Futuros)",           "domain": "gold.org",       "sector": "Materias Primas", "index": ["COMMODITIES", "Materias Primas"], "default_market_cap": None},
    {"ticker": "SI=F",     "name": "Plata (Futuros)",         "domain": "silverinstitute.org", "sector": "Materias Primas", "index": ["COMMODITIES", "Materias Primas"], "default_market_cap": None},
    {"ticker": "BZ=F",     "name": "Petróleo Brent",          "domain": "theice.com",     "sector": "Materias Primas", "index": ["COMMODITIES", "Materias Primas"], "default_market_cap": None},
    {"ticker": "CL=F",     "name": "Petróleo WTI",            "domain": "cmegroup.com",   "sector": "Materias Primas", "index": ["COMMODITIES", "Materias Primas"], "default_market_cap": None},
    {"ticker": "BTC-EUR",  "name": "Bitcoin (EUR)",           "domain": "bitcoin.org",    "sector": "Criptoactivo",   "index": ["CRYPTO", "Cripto"],                 "default_market_cap": 1400000000000},
    {"ticker": "EURUSD=X", "name": "EUR/USD",                 "domain": "ecb.europa.eu",  "sector": "Divisas (Forex)","index": ["FOREX", "Divisas"],                "default_market_cap": None},
    {"ticker": "EURJPY=X", "name": "EUR/JPY",                 "domain": "boj.or.jp",      "sector": "Divisas (Forex)","index": ["FOREX", "Divisas"],                "default_market_cap": None},
]

# Index quotes for ticker bar
ROTATING_TICKER_SYMBOLS = {
    "^GSPC", "^IXIC", "URTH", "EEM", "^IBEX", "^STOXX50E",
    "^N225", "GC=F", "BZ=F", "BTC-EUR", "EURUSD=X", "EURJPY=X"
}

INDEX_TICKERS = {
    "S&P 500":         "^GSPC",
    "NASDAQ":          "^IXIC",
    "Dow Jones":       "^DJI",
    "IBEX 35":         "^IBEX",
    "Euro 50":         "^STOXX50E",
    "DAX 40":          "^GDAXI",
    "CAC 40":          "^FCHI",
    "FTSE 100":        "^FTSE",
    "Nikkei 225":      "^N225",
    "Hang Seng":       "^HSI",
    "MSCI World":      "URTH",
    "Emergentes":      "EEM",
    "Oro":             "GC=F",
    "Petróleo":        "BZ=F",
    "BTC/EUR":         "BTC-EUR",
    "EUR/USD":         "EURUSD=X",
    "EUR/JPY":         "EURJPY=X",
}

# Proxy futures for indices that don't publish extended-hours quotes directly on cash index
INDEX_PROXY_MAP = {
    "^GSPC": "ES=F",   # S&P 500 E-mini futures (CME Globex)
    "^IXIC": "NQ=F",   # Nasdaq 100 E-mini futures (CME Globex)
    "^N225": "NIY=F",  # Nikkei 225 Yen Futures (CME Globex)
    "URTH":  "ES=F",   # MSCI World ETF proyectado vía futuros S&P 500 fuera de sesión regular
}

# Proxy mapping for portfolio ETF replicas outside regular cash sessions (09:30-16:00 ET)
# to keep replicas in sync with live 24h CME futures or European cash sessions
ETF_PREMARKET_LIVE_PROXIES = {
    "SPY":  "ES=F",       # Futuros S&P 500 24h CME Globex (réplica exacta para S&P 500)
    "FEZ":  "^STOXX50E",  # Euro Stoxx 50 cash index (sesión europea 09:00 - 17:30 CET)
    "EFV":  "^STOXX50E",  # RV Internacional EAFE Value (sesión europea)
    "AVDV": "^STOXX50E",  # RV Internacional Small/Mid Cap Value (sesión europea)
    "EWJ":  "NIY=F",      # Futuros Nikkei 225 24h CME Globex (guía RV Japón fuera de horas de Tokio)
    "EPP":  "NIY=F",      # Futuros Nikkei 225 24h (guía Asia-Pacífico ex-Japón fuera de sesión regular)
    "URTH": "ES=F",       # Futuros S&P 500 24h CME Globex (guía RV global antes de apertura NY)
    "ACWI": "ES=F",       # Futuros S&P 500 24h
    "XLK":  "NQ=F",       # Futuros Nasdaq 100 24h CME Globex (guía tecnológica para DNB y Polar)
    "COWZ": "ES=F",       # Futuros S&P 500 24h (guía RV EE.UU.)
    "IXJ":  "ES=F",       # Futuros S&P 500 24h CME Globex (guía RV Sector Salud)
    "ICLN": "NQ=F",       # Futuros Nasdaq 100 24h (guía Smart Energy)
    "BWX":  "ZN=F",       # Futuros 10-Yr T-Note 24h CME Globex (guía Deuda Soberana / Renta Fija)
    "HYG":  "ZN=F",       # Futuros 10-Yr T-Note 24h (guía Crédito / Renta Fija Privada)
    "SHYG": "ZN=F",       # Futuros 10-Yr T-Note 24h (guía Crédito High Yield Corta Duración)
    "IGSB": "ZN=F",       # Futuros 10-Yr T-Note 24h (guía Crédito Corporativo IG Corta Duración)
    "IAU":  "GC=F",       # Futuros Oro 24h CME Comex (guía Oro físico fuera de horas)
}

# In-memory cache (shorter TTL for real-time feel)
_quote_cache: dict = {}
CACHE_TTL = 60  # 1 minute — refresh more aggressively


def _get_cached_ticker(ticker: str) -> dict | None:
    cache_key = f"tick_{ticker}"
    if cache_key in _quote_cache and time.time() - _quote_cache[cache_key]["ts"] < CACHE_TTL:
        return _quote_cache[cache_key]["data"]
    return None


def _set_cached_ticker(ticker: str, data: dict):
    if data and "error" not in data:
        _quote_cache[f"tick_{ticker}"] = {"data": data, "ts": time.time()}


def _is_fresh(key: str) -> bool:
    if key not in _quote_cache:
        return False
    return time.time() - _quote_cache[key]["ts"] < CACHE_TTL


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor, as_completed


def get_market_session_for_ticker(ticker: str, dt_utc: datetime | None = None) -> str:
    """
    Returns the exact active trading session state for a given asset:
    - Crypto ('BTC-EUR', 'BTC'): always 'REGULAR' (24/7).
    - Forex ('=X'): 'REGULAR' (24/5 from Sunday 21:00 UTC to Friday 22:00 UTC), 'CLOSED' on weekends.
    - Commodity futures ('GC=F', 'BZ=F', etc.): 'REGULAR' when continuous trading is active
      (Sun 18:00 ET to Fri 17:00 ET, excluding daily 17:00-18:00 ET halt), else 'CLOSED'.
    - European stocks & indices ('.MC', '.PA', '.DE', '.AS', '^IBEX', '^STOXX50E'): 'REGULAR' (09:00-17:30 CET) or 'CLOSED'.
    - Asian stocks & indices ('^N225', '.T'): 'REGULAR' during Tokyo hours (09:00-15:30 JST).
      Outside Tokyo hours, if CME Nikkei futures are trading, returns 'FUTURES'.
    - US cash indices with futures proxy ('^GSPC', '^IXIC'):
      - 'REGULAR': 09:30-16:00 ET weekdays.
      - 'POST': 16:00-20:00 ET weekdays (after-hours).
      - 'PRE': 04:00-09:30 ET weekdays (official US pre-market).
      - 'FUTURES': overnight CME Globex trading (20:00-04:00 ET weekdays, Sunday 18:00-24:00 ET).
      - 'CLOSED': weekends (Friday 17:00 ET to Sunday 18:00 ET) and daily halt (17:00-18:00 ET).
    - US index futures ('ES=F', 'NQ=F', 'NIY=F'): 'REGULAR' whenever Globex is trading, else 'CLOSED'.
    - US stocks & ETFs (AAPL, MSFT, URTH, EEM):
      - 'REGULAR': 09:30-16:00 ET weekdays.
      - 'PRE': 04:00-09:30 ET weekdays.
      - 'POST': 16:00-20:00 ET weekdays.
      - 'CLOSED': weekends & overnight.
    """
    if "BTC" in ticker or ticker.endswith("-USD") or ticker.endswith("-EUR"):
        return "REGULAR"

    if dt_utc is None:
        dt_utc = datetime.now(timezone.utc)

    # Forex pairs (24/5 from Sunday 21:00 UTC to Friday 22:00 UTC)
    if ticker.endswith("=X"):
        weekday = dt_utc.weekday()
        if weekday == 5:  # Saturday
            return "CLOSED"
        if weekday == 6 and dt_utc.hour < 21:  # Sunday before 21:00 UTC
            return "CLOSED"
        if weekday == 4 and dt_utc.hour >= 22:  # Friday after 22:00 UTC
            return "CLOSED"
        return "REGULAR"

    dt_ny = dt_utc.astimezone(ZoneInfo("America/New_York"))
    weekday_ny = dt_ny.weekday()  # 0=Mon..4=Fri, 5=Sat, 6=Sun
    mins_ny = dt_ny.hour * 60 + dt_ny.minute

    # Direct index futures (ES=F, NQ=F, NIY=F)
    if ticker in ("ES=F", "NQ=F", "NIY=F", "YM=F", "RTY=F"):
        if weekday_ny == 5 or (weekday_ny == 6 and dt_ny.hour < 18) or (weekday_ny == 4 and mins_ny >= 17 * 60):
            return "CLOSED"
        if 0 <= weekday_ny <= 3 and 17 * 60 <= mins_ny < 18 * 60:
            return "CLOSED"
        return "REGULAR"

    # Commodity futures (GC=F, BZ=F, CL=F, etc.)
    if ticker.endswith("=F"):
        if weekday_ny == 5 or (weekday_ny == 6 and dt_ny.hour < 18) or (weekday_ny == 4 and mins_ny >= 17 * 60):
            return "CLOSED"
        if 0 <= weekday_ny <= 3 and 17 * 60 <= mins_ny < 18 * 60:
            return "CLOSED"
        return "REGULAR"

    # European assets (Stocks & Indices)
    if any(ticker.endswith(s) for s in (".MC", ".PA", ".DE", ".AS")) or ticker in ("^IBEX", "^STOXX50E", "^GDAXI"):
        dt_eu = dt_utc.astimezone(ZoneInfo("Europe/Madrid"))
        if dt_eu.weekday() >= 5:
            return "CLOSED"
        mins_eu = dt_eu.hour * 60 + dt_eu.minute
        if 9 * 60 <= mins_eu < 17 * 60 + 30:
            return "REGULAR"
        return "CLOSED"

    # Asian assets (Tokyo, Hong Kong, etc.)
    if ticker in ("^N225", "^HSI") or any(ticker.endswith(s) for s in (".T", ".HK", ".SS", ".SZ")):
        dt_tokyo = dt_utc.astimezone(ZoneInfo("Asia/Tokyo"))
        weekday_tokyo = dt_tokyo.weekday()
        mins_tokyo = dt_tokyo.hour * 60 + dt_tokyo.minute
        if weekday_tokyo < 5 and 9 * 60 <= mins_tokyo < 16 * 60:
            return "REGULAR"
        # If outside Asian cash hours, check if proxy future is trading on Globex
        if ticker in INDEX_PROXY_MAP:
            if weekday_ny == 5 or (weekday_ny == 6 and dt_ny.hour < 18) or (weekday_ny == 4 and mins_ny >= 17 * 60):
                return "CLOSED"
            if 0 <= weekday_ny <= 3 and 17 * 60 <= mins_ny < 18 * 60:
                return "CLOSED"
            return "FUTURES"
        return "CLOSED"

    # Cash Indices with futures proxies (^GSPC, ^IXIC)
    if ticker in INDEX_PROXY_MAP:
        if weekday_ny == 5 or (weekday_ny == 4 and mins_ny >= 17 * 60):
            return "CLOSED"
        if weekday_ny == 6:
            return "FUTURES" if dt_ny.hour >= 18 else "CLOSED"

        if 9 * 60 + 30 <= mins_ny < 16 * 60:
            return "REGULAR"
        elif 4 * 60 <= mins_ny < 9 * 60 + 30:
            return "PRE"
        elif 16 * 60 <= mins_ny < 20 * 60:
            return "POST"
        else:
            return "FUTURES"

    # US stocks and ETFs (default)
    if weekday_ny >= 5:
        return "CLOSED"

    if 9 * 60 + 30 <= mins_ny < 16 * 60:
        return "REGULAR"
    elif 4 * 60 <= mins_ny < 9 * 60 + 30:
        return "PRE"
    elif 16 * 60 <= mins_ny < 20 * 60:
        return "POST"
    else:
        return "CLOSED"


import httpx as _httpx
from urllib.parse import quote as _url_quote

_SHARED_HTTP_CLIENT = _httpx.Client(
    timeout=6.0,
    follow_redirects=True,
    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    limits=_httpx.Limits(max_connections=35, max_keepalive_connections=25, keepalive_expiry=60.0),
)


def _fetch_yahoo_chart_quote(ticker: str) -> dict | None:
    """Fast quote fetch through Yahoo's v8 chart endpoint using persistent keep-alive connection pool."""
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{_url_quote(ticker, safe='')}"
        response = _SHARED_HTTP_CLIENT.get(
            url,
            params={"range": "1d", "interval": "1m", "includePrePost": "true"},
        )
        response.raise_for_status()
        chart = response.json().get("chart", {})
        result = (chart.get("result") or [None])[0]
        if not result:
            return None

        meta = result.get("meta", {})
        quote_data = (result.get("indicators", {}).get("quote") or [{}])[0]
        timestamps = result.get("timestamp") or []
        closes = quote_data.get("close") or []
        valid_prices = [
            (timestamp, _clean_float(price))
            for timestamp, price in zip(timestamps, closes)
            if _clean_float(price) is not None
        ]
        last_price = valid_prices[-1][1] if valid_prices else None
        regular_price = _clean_float(meta.get("regularMarketPrice")) or last_price
        if regular_price is None:
            return None

        market_state = get_market_session_for_ticker(ticker)

        previous_close = _clean_float(meta.get("chartPreviousClose")) or _clean_float(meta.get("previousClose"))
        raw_pre = _clean_float(meta.get("preMarketPrice"))
        raw_post = _clean_float(meta.get("postMarketPrice"))

        # Fallback to actual pre/post trades from valid_prices if meta leaves them empty
        current_period = meta.get("currentTradingPeriod", {})
        pre_start = current_period.get("pre", {}).get("start", 0)
        post_start = current_period.get("post", {}).get("start", 0)

        if raw_pre is None and market_state == "PRE" and valid_prices and valid_prices[-1][0] >= pre_start:
            raw_pre = valid_prices[-1][1]

        if raw_post is None and market_state in ("POST", "POSTPOST") and valid_prices and valid_prices[-1][0] >= post_start:
            raw_post = valid_prices[-1][1]

        pre_price = raw_pre if market_state == "PRE" else None
        post_price = raw_post if market_state in ("POST", "POSTPOST") else None
        display_price = (
            pre_price if market_state == "PRE" and pre_price is not None
            else post_price if market_state in ("POST", "POSTPOST") and post_price is not None
            else regular_price
        )

        if market_state == "PRE" and pre_price is not None and regular_price is not None:
            reference = regular_price
        elif market_state in ("POST", "POSTPOST") and post_price is not None and regular_price is not None:
            reference = regular_price
        else:
            reference = previous_close or regular_price

        change = round(display_price - reference, 4) if (display_price is not None and reference is not None) else 0.0
        change_pct = round(change / reference * 100, 2) if (reference and reference > 0 and change is not None) else 0.0

        if ticker == "EURUSD=X" and meta.get("regularMarketChangePercent") is not None:
            raw_chg_pct = _clean_float(meta.get("regularMarketChangePercent"))
            if raw_chg_pct is not None and regular_price:
                calc_prev = regular_price / (1.0 + raw_chg_pct / 100.0)
                previous_close = round(calc_prev, 4)
                reference = previous_close
                change = round(display_price - reference, 4) if display_price is not None else 0.0
                change_pct = round(raw_chg_pct, 2)
        elif ticker.endswith("=F") and meta.get("regularMarketChangePercent") is not None:
            raw_chg_pct = _clean_float(meta.get("regularMarketChangePercent"))
            if raw_chg_pct is not None and reference and display_price:
                change = round(display_price - reference, 4)
                change_pct = round(raw_chg_pct, 2)

        def latest_value(key: str):
            values = quote_data.get(key) or []
            return next((value for value in reversed(values) if _clean_float(value) is not None), None)

        price_precision = 4 if ticker == "EURUSD=X" else None

        def rounded(value):
            clean_v = _clean_float(value)
            if clean_v is None:
                return None
            decimals = price_precision if price_precision is not None else (2 if abs(clean_v) >= 1 else 6)
            return round(clean_v, decimals)

        reg_chg = round(regular_price - previous_close, 4) if (regular_price and previous_close) else 0.0
        raw_reg_pct = _clean_float(meta.get("regularMarketChangePercent"))
        reg_chg_pct = (
            round(raw_reg_pct, 2)
            if raw_reg_pct is not None
            else (round((regular_price - previous_close) / previous_close * 100.0, 2) if (regular_price and previous_close) else 0.0)
        )

        return _sanitize_for_json({
            "ticker": ticker,
            "price": rounded(display_price),
            "regular_price": rounded(regular_price),
            "regular_change": _clean_float(reg_chg, 0.0),
            "regular_change_pct": _clean_float(reg_chg_pct, 0.0),
            "pre_market_price": rounded(pre_price),
            "post_market_price": rounded(post_price),
            "pre_market_change_pct": round((pre_price - regular_price) / regular_price * 100, 2) if pre_price is not None and regular_price else None,
            "post_market_change_pct": round((post_price - regular_price) / regular_price * 100, 2) if post_price is not None and regular_price else None,
            "market_state": market_state,
            "prev_close": rounded(previous_close),
            "change": _clean_float(round(change, 4), 0.0),
            "change_pct": _clean_float(round(change_pct, 2), 0.0),
            "day_high": rounded(max((value for value in quote_data.get("high", []) if _clean_float(value) is not None), default=meta.get("regularMarketDayHigh"))),
            "day_low": rounded(min((value for value in quote_data.get("low", []) if _clean_float(value) is not None), default=meta.get("regularMarketDayLow"))),
            "volume": int(latest_value("volume") or meta.get("regularMarketVolume") or 0) or None,
            "market_cap": _clean_float(meta.get("marketCap")),
            "currency": meta.get("currency", "USD"),
            "last_updated": _now_iso(),
        })
    except Exception as e:
        logger.debug(f"Yahoo chart fallback failed for {ticker}: {e}")
        return None


def _fetch_ticker_extended(ticker: str) -> dict:
    """Fetch a single ticker with pre/post market and market state, prioritizing fast chart endpoint."""
    cached = _get_cached_ticker(ticker)
    if cached:
        return cached

    # Fast path: single keep-alive HTTP request to Yahoo v8 chart API (~40ms, includes pre/post + regular + prev_close)
    fast_q = _fetch_yahoo_chart_quote(ticker)
    if fast_q and fast_q.get("price") is not None and fast_q.get("prev_close") is not None:
        _set_cached_ticker(ticker, fast_q)
        return fast_q

    import yfinance as yf
    try:
        t = yf.Ticker(ticker)
        fi = t.fast_info

        regular_price = _clean_float(getattr(fi, "last_price", None))
        quote_type    = getattr(fi, "quote_type", "")
        reg_prev_close = _clean_float(getattr(fi, "regular_market_previous_close", None))
        fi_prev_close  = _clean_float(getattr(fi, "previous_close", None))

        if quote_type == "FUTURE" or ticker.endswith("=F"):
            prev_close = reg_prev_close or fi_prev_close
        else:
            prev_close = fi_prev_close or reg_prev_close

        day_high      = _clean_float(getattr(fi, "day_high", None))
        day_low       = _clean_float(getattr(fi, "day_low", None))
        volume        = _clean_float(getattr(fi, "last_volume", None))
        market_cap    = _clean_float(getattr(fi, "market_cap", None))
        currency      = getattr(fi, "currency", "USD")

        pre_price  = None
        post_price = None
        pre_chg_pct  = None
        post_chg_pct = None
        market_state = get_market_session_for_ticker(ticker)

        chart_q = fast_q
        if chart_q:
            if regular_price is None:
                regular_price = _clean_float(chart_q.get("regular_price"))
            if not prev_close:
                prev_close = _clean_float(chart_q.get("prev_close"))
            if not day_high:
                day_high = _clean_float(chart_q.get("day_high"))
            if not day_low:
                day_low = _clean_float(chart_q.get("day_low"))
            if not volume:
                volume = _clean_float(chart_q.get("volume"))
            if not market_cap:
                market_cap = _clean_float(chart_q.get("market_cap"))
            if not currency:
                currency = chart_q.get("currency")
            if market_state == "PRE":
                pre_price = _clean_float(chart_q.get("pre_market_price"))
                pre_chg_pct = _clean_float(chart_q.get("pre_market_change_pct"))
            elif market_state in ("POST", "POSTPOST"):
                post_price = _clean_float(chart_q.get("post_market_price"))
                post_chg_pct = _clean_float(chart_q.get("post_market_change_pct"))

        if market_state == "PRE":
            post_price = None
            post_chg_pct = None
            display_price = pre_price if pre_price is not None else regular_price
        elif market_state in ("POST", "POSTPOST"):
            pre_price = None
            pre_chg_pct = None
            display_price = post_price if post_price is not None else regular_price
        else:
            pre_price = None
            post_price = None
            pre_chg_pct = None
            post_chg_pct = None
            display_price = regular_price

        if display_price is None:
            if fast_q:
                _set_cached_ticker(ticker, fast_q)
                return _sanitize_for_json(fast_q)
            return {"ticker": ticker, "error": "no_price"}

        if market_state == "PRE":
            if pre_price is not None and regular_price is not None and abs(pre_price - regular_price) > 0.0001:
                ref = regular_price
                chg = round(display_price - ref, 4)
                chg_pct = pre_chg_pct if pre_chg_pct is not None else round((display_price - ref) / ref * 100, 2)
            elif pre_chg_pct is not None and abs(pre_chg_pct) > 0.001:
                ref = regular_price or display_price
                chg_pct = pre_chg_pct
                chg = round((ref * chg_pct) / 100.0, 4) if ref else 0.0
            else:
                ref = regular_price or display_price
                chg = 0.0
                chg_pct = 0.0
        elif market_state in ("POST", "POSTPOST"):
            if post_price is not None and regular_price is not None and abs(post_price - regular_price) > 0.0001:
                ref = regular_price
                chg = round(display_price - ref, 4)
                chg_pct = post_chg_pct if post_chg_pct is not None else round((display_price - ref) / ref * 100, 2)
            elif post_chg_pct is not None and abs(post_chg_pct) > 0.001:
                ref = regular_price or display_price
                chg_pct = post_chg_pct
                chg = round((ref * chg_pct) / 100.0, 4) if ref else 0.0
            else:
                ref = regular_price or display_price
                chg = 0.0
                chg_pct = 0.0
        else:
            ref = prev_close or regular_price or display_price
            chg = round(display_price - ref, 4) if (display_price is not None and ref is not None) else 0.0
            chg_pct = round((display_price - ref) / ref * 100, 2) if (ref and ref > 0 and display_price is not None) else 0.0

        price_precision = 4 if ticker == "EURUSD=X" else None
        if price_precision is not None:
            if display_price is not None:
                display_price = round(display_price, price_precision)
            if regular_price is not None:
                regular_price = round(regular_price, price_precision)
            if prev_close is not None:
                prev_close = round(prev_close, price_precision)

        def _r(v, precision=None):
            clean_v = _clean_float(v)
            if clean_v is None:
                return None
            if precision is not None:
                return round(clean_v, precision)
            decimals = 2 if abs(clean_v) >= 1 else 6
            return round(clean_v, decimals)

        reg_chg = round(regular_price - prev_close, 4) if (regular_price and prev_close) else 0.0
        fi_reg_pct = _clean_float(getattr(fi, "regular_market_change_percent", None))
        reg_chg_pct = (
            round(fi_reg_pct, 2)
            if fi_reg_pct is not None
            else (round((regular_price - prev_close) / prev_close * 100.0, 2) if (regular_price and prev_close) else 0.0)
        )

        res = _sanitize_for_json({
            "ticker":              ticker,
            "price":               _r(display_price, price_precision),
            "regular_price":       _r(regular_price, price_precision),
            "regular_change":      _clean_float(reg_chg, 0.0),
            "regular_change_pct":  _clean_float(reg_chg_pct, 0.0),
            "pre_market_price":    _r(pre_price, price_precision),
            "post_market_price":   _r(post_price, price_precision),
            "pre_market_change_pct":  _clean_float(pre_chg_pct),
            "post_market_change_pct": _clean_float(post_chg_pct),
            "market_state":        market_state,
            "prev_close":          _r(prev_close, price_precision),
            "change":              _clean_float(round(chg, 4), 0.0),
            "change_pct":          _clean_float(round(chg_pct, 2), 0.0),
            "day_high":            _r(day_high, price_precision),
            "day_low":             _r(day_low, price_precision),
            "volume":              int(volume) if volume else None,
            "market_cap":          _clean_float(market_cap),
            "currency":            currency or "USD",
            "last_updated":        _now_iso(),
        })
        _set_cached_ticker(ticker, res)
        return res
    except Exception as e:
        logger.debug(f"Error fetching {ticker}: {e}")
        if fast_q:
            _set_cached_ticker(ticker, fast_q)
            return fast_q
        return {"ticker": ticker, "error": str(e)}


def _fetch_quotes_extended(tickers: list[str]) -> dict:
    """Fetch all tickers in parallel using extended info (pre/post market)."""
    if not tickers:
        return {}
    result = {}
    max_workers = max(1, min(20, len(tickers)))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(_fetch_ticker_extended, t): t for t in tickers}
        for future in as_completed(futures, timeout=25):
            try:
                data = future.result()
                if "error" not in data:
                    result[data["ticker"]] = data
            except Exception as e:
                logger.debug(f"Future error: {e}")
    return result


_refreshing_keys: set = set()


async def _refresh_quotes_in_background(cache_key: str, tickers: list[str]):
    if cache_key in _refreshing_keys:
        return
    _refreshing_keys.add(cache_key)
    try:
        quotes = await asyncio.to_thread(_fetch_quotes_extended, tickers)
        if quotes:
            _quote_cache[cache_key] = {"data": quotes, "ts": time.time()}
    except Exception as e:
        logger.debug(f"Background quotes refresh error: {e}")
    finally:
        _refreshing_keys.discard(cache_key)


@router.get("/quotes")
async def get_quotes(index: Optional[str] = None):
    """Return quotes for the full stock universe, optionally filtered by index in-memory."""
    all_tickers = [s["ticker"] for s in STOCK_UNIVERSE]
    cache_key = "quotes_all"

    # Always cache the full universe under 'quotes_all' so switching index tabs is 0ms
    if _is_fresh(cache_key):
        cached_data = _quote_cache[cache_key]
        quotes = cached_data["data"]
        cache_ts = cached_data["ts"]
    elif cache_key in _quote_cache:
        cached_data = _quote_cache[cache_key]
        quotes = cached_data["data"]
        cache_ts = cached_data["ts"]
        asyncio.create_task(_refresh_quotes_in_background(cache_key, all_tickers))
    else:
        quotes = await asyncio.to_thread(_fetch_quotes_extended, all_tickers)
        cache_ts = time.time()
        _quote_cache[cache_key] = {"data": quotes, "ts": cache_ts}

    universe = STOCK_UNIVERSE
    if index and index != "Todos":
        universe = [s for s in STOCK_UNIVERSE if index in s["index"]]

    result = []
    for stock in universe:
        q = quotes.get(stock["ticker"], {})
        result.append({
            **stock,
            "price":               q.get("price"),
            "regular_price":       q.get("regular_price"),
            "pre_market_price":    q.get("pre_market_price"),
            "post_market_price":   q.get("post_market_price"),
            "market_state":        q.get("market_state", "REGULAR"),
            "change":              q.get("change"),
            "change_pct":          q.get("change_pct"),
            "prev_close":          q.get("prev_close"),
            "market_cap":          q.get("market_cap") or stock.get("default_market_cap", 100_000_000_000),
            "volume":              q.get("volume"),
            "currency":            q.get("currency", "USD"),
            "day_high":            q.get("day_high"),
            "day_low":             q.get("day_low"),
            "last_updated":        q.get("last_updated", _now_iso()),
            "logo_url":            f"https://www.google.com/s2/favicons?domain={stock['domain']}&sz=128",
        })

    return _sanitize_for_json({
        "stocks":          result,
        "count":           len(result),
        "cached":          _is_fresh(cache_key),
        "cache_timestamp": datetime.fromtimestamp(cache_ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    })


async def _refresh_indices_in_background():
    if "indices" in _refreshing_keys:
        return
    _refreshing_keys.add("indices")
    try:
        await _fetch_indices_fresh()
    except Exception as e:
        logger.debug(f"Background indices refresh error: {e}")
    finally:
        _refreshing_keys.discard("indices")


@router.get("/indices")
async def get_indices():
    """Return live index quotes for the ticker bar — with extended hours and futures proxies."""
    cache_key = "indices"
    if _is_fresh(cache_key):
        return _quote_cache[cache_key]["data"]

    if cache_key in _quote_cache:
        asyncio.create_task(_refresh_indices_in_background())
        return _quote_cache[cache_key]["data"]

    return await _fetch_indices_fresh()


async def _fetch_indices_fresh():
    cache_key = "indices"
    tickers = list(INDEX_TICKERS.values())
    proxy_tickers = [p for p in INDEX_PROXY_MAP.values() if p not in tickers]
    all_tickers = tickers + proxy_tickers

    quotes = await asyncio.to_thread(_fetch_quotes_extended, all_tickers)

    domain_map = {
        "S&P 500":         "spglobal.com",
        "NASDAQ":          "nasdaq.com",
        "MSCI World":      "msci.com",
        "Emergentes":      "msci.com",
        "MSCI Emergentes": "msci.com",
        "IBEX 35":         "bolsasymercados.es",
        "Euro 50":         "stoxx.com",
        "Euro Stoxx 50":   "stoxx.com",
        "Nikkei 225":      "nikkei.com",
        "Oro":             "gold.org",
        "Petróleo":        "theice.com",
        "Petróleo Brent":  "theice.com",
        "BTC/EUR":         "bitcoin.org",
        "EUR/USD":         "ecb.europa.eu",
        "EUR/JPY":         "boj.or.jp",
        "DAX 40":          "boerse-frankfurt.de",
        "CAC 40":          "euronext.com",
        "FTSE 100":        "londonstockexchange.com",
        "Dow Jones":       "spglobal.com",
        "Hang Seng":       "hsi.com.hk",
    }
    sector_map = {
        "S&P 500":         "Índice Bursátil USA",
        "NASDAQ":          "Índice Tecnológico",
        "Dow Jones":       "Índice Industrial USA",
        "MSCI World":      "Índice Global Desarrollado",
        "Emergentes":      "Índice Mercados Emergentes",
        "MSCI Emergentes": "Índice Mercados Emergentes",
        "IBEX 35":         "Índice Bursátil España",
        "Euro 50":         "Índice Bursátil Europeo",
        "Euro Stoxx 50":   "Índice Bursátil Europeo",
        "DAX 40":          "Índice Bursátil Alemania",
        "CAC 40":          "Índice Bursátil Francia",
        "FTSE 100":        "Índice Bursátil Reino Unido",
        "Nikkei 225":      "Índice Bursátil Japón",
        "Hang Seng":       "Índice Bursátil Hong Kong",
        "Oro":             "Materia Prima (Metales)",
        "Petróleo":        "Materia Prima (Energía)",
        "Petróleo Brent":  "Materia Prima (Energía)",
        "BTC/EUR":         "Criptoactivo",
        "EUR/USD":         "Mercado de Divisas (Forex)",
        "EUR/JPY":         "Mercado de Divisas (Forex)",
    }

    result = []
    for name, ticker in INDEX_TICKERS.items():
        q = dict(quotes.get(ticker, {}))

        idx_state = get_market_session_for_ticker(ticker)
        q["market_state"] = idx_state

        if idx_state == "REGULAR":
            q["pre_market_price"] = None
            q["post_market_price"] = None
            q["pre_market_change_pct"] = None
            q["post_market_change_pct"] = None
            base_p = q.get("regular_price") or q.get("price")
            prev_p = q.get("prev_close")
            if base_p:
                q["price"] = base_p
                if prev_p and prev_p > 0:
                    q["change"] = round(base_p - prev_p, 4)
                    q["change_pct"] = round((base_p - prev_p) / prev_p * 100, 2)

        elif ticker in INDEX_PROXY_MAP and idx_state in ("PRE", "POST", "FUTURES"):
            # Cash index projected via active futures proxy (ES=F, NQ=F, NIY=F)
            proxy_sym = INDEX_PROXY_MAP[ticker]
            proxy_q = quotes.get(proxy_sym, {})
            proxy_p = proxy_q.get("price") or proxy_q.get("regular_price")
            proxy_prev = proxy_q.get("prev_close")

            if proxy_p and proxy_prev and proxy_prev > 0:
                proxy_pct = round((proxy_p - proxy_prev) / proxy_prev * 100, 2)
                base_p = q.get("regular_price") or q.get("price") or q.get("prev_close")

                if base_p:
                    implied_ext = round(base_p * (1 + proxy_pct / 100), 2)
                    implied_change = round(implied_ext - base_p, 2)
                    if idx_state == "PRE":
                        q["pre_market_price"] = implied_ext
                        q["pre_market_change_pct"] = proxy_pct
                        q["post_market_price"] = None
                        q["post_market_change_pct"] = None
                    elif idx_state in ("POST", "POSTPOST"):
                        q["post_market_price"] = implied_ext
                        q["post_market_change_pct"] = proxy_pct
                        q["pre_market_price"] = None
                        q["pre_market_change_pct"] = None
                    else:  # FUTURES (overnight Globex session)
                        q["pre_market_price"] = implied_ext
                        q["pre_market_change_pct"] = proxy_pct
                        q["post_market_price"] = None
                        q["post_market_change_pct"] = None

                    q["price"] = implied_ext
                    q["change"] = implied_change
                    q["change_pct"] = proxy_pct
                    q["regular_price"] = base_p
                    q["proxy_used"] = proxy_sym

        elif idx_state in ("PRE", "POST"):
            # Asset with direct pre/post data (e.g. ETFs like URTH, EEM)
            if idx_state == "PRE" and q.get("pre_market_price") is not None:
                q["price"] = q["pre_market_price"]
                if q.get("pre_market_change_pct") is not None:
                    q["change_pct"] = q["pre_market_change_pct"]
            elif idx_state in ("POST", "POSTPOST") and q.get("post_market_price") is not None:
                q["price"] = q["post_market_price"]
                if q.get("post_market_change_pct") is not None:
                    q["change_pct"] = q["post_market_change_pct"]
            else:
                base_p = q.get("regular_price") or q.get("price") or q.get("prev_close")
                if base_p:
                    q["price"] = base_p

        elif idx_state == "CLOSED":
            q["pre_market_price"] = None
            q["post_market_price"] = None
            q["pre_market_change_pct"] = None
            q["post_market_change_pct"] = None
            base_p = _clean_float(q.get("regular_price") or q.get("price") or q.get("prev_close"))
            prev_p = _clean_float(q.get("prev_close"))
            if base_p:
                q["price"] = base_p
                if prev_p and prev_p > 0:
                    q["change"] = round(base_p - prev_p, 4)
                    q["change_pct"] = round((base_p - prev_p) / prev_p * 100, 2)

        cur = "EUR" if ticker in ("^IBEX", "^GDAXI", "^STOXX50E", "BTC-EUR") else "JPY" if ticker in ("^N225", "EURJPY=X") else "USD"
        result.append({
            "name":              name,
            "ticker":            ticker,
            "domain":            domain_map.get(name, "finance.yahoo.com"),
            "sector":            sector_map.get(name, "Índice de Mercado"),
            "index":             [name],
            "price":             _clean_float(q.get("price")),
            "regular_price":     _clean_float(q.get("regular_price")),
            "pre_market_price":  _clean_float(q.get("pre_market_price")),
            "post_market_price": _clean_float(q.get("post_market_price")),
            "pre_market_change_pct":  _clean_float(q.get("pre_market_change_pct")),
            "post_market_change_pct": _clean_float(q.get("post_market_change_pct")),
            "market_state":      q.get("market_state", "REGULAR"),
            "change":            _clean_float(q.get("change"), 0.0),
            "change_pct":        _clean_float(q.get("change_pct"), 0.0),
            "prev_close":        _clean_float(q.get("prev_close")),
            "day_high":          _clean_float(q.get("day_high")),
            "day_low":           _clean_float(q.get("day_low")),
            "volume":            q.get("volume"),
            "currency":          cur,
            "market_cap":        _clean_float(q.get("market_cap")),
            "proxy_used":        q.get("proxy_used"),
            "last_updated":      q.get("last_updated", _now_iso()),
            "logo_url":          "",
            "is_ticker":         ticker in ROTATING_TICKER_SYMBOLS,
        })

    data = _sanitize_for_json({
        "indices":         result,
        "cache_timestamp": _now_iso(),
    })
    _quote_cache[cache_key] = {"data": data, "ts": time.time()}
    return data


_history_cache: dict = {}
HISTORY_CACHE_TTL = 120  # 2 minutes


def _fetch_history_sync(ticker: str, period: str) -> dict:
    import yfinance as yf
    valid_periods = {"1d", "5d", "1mo", "6mo", "1y", "5y", "max"}
    if period not in valid_periods:
        period = "1mo"

    # For 1mo, use 1h interval for rich, recurrent data points (~150-250 points instead of 20)
    interval = (
        "5m" if period == "1d"
        else "15m" if period == "5d"
        else "1h" if period == "1mo"
        else "1d" if period in ("6mo", "1y")
        else "1wk"
    )

    target_ticker = ticker
    try:
        t = yf.Ticker(target_ticker)
        h = t.history(period=period, interval=interval)
        if h.empty and target_ticker in INDEX_PROXY_MAP and period in ("1d", "5d"):
            t = yf.Ticker(INDEX_PROXY_MAP[target_ticker])
            h = t.history(period=period, interval=interval)
        if h.empty and period == "1mo":
            # Fallback to daily if 1h not available
            h = t.history(period="1mo", interval="1d")
        elif h.empty and period in ("1d", "5d"):
            h = t.history(period="1mo", interval="1d")

        points = []
        for idx, row in h.iterrows():
            close_val = row.get("Close")
            if close_val is None or (isinstance(close_val, float) and (close_val != close_val)):
                continue
            p = round(float(close_val), 4)
            if period == "1d":
                lbl = idx.strftime("%H:%M")
                d_str = idx.strftime("%d %b, %H:%M")
            elif period in ("5d", "1mo", "6mo"):
                lbl = idx.strftime("%d %b")
                d_str = idx.strftime("%d %b %Y") if period == "6mo" else idx.strftime("%d %b, %H:%M")
            else:
                lbl = idx.strftime("%b %y")
                d_str = idx.strftime("%d %b %Y")
            points.append({
                "date": d_str,
                "time": lbl,
                "price": p
            })

        if not points:
            fi = t.fast_info
            curr = _clean_float(getattr(fi, "last_price", None), default=100.0)
            prev = _clean_float(getattr(fi, "previous_close", None), default=curr)
            points = [
                {"date": "Inicio", "time": "Inicio", "price": round(float(prev), 4)},
                {"date": "Actual", "time": "Actual", "price": round(float(curr), 4)},
            ]

        first_p = _clean_float(points[0]["price"] if points else 0, 0.0)
        last_p = _clean_float(points[-1]["price"] if points else 0, 0.0)
        chg = round(last_p - first_p, 4)
        chg_pct = round((last_p - first_p) / first_p * 100, 2) if first_p and first_p > 0 else 0.0
        prices = [pt["price"] for pt in points if _clean_float(pt.get("price")) is not None]

        return _sanitize_for_json({
            "ticker": ticker,
            "period": period,
            "count": len(points),
            "period_change": _clean_float(chg, 0.0),
            "period_change_pct": _clean_float(chg_pct, 0.0),
            "min_price": min(prices) if prices else 0.0,
            "max_price": max(prices) if prices else 0.0,
            "points": points,
        })
    except Exception as e:
        logger.warning(f"Error fetching history for {ticker} ({period}): {e}")
        return {
            "ticker": ticker,
            "period": period,
            "count": 0,
            "period_change": 0,
            "period_change_pct": 0,
            "min_price": 0,
            "max_price": 0,
            "points": [],
            "error": str(e),
        }


@router.get("/history")
async def get_market_history(ticker: str, period: str = "1mo"):
    """Return historical prices for a market ticker with period change and min/max."""
    cache_key = f"{ticker}_{period}"
    now = time.time()
    if cache_key in _history_cache:
        cached = _history_cache[cache_key]
        if now - cached["ts"] < HISTORY_CACHE_TTL:
            return cached["data"]

    data = await asyncio.to_thread(_fetch_history_sync, ticker, period)
    _history_cache[cache_key] = {"data": data, "ts": now}
    return data


# Fixed whitelist: public index data only, no user-supplied tickers.
BENCHMARK_TICKERS = {
    "sp500": "^GSPC",
    "msci_world": "URTH",
    "nasdaq100": "QQQ",
    "eurostoxx50": "^STOXX50E",
    "nikkei225": "^N225",
}
BENCHMARK_PERIODS = {"1mo", "3mo", "6mo", "1y", "2y", "5y"}
BENCHMARK_CACHE_TTL = 1800
_benchmark_cache: dict = {}


def _fetch_benchmarks_sync(period: str) -> dict:
    import yfinance as yf
    from app.routers.portfolio import _get_ecb_deposit_rate

    closes: dict[str, dict[str, float]] = {}
    for key, ticker in BENCHMARK_TICKERS.items():
        try:
            hist = yf.Ticker(ticker).history(period=period, interval="1d")
            closes[key] = {
                str(idx.date()): float(row["Close"])
                for idx, row in hist.iterrows()
                if row["Close"] == row["Close"] and row["Close"] > 0
            }
        except Exception as e:
            logger.debug(f"Error fetching benchmark {key} ({ticker}): {e}")

    dates = sorted({d for series in closes.values() for d in series})
    if not dates:
        return {"period": period, "points": []}

    last: dict[str, float] = {}
    base: dict[str, float] = {}
    bce_factor = 1.0
    prev_date = None
    points = []
    for d in dates:
        point: dict = {"date": d}
        for key, series in closes.items():
            if d in series:
                last[key] = series[d]
                base.setdefault(key, series[d])
            point[key] = round((last[key] / base[key] - 1.0) * 100.0, 2) if key in last else 0.0

        if prev_date is not None:
            days = (datetime.strptime(d, "%Y-%m-%d") - datetime.strptime(prev_date, "%Y-%m-%d")).days
            if days > 0:
                bce_factor *= (1.0 + _get_ecb_deposit_rate(d) / 100.0) ** (days / 365.25)
        prev_date = d
        point["bce_rate"] = round((bce_factor - 1.0) * 100.0, 2)
        points.append(point)

    return _sanitize_for_json({"period": period, "points": points})


@router.get("/benchmarks")
async def get_benchmarks(period: str = "1y"):
    """Public index performance (% since start of period) for S&P 500, MSCI World, NASDAQ 100, Euro Stoxx 50, Nikkei 225 and the ECB deposit rate."""
    if period not in BENCHMARK_PERIODS:
        period = "1y"
    cached = _benchmark_cache.get(period)
    if cached and time.time() - cached["ts"] < BENCHMARK_CACHE_TTL:
        return cached["data"]

    data = await asyncio.to_thread(_fetch_benchmarks_sync, period)
    if data["points"]:
        _benchmark_cache[period] = {"data": data, "ts": time.time()}
    return data


# ── Simulated Fund Portfolio via Equivalent Proxy ETFs ──────────────────────────
PORTFOLIO_ETF_PROXIES = {
    # S&P 500 (Vanguard U.S. 500 Stock Index):
    "IE0032126645": {"ticker": "SPY",  "name": "SPDR S&P 500 ETF Trust", "desc": "S&P 500 (EE.UU.)"},
    # MSCI World Desarrollado:
    "IE00BYX5NX33": {"ticker": "URTH", "name": "iShares MSCI World ETF", "desc": "MSCI World (Acciones Globales)"},
    "IE000ZYRH0Q7": {"ticker": "URTH", "name": "iShares MSCI World ETF", "desc": "MSCI World Desarrollado"},
    "LU0996182563": {"ticker": "URTH", "name": "iShares MSCI World ETF", "desc": "MSCI World (Amundi)"},
    # Global ACWI / EPSVs:
    "0192#0011":    {"ticker": "ACWI", "name": "iShares MSCI ACWI ETF", "desc": "MSCI ACWI (Indexa Acciones)"},
    "01920011":     {"ticker": "ACWI", "name": "iShares MSCI ACWI ETF", "desc": "MSCI ACWI (Indexa Acciones)"},
    "0201G":         {"ticker": "ACWI", "name": "iShares MSCI ACWI ETF", "desc": "RV Mixta Global (Kutxabank EPSV)"},
    # Sector Tecnología:
    "LU0302296495": {"ticker": "XLK",  "name": "Technology Select SPDR", "desc": "Tecnología Global (DNB)"},
    "IE00BM95B621": {"ticker": "XLK",  "name": "Technology Select SPDR", "desc": "Tecnología Global (Polar)"},
    # Clean Energy / Smart Energy:
    "LU2145461757": {"ticker": "ICLN", "name": "iShares Global Clean Energy", "desc": "Energía Limpia / Smart Energy"},
    # Value Internacional (Azvalor, Cobas, Horos):
    "ES0112611001": {"ticker": "COWZ", "name": "Pacer US Cash Cows 100", "desc": "Value Internacional & Cash Flow"},
    "LU1598719752": {"ticker": "EFV",  "name": "iShares MSCI EAFE Value ETF", "desc": "Value Internacional EAFE (Cobas)"},
    "LU1372006947": {"ticker": "EFV",  "name": "iShares MSCI EAFE Value ETF", "desc": "Value Internacional EAFE (Cobas Selection)"},
    "ES0124037005": {"ticker": "EFV",  "name": "iShares MSCI EAFE Value ETF", "desc": "Value Internacional EAFE (Cobas Selección)"},
    "ES0124037039": {"ticker": "EFV",  "name": "iShares MSCI EAFE Value ETF", "desc": "Value Internacional EAFE (Cobas Selección)"},
    "ES0146309002": {"ticker": "AVDV", "name": "Avantis Int. Small Cap Value ETF", "desc": "Value Internacional Small/Mid Cap (Horos)"},
    # Mercados Emergentes:
    "IE000QAZP7L2": {"ticker": "EEM",  "name": "iShares MSCI Emerging Markets", "desc": "Mercados Emergentes"},
    "IE00BYX5M476": {"ticker": "EEM",  "name": "iShares MSCI Emerging Markets", "desc": "Mercados Emergentes"},
    # Japón y Asia-Pacífico:
    "IE00BYX5NH74": {"ticker": "EWJ",  "name": "iShares MSCI Japan ETF", "desc": "Renta Variable Japón"},
    "IE0007201266": {"ticker": "EPP",  "name": "iShares MSCI Pacific ex Japan ETF", "desc": "Asia-Pacífico ex-Japón (Australia, HK, Singapur)"},
    # Europa:
    "LU0261952682": {"ticker": "FEZ",  "name": "SPDR EURO STOXX 50 ETF", "desc": "Euro Stoxx 50 (Europa)"},
    # Salud:
    "LU0171307068": {"ticker": "IXJ",  "name": "iShares Global Healthcare ETF", "desc": "Salud y Biotecnología Global"},
    "IE00BKSBD942": {"ticker": "IXJ",  "name": "iShares Global Healthcare ETF", "desc": "Salud y Biotecnología Global (Polar)"},
    # Renta Fija / Bonos / Crédito / Liquidez:
    "ES0000012411": {"ticker": "LSX",  "name": "Bono España 5,75% Jul 32 (LS Exchange Bid)", "desc": "Precio de Venta en Tiempo Real (Cupón Corrido incl.)", "is_realtime": True},
    "CASH_TR_EUR":  {"ticker": "FIJO", "name": "Cuenta Remunerada (Sin fluctuación)", "desc": "Liquidez Remunerada EUR (2,50% TIN · Pago mensual)", "is_fixed": True},
    "LU1623762843": {"ticker": "HYG",  "name": "iShares iBoxx $ High Yield Corporate Bond", "desc": "Crédito y Renta Fija Privada"},
    "LU0840158819": {"ticker": "SHYG", "name": "iShares 0-5 Year High Yield Corp Bond", "desc": "Renta Fija Corporativa High Yield Corta Duración (Storm)"},
    "LU0840158496": {"ticker": "SHYG", "name": "iShares 0-5 Year High Yield Corp Bond", "desc": "Renta Fija Corporativa High Yield Corta Duración (Storm)"},
    "LU1915698069": {"ticker": "SHYG", "name": "iShares 0-5 Year High Yield Corp Bond", "desc": "Renta Fija Corporativa High Yield Corta Duración (Storm)"},
    "ES0140794001": {"ticker": "IGSB", "name": "iShares 1-5Y Investment Grade Corp Bond", "desc": "Crédito Corporativo & RF Mixta Corta Duración (Gamma)"},
    # Oro Físico:
    "IE00B4ND3602": {"ticker": "IAU",  "name": "iShares Gold Trust", "desc": "Oro Físico (ETC / Metales Preciosos)"},
    # Renta Variable Directa EE.UU. / Semiconductores:
    "US67066G1040": {"ticker": "NVDA", "name": "NVIDIA (Tiempo Real)", "desc": "Acción Directa en Tiempo Real", "is_realtime": True},
    # S&P 500 ETF:
    "IE00B5BMR087": {"ticker": "SPY",  "name": "iShares Core S&P 500 ETF", "desc": "S&P 500 (EE.UU.)", "is_realtime": True},
    # Criptoactivos:
    "BTC-EUR": {"ticker": "BTC-EUR", "name": "Bitcoin (Tiempo Real)", "desc": "Criptomoneda en Tiempo Real 24/7", "is_realtime": True},
}

_sim_portfolio_cache: dict[str, dict] = {}
_etf_intraday_cache: dict[str, dict] = {}
_comdirect_intraday_cache: dict[str, dict] = {}
SIM_PORTFOLIO_CACHE_TTL = 45  # 45 seconds for responsive live feel


def _fetch_comdirect_intraday_quote(isin: str) -> Optional[dict]:
    """Fetch live German secondary-market (e.g. gettex) quote & daily % change from comdirect.de for market estimation."""
    now = time.time()
    cached = _comdirect_intraday_cache.get(isin)
    if cached and (now - cached["ts"] < SIM_PORTFOLIO_CACHE_TTL):
        return cached["data"]
    try:
        import re
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
        }
        resp = _httpx.get(f"https://www.comdirect.de/inf/fonds/{isin}", headers=headers, timeout=4.0, follow_redirects=True)
        if resp.status_code != 200:
            return None
        m_kurs = re.search(
            r'Börse:\s*([^,]+),\s*Kurs:\s*([\d.,]+)\s*EUR,\s*Stand:\s*vom\s*(\d{2})\.(\d{2})\.(\d{4})',
            resp.text,
        )
        m_diff = re.search(r'Diff\.\s*Vortag.*?([+-]?[\d.,]+)\s*(?:&#160;|&nbsp;|\s)*%', resp.text, re.DOTALL)
        if not m_kurs or not m_diff:
            return None
        boerse, raw_price, _, _, _ = m_kurs.groups()
        price = round(float(raw_price.replace(".", "").replace(",", ".")), 4)
        chg_pct = round(float(m_diff.group(1).replace(".", "").replace(",", ".")), 2)
        if price <= 0:
            return None
        prev_close = round(price / (1.0 + chg_pct / 100.0), 4) if (1.0 + chg_pct / 100.0) > 0 else price
        data = {
            "price": price,
            "prev_close": prev_close,
            "change": round(price - prev_close, 4),
            "change_pct": chg_pct,
            "venue": boerse.strip(),
        }
        _comdirect_intraday_cache[isin] = {"data": data, "ts": now}
        return data
    except Exception:
        return None


def _fetch_simulated_portfolio_sync(period: str, active: dict, navs: dict, asset_meta: dict) -> dict:
    import yfinance as yf
    import pandas as pd

    if not active:
        return {
            "summary": {
                "total_value": 0.0,
                "simulated_daily_pct": 0.0,
                "simulated_daily_amount": 0.0,
                "market_state": "CLOSED",
                "as_of": _now_iso(),
                "period": period,
            },
            "holdings": [],
            "etfs_summary": [],
            "chart_points": [],
        }

    fund_values = {isin: active[isin]["shares"] * navs.get(isin, active[isin].get("avg_cost", 0)) for isin in active.keys()}
    total_val = sum(fund_values.values())

    etf_weights = {}
    holdings = []
    unique_etfs = set()

    for isin, f_val in fund_values.items():
        if isin == "CASH_TR_EUR":
            proxy_info = {"ticker": "FIJO", "name": "Cuenta Remunerada (Sin fluctuación)", "desc": "Liquidez Remunerada EUR (2,50% TIN · Pago mensual)", "is_fixed": True}
        elif isin.startswith("CASH_"):
            proxy_info = {"ticker": "FIJO", "name": "Liquidez / Cuenta (Sin fluctuación)", "desc": "Liquidez pendiente disponible EUR", "is_fixed": True}
        elif isin == "US67066G1040":
            proxy_info = {"ticker": "NVDA", "name": "NVIDIA (Tiempo Real)", "desc": "Acción Directa en Tiempo Real", "is_realtime": True}
        else:
            proxy_info = PORTFOLIO_ETF_PROXIES.get(
                isin,
                {"ticker": "URTH", "name": "iShares MSCI World ETF", "desc": "Global Equities"}
            )
        etf_ticker = proxy_info["ticker"]
        unique_etfs.add(etf_ticker)
        w = (f_val / total_val) if total_val > 0 else 0
        etf_weights[etf_ticker] = etf_weights.get(etf_ticker, 0.0) + w

        meta = asset_meta.get(isin, {})
        holdings.append({
            "isin": isin,
            "fund_name": meta.get("name", isin),
            "broker": meta.get("broker", "myinvestor"),
            "shares": round(active[isin]["shares"], 4),
            "nav": round(navs.get(isin, active[isin].get("avg_cost", 0)), 4),
            "fund_value": round(f_val, 2),
            "weight": round(w * 100, 2),
            "etf_ticker": etf_ticker,
            "etf_name": proxy_info["name"],
            "etf_desc": proxy_info["desc"],
            "is_fixed": bool(proxy_info.get("is_fixed")),
            "is_realtime": bool(proxy_info.get("is_realtime")),
        })

    etf_tickers_list = sorted(list(unique_etfs))
    fetch_tickers = sorted(list((unique_etfs - {"FIJO", "LSX", "BTC-EUR"}) | {"EURUSD=X"}))

    # Extended quotes for all ETF proxies and EURUSD currency
    quotes = _fetch_quotes_extended(fetch_tickers)

    # Real-time Spanish Government Bond quote (LS Exchange Dirty Bid + accrued coupon)
    from app.services.price_service import _price_cache as _svc_pc
    bond_live = _svc_pc.get("ES0000012411", {})
    bond_p = bond_live.get("price") or navs.get("ES0000012411", 1.1457)
    bond_prev = bond_live.get("prev_close") or bond_p
    bond_chg = round(bond_p - bond_prev, 6)
    bond_chg_pct = bond_live.get("daily_change_pct") if bond_live.get("daily_change_pct") is not None else (round((bond_chg / bond_prev) * 100.0, 2) if bond_prev else 0.0)
    quotes["LSX"] = {
        "ticker": "LSX",
        "price": round(bond_p * 100.0, 3),
        "regular_price": round(bond_p * 100.0, 3),
        "prev_close": round(bond_prev * 100.0, 3),
        "change": round(bond_chg * 100.0, 3),
        "change_pct": bond_chg_pct,
        "regular_change_pct": bond_chg_pct,
        "official_close_pct": bond_chg_pct,
        "official_close_price": round(bond_prev * 100.0, 3),
        "market_state": "REGULAR",
        "is_indicative": False,
        "proxy_used": None,
        "currency": "EUR",
    }

    # Real-time Bitcoin EUR quote (Coinbase / Kraken 24/7)
    if "BTC-EUR" in unique_etfs:
        btc_live = _svc_pc.get("BTC-EUR", {})
        btc_p = btc_live.get("price") or navs.get("BTC-EUR", 41260.0)
        btc_prev = btc_live.get("prev_close") or btc_p
        btc_chg = round(btc_p - btc_prev, 2)
        btc_chg_pct = btc_live.get("daily_change_pct") if btc_live.get("daily_change_pct") is not None else (round((btc_chg / btc_prev) * 100.0, 2) if btc_prev else 0.0)
        quotes["BTC-EUR"] = {
            "ticker": "BTC-EUR",
            "price": round(btc_p, 2),
            "regular_price": round(btc_p, 2),
            "prev_close": round(btc_prev, 2),
            "change": btc_chg,
            "change_pct": btc_chg_pct,
            "regular_change_pct": btc_chg_pct,
            "official_close_pct": btc_chg_pct,
            "official_close_price": round(btc_prev, 2),
            "market_state": "REGULAR",
            "is_indicative": False,
            "proxy_used": None,
            "currency": "EUR",
        }

    # Inyección de activo fijo (cuenta remunerada sin fluctuación intradía)
    fixed_bond_p = 1.0
    quotes["FIJO"] = {
        "ticker": "FIJO",
        "price": fixed_bond_p,
        "regular_price": fixed_bond_p,
        "prev_close": fixed_bond_p,
        "change": 0.0,
        "change_pct": 0.0,
        "regular_change_pct": 0.0,
        "official_close_pct": 0.0,
        "official_close_price": fixed_bond_p,
        "market_state": "CLOSED",
        "is_indicative": False,
        "proxy_used": None,
        "currency": "EUR",
    }

    # Fetch quotes for all needed proxies
    needed_proxy_tickers = list(set(ETF_PREMARKET_LIVE_PROXIES.values()))
    proxy_quotes = _fetch_quotes_extended(needed_proxy_tickers)

    from zoneinfo import ZoneInfo
    madrid_tz = ZoneInfo("Europe/Madrid")
    ny_tz = ZoneInfo("America/New_York")
    now_madrid = datetime.now(madrid_tz)
    now_ny = datetime.now(ny_tz)
    mins_ny_now = now_ny.hour * 60 + now_ny.minute
    is_pre_market_window = (now_ny.weekday() < 5) and (mins_ny_now < 9 * 60 + 30)

    for t in etf_tickers_list:
        if t == "FIJO":
            quotes["FIJO"]["change_pct"] = 0.0
            quotes["FIJO"]["official_close_pct"] = 0.0
            quotes["FIJO"]["official_close_price"] = fixed_bond_p
            quotes["FIJO"]["is_indicative"] = False
            quotes["FIJO"]["proxy_used"] = None
            continue
        if t == "LSX" or t == "BTC-EUR":
            continue

        q = quotes.get(t, {})
        m_state = q.get("market_state")
        # Record official regular session close values (guaranteed static historical close of last regular session)
        reg_p = q.get("regular_price") or q.get("price")
        prev_c = q.get("prev_close")
        if q.get("regular_change_pct") is not None:
            official_close_pct = q["regular_change_pct"]
        elif reg_p and prev_c and prev_c > 0:
            official_close_pct = round((reg_p - prev_c) / prev_c * 100.0, 2)
        else:
            official_close_pct = q.get("change_pct", 0.0) or 0.0

        official_close_price = reg_p if is_pre_market_window else (prev_c if (prev_c and prev_c > 0) else reg_p)
        quotes[t]["official_close_pct"] = official_close_pct
        quotes[t]["official_close_price"] = official_close_price
        quotes[t]["is_indicative"] = False
        quotes[t]["proxy_used"] = None

        # Only project with 24h futures/index proxies on weekdays BEFORE Wall Street opens (09:30 NY).
        # Once Wall Street opens (REGULAR, POST, or CLOSED after regular session), use the ETF's actual session performance.
        # Direct equities (like NVDA) always prioritize their actual real-time price & pre/post market trades.
        if t == "NVDA":
            pre_p = q.get("pre_market_price")
            post_p = q.get("post_market_price")
            if is_pre_market_window and pre_p and prev_c and prev_c > 0:
                quotes[t]["price"] = pre_p
                quotes[t]["change"] = round(pre_p - prev_c, 4)
                quotes[t]["change_pct"] = round((pre_p - prev_c) / prev_c * 100.0, 2)
            elif not is_pre_market_window and m_state in ("POST", "POSTPOST") and post_p and prev_c and prev_c > 0:
                quotes[t]["price"] = post_p
                quotes[t]["change"] = round(post_p - prev_c, 4)
                quotes[t]["change_pct"] = round((post_p - prev_c) / prev_c * 100.0, 2)
            else:
                quotes[t]["change_pct"] = official_close_pct
                if reg_p:
                    quotes[t]["price"] = reg_p
        elif is_pre_market_window:
            p_tick = ETF_PREMARKET_LIVE_PROXIES.get(t)
            if p_tick:
                pq = proxy_quotes.get(p_tick, {})
                p_chg = pq.get("change_pct")
                if p_chg is not None:
                    quotes[t]["change_pct"] = p_chg
                    quotes[t]["proxy_used"] = p_tick
                    quotes[t]["is_indicative"] = True
                    if official_close_price:
                        quotes[t]["price"] = round(official_close_price * (1.0 + p_chg / 100.0), 2)
            elif m_state == "PRE" and q.get("change_pct") is not None:
                quotes[t]["is_indicative"] = False
                quotes[t]["proxy_used"] = None
        else:
            post_p = q.get("post_market_price")
            if m_state in ("POST", "POSTPOST") and post_p and prev_c and prev_c > 0:
                quotes[t]["price"] = post_p
                quotes[t]["change"] = round(post_p - prev_c, 4)
                quotes[t]["change_pct"] = round((post_p - prev_c) / prev_c * 100.0, 2)
            else:
                quotes[t]["change_pct"] = official_close_pct
                if reg_p:
                    quotes[t]["price"] = reg_p

    # Attach live ETF quote info & simulated gain to each holding
    for h in holdings:
        if h.get("is_fixed") or h["etf_ticker"] == "FIJO":
            fixed_p = h.get("nav") or 1.1281
            h["etf_price"] = fixed_p
            h["etf_change_pct"] = 0.0
            h["etf_change"] = 0.0
            h["official_close_pct"] = 0.0
            h["official_close_price"] = fixed_p
            h["is_indicative"] = False
            h["proxy_used"] = None
            h["simulated_gain_amount"] = 0.0
            h["official_gain_amount"] = 0.0
            h["is_fixed"] = True
        else:
            q = quotes.get(h["etf_ticker"], {})
            chg_pct = q.get("change_pct", 0.0) or 0.0
            off_pct = q.get("official_close_pct", chg_pct)
            h["etf_price"] = q.get("price")
            h["etf_change_pct"] = chg_pct
            h["etf_change"] = q.get("change")
            h["official_close_pct"] = off_pct
            h["official_close_price"] = q.get("official_close_price")
            h["is_indicative"] = q.get("is_indicative", False)
            h["proxy_used"] = q.get("proxy_used")
            h["simulated_gain_amount"] = round(h["fund_value"] * (chg_pct / 100.0), 2)
            h["official_gain_amount"] = round(h["fund_value"] * (off_pct / 100.0), 2)

    # Currency (EUR / USD) impact analysis
    USD_EXPOSURE_WEIGHTS = {
        "SPY": 1.00,   # S&P 500 100% USD
        "XLK": 1.00,   # US Tech 100% USD
        "COWZ": 1.00,  # US Cash Cows 100% USD
        "URTH": 0.70,  # MSCI World ~70% US equities
        "ACWI": 0.65,  # MSCI ACWI ~65% US equities
        "EEM": 0.75,   # Emerging Markets ~75% USD linked
        "FEZ": 0.00,   # Euro Stoxx 50 0% USD (100% EUR)
        "EFV": 0.25,   # EAFE Value (Cobas Selection ~25% USD)
        "AVDV": 0.20,  # Int. Small Cap Value (Horos Value Internacional ~20% USD)
        "EWJ": 0.05,   # Japan ~5% USD
        "EPP": 0.18,   # Pacific ex-Japan (HKD pegged to USD ~18%, AUD/SGD/NZD ~82%)
        "IXJ": 0.70,   # Global Healthcare ~70% USD
        "FIJO": 0.00,  # Liquidez EUR 0% USD (100% EUR)
        "LSX": 0.00,   # Bono Soberano España 0% USD (100% EUR)
        "BWX": 0.00,   # Bonos Soberanos España 0% USD (100% EUR)
        "HYG": 1.00,   # US High Yield 100% USD
        "SHYG": 0.00,  # Storm Bond Fund RC EUR 0% USD (clase 100% cubierta a EUR)
        "IGSB": 0.15,  # Gamma Global FI ~15% USD / 85% EUR
        "ICLN": 0.60,  # Global Clean Energy ~60% USD
        "IAU": 1.00,   # Oro Físico cotizado globalmente en USD (XAU/USD)
        "NVDA": 1.00,  # NVIDIA 100% USD
        "BTC-EUR": 0.00,  # Bitcoin cotizado directamente en EUR
    }
    portfolio_usd_exposure = sum(etf_weights.get(t, 0.0) * USD_EXPOSURE_WEIGHTS.get(t, 0.70) for t in etf_tickers_list)

    eurusd_q = quotes.get("EURUSD=X") or _fetch_ticker_extended("EURUSD=X") or {}
    eurusd_rate = eurusd_q.get("price") or 1.1210
    eurusd_prev = eurusd_q.get("prev_close") or 1.1177
    eurusd_chg_pct = eurusd_q.get("change_pct", 0.0) or 0.0

    # When EUR/USD falls, USD strengthens against EUR (boosting EUR value of USD assets):
    usd_strength_pct = round(((eurusd_prev / eurusd_rate) - 1.0) * 100.0, 2) if (eurusd_rate and eurusd_prev) else round(-eurusd_chg_pct, 2)
    fx_contribution_pct = round(usd_strength_pct * portfolio_usd_exposure, 2)

    # Official close summary (last closed session)
    official_close_amount = round(sum(h.get("official_gain_amount", 0.0) for h in holdings), 2)
    official_close_pct = round((official_close_amount / total_val) * 100.0, 2) if total_val > 0 else 0.0
    official_close_eur_pct = official_close_pct  # At previous close FX baseline is 0%
    official_close_eur_amount = official_close_amount

    # Aggregated simulated daily % & € in local currency (USD) vs adjusted in EUR (live pre-market / active futures)
    simulated_daily_amount = round(sum(h.get("simulated_gain_amount", 0.0) for h in holdings), 2)
    simulated_daily_pct = round((simulated_daily_amount / total_val) * 100.0, 2) if total_val > 0 else 0.0

    simulated_eur_pct = round(simulated_daily_pct + fx_contribution_pct, 2)
    simulated_eur_amount = round(total_val * (simulated_eur_pct / 100.0), 2)

    urth_state = quotes.get("URTH", {}).get("market_state") or get_market_session_for_ticker("URTH")

    # Fetch history series for the chart with pre/post market support & aligned FX
    chart_points = []
    session_markers = []
    DIAS_ES = {0: "Lunes", 1: "Martes", 2: "Miércoles", 3: "Jueves", 4: "Viernes", 5: "Sábado", 6: "Domingo"}
    MESES_ES = {1: "ene", 2: "feb", 3: "mar", 4: "abr", 5: "may", 6: "jun", 7: "jul", 8: "ago", 9: "sep", 10: "oct", 11: "nov", 12: "dic"}

    from zoneinfo import ZoneInfo
    madrid_tz = ZoneInfo("Europe/Madrid")
    ny_tz = ZoneInfo("America/New_York")
    now_madrid = datetime.now(madrid_tz)
    now_ny = datetime.now(ny_tz)

    try:
        valid_periods = {"1d", "5d", "1mo"}
        fetch_period = period if period in valid_periods else "1d"
        interval = "5m" if fetch_period == "1d" else "15m" if fetch_period == "5d" else "1d"
        download_period = "2d" if fetch_period == "1d" else fetch_period
        include_prepost = fetch_period in ("1d", "5d")

        # Download cash ETFs, all futures/index proxies and EURUSD (cached across brokers for 45s)
        all_proxy_symbols = list(set(ETF_PREMARKET_LIVE_PROXIES.values()))
        all_known_etfs = list((set([p["ticker"] for p in PORTFOLIO_ETF_PROXIES.values()] + etf_tickers_list)) - {"FIJO"})
        download_tickers = sorted(list(set(all_known_etfs + all_proxy_symbols + ["ES=F", "NQ=F", "EURUSD=X"]) - {"FIJO", "LSX"}))

        df = None
        cached_df_entry = _etf_intraday_cache.get(fetch_period)
        if cached_df_entry and (time.time() - cached_df_entry["ts"] < 45):
            df = cached_df_entry["df"]
        else:
            df = yf.download(download_tickers, period=download_period, interval=interval, prepost=include_prepost, progress=False)
            if df is not None and not df.empty:
                _etf_intraday_cache[fetch_period] = {"df": df, "ts": time.time()}
        if df is not None and not df.empty:
            closes_raw = df["Close"] if "Close" in df else df
            if isinstance(closes_raw, pd.DataFrame):
                fx_closes_raw = closes_raw["EURUSD=X"] if ("EURUSD=X" in closes_raw.columns) else None
                
                # Fetch official previous regular close for proxies from daily data if needed
                proxy_prev_closes = {}
                for psym in all_proxy_symbols:
                    pq_prev = proxy_quotes.get(psym, {}).get("prev_close")
                    if pq_prev and pq_prev > 0:
                        proxy_prev_closes[psym] = float(pq_prev)

                # Keep only equity ETF columns for the fund calculation
                etf_cols = [c for c in closes_raw.columns if c in etf_tickers_list]
                closes_etfs = closes_raw[etf_cols] if etf_cols else closes_raw.drop(columns=["EURUSD=X"] + all_proxy_symbols, errors="ignore")

                if closes_raw.index.tz is None:
                    closes_raw.index = closes_raw.index.tz_localize(ny_tz)
                closes_etfs.index = closes_raw.index

                if fx_closes_raw is not None and fx_closes_raw.index.tz is None:
                    fx_closes_raw.index = fx_closes_raw.index.tz_localize(ny_tz)

                session_dates = [idx.astimezone(ny_tz).date() for idx in closes_raw.index]
                # Filter out weekends from sessions
                unique_sessions = sorted(list(set(d for idx, d in zip(closes_raw.index, session_dates) if d.weekday() < 5)))

                usd_fx_series = None

                if fetch_period == "1d" and unique_sessions:
                    is_weekday = (now_ny.weekday() < 5)
                    today_ny_date = now_ny.date()

                    # Include from yesterday's official US close (22:00 Madrid / 16:00 NY) up to current time
                    past_dates = sorted(list(set(idx.astimezone(madrid_tz).date() for idx in closes_raw.index if idx.astimezone(madrid_tz).date() < now_madrid.date())))
                    yesterday_madrid_date = past_dates[-1] if past_dates else None

                    today_idxs = [
                        idx for idx in closes_raw.index
                        if (yesterday_madrid_date and idx.astimezone(madrid_tz).date() == yesterday_madrid_date and idx.astimezone(madrid_tz).hour >= 22)
                        or (idx.astimezone(madrid_tz).date() == now_madrid.date())
                    ]

                    # Base reference is ALWAYS the official previous regular close (22:00 Madrid / 16:00 NY)
                    base_dict = {}
                    for t in etf_cols:
                        q_t = quotes.get(t, {})
                        ref_p = q_t.get("prev_close") or q_t.get("official_close_price") or q_t.get("regular_price")
                        if ref_p and float(ref_p) > 0:
                            base_dict[t] = float(ref_p)
                        else:
                            base_dict[t] = float(closes_etfs[t].dropna().iloc[0]) if not closes_etfs[t].dropna().empty else 1.0
                    base_s = pd.Series(base_dict)

                    if is_weekday and len(today_idxs) >= 2:
                        target_idxs = today_idxs

                        # Reconstruct intraday ETF returns
                        # During pre-market (< 09:30 NY), use 24h futures/index proxies (ES=F, NQ=F, etc.)
                        # Once US regular session opens (>= 09:30 NY) or during post-market, use the actual ETF liquid market series
                        norm_dict = {}
                        for t in etf_cols:
                            b_val = base_dict.get(t, 1.0)
                            etf_series = closes_etfs[t].loc[target_idxs] if t in closes_etfs.columns else None
                            etf_ret = ((etf_series - b_val) / b_val) * 100.0 if etf_series is not None and not etf_series.isna().all() else None

                            proxy_sym = ETF_PREMARKET_LIVE_PROXIES.get(t)
                            proxy_ret = None
                            if proxy_sym and proxy_sym in closes_raw.columns:
                                p_prev = proxy_prev_closes.get(proxy_sym)
                                p_series = closes_raw[proxy_sym].loc[target_idxs].ffill().bfill()
                                if not p_prev and not p_series.empty:
                                    p_prev = float(p_series.iloc[0])
                                if p_prev and p_prev > 0:
                                    proxy_ret = ((p_series - p_prev) / p_prev) * 100.0

                            combined_vals = []
                            for idx in target_idxs:
                                dt_ny_bar = idx.astimezone(ny_tz)
                                is_regular_or_post = (dt_ny_bar.hour * 60 + dt_ny_bar.minute >= 9 * 60 + 30)

                                val = None
                                if is_regular_or_post and etf_ret is not None and not pd.isna(etf_ret.loc[idx]):
                                    val = etf_ret.loc[idx]
                                elif proxy_ret is not None and not pd.isna(proxy_ret.loc[idx]):
                                    val = proxy_ret.loc[idx]
                                elif etf_ret is not None and not pd.isna(etf_ret.loc[idx]):
                                    val = etf_ret.loc[idx]
                                else:
                                    val = quotes.get(t, {}).get("change_pct", 0.0) or 0.0
                                combined_vals.append(val)

                            s_comb = pd.Series(combined_vals, index=target_idxs).ffill().bfill()
                            norm_dict[t] = s_comb

                        if "FIJO" in etf_tickers_list:
                            norm_dict["FIJO"] = pd.Series([0.0] * len(target_idxs), index=target_idxs)

                        norm_df = pd.DataFrame(norm_dict, index=target_idxs)

                        if fx_closes_raw is not None and not fx_closes_raw.empty:
                            target_fx = fx_closes_raw.reindex(target_idxs).ffill().bfill()
                            fx_prev = eurusd_prev or float(target_fx.iloc[0])
                            usd_fx_series = ((fx_prev / target_fx) - 1.0) * 100.0

                        weights_series = pd.Series(etf_weights)
                        weights_aligned = weights_series.reindex(norm_df.columns).fillna(0.0)
                        sim_pct = norm_df.dot(weights_aligned)

                        # Marcadores de apertura de bolsas internacionales (hora Madrid)
                        now_unix = int(now_madrid.timestamp())

                        # 1. Cierre del día anterior (22:00 Madrid de ayer) si está en el rango
                        if yesterday_madrid_date:
                            dt_yesterday_close = datetime.combine(yesterday_madrid_date, datetime.min.time().replace(hour=22)).replace(tzinfo=madrid_tz)
                            session_markers.append({
                                "time_unix": int(dt_yesterday_close.timestamp()),
                                "label": "22:00 • Cierre Ayer",
                                "type": "cierre_ayer",
                                "color": "#64748b",
                                "phase": "CLOSED",
                            })

                        # 2. Apertura Bolsa de Tokio (01:00 Madrid)
                        t_tokyo = int(now_madrid.replace(hour=1, minute=0, second=0, microsecond=0).timestamp())
                        if now_unix >= t_tokyo - 300:
                            session_markers.append({
                                "time_unix": t_tokyo,
                                "label": "01:00 • Tokio",
                                "type": "tokyo",
                                "color": "#e11d48",
                                "phase": "REGULAR",
                            })

                        # 3. Apertura Bolsas Europeas (09:00 Madrid)
                        t_europa = int(now_madrid.replace(hour=9, minute=0, second=0, microsecond=0).timestamp())
                        if now_unix >= t_europa - 300:
                            session_markers.append({
                                "time_unix": t_europa,
                                "label": "09:00 • Europa",
                                "type": "europa",
                                "color": "#2563eb",
                                "phase": "REGULAR",
                            })

                        # 4. Pre-market Wall Street (10:00 Madrid / 04:00 NY)
                        t_pre = int(now_madrid.replace(hour=10, minute=0, second=0, microsecond=0).timestamp())
                        if now_unix >= t_pre - 300:
                            session_markers.append({
                                "time_unix": t_pre,
                                "label": "10:00 • Pre-market",
                                "type": "pre_market",
                                "color": "#6366f1",
                                "phase": "PRE",
                            })

                        # 5. Apertura Regular Wall Street (09:30 NY convertido a hora Madrid exacta)
                        dt_today_ny_open = datetime.combine(today_ny_date, datetime.min.time().replace(hour=9, minute=30)).replace(tzinfo=ny_tz)
                        dt_mad_open = dt_today_ny_open.astimezone(madrid_tz)
                        t_ny = int(dt_mad_open.timestamp())
                        if now_unix >= t_ny - 300:
                            session_markers.append({
                                "time_unix": t_ny,
                                "label": f"{dt_mad_open.strftime('%H:%M')} • Wall Street",
                                "type": "regular_open",
                                "color": "#10b981",
                                "phase": "REGULAR",
                            })

                        # 6. Cierre / After-Hours Wall Street (16:00 NY convertido a hora Madrid exacta)
                        dt_today_ny_close = datetime.combine(today_ny_date, datetime.min.time().replace(hour=16, minute=0)).replace(tzinfo=ny_tz)
                        dt_mad_close = dt_today_ny_close.astimezone(madrid_tz)
                        t_post = int(dt_mad_close.timestamp())
                        if now_unix >= t_post - 300:
                            session_markers.append({
                                "time_unix": t_post,
                                "label": f"{dt_mad_close.strftime('%H:%M')} • After-Hours",
                                "type": "post_market",
                                "color": "#f59e0b",
                                "phase": "POST",
                            })

                    else:
                        # Display the LAST COMPLETED REGULAR SESSION (e.g. Friday) from 09:30 to 20:00 NY
                        last_session = unique_sessions[-1]
                        target_idxs = [
                            idx for idx, d in zip(closes_raw.index, session_dates)
                            if d == last_session and (9 * 60 + 30 <= (idx.astimezone(ny_tz).hour * 60 + idx.astimezone(ny_tz).minute) <= 20 * 60)
                        ]
                        if not target_idxs:
                            target_idxs = [idx for idx, d in zip(closes_raw.index, session_dates) if d == last_session]

                        target_closes = closes_etfs.loc[target_idxs].ffill().bfill()
                        # Base is previous close before that session
                        prev_base_dict = {}
                        for t in etf_cols:
                            pc = quotes.get(t, {}).get("prev_close")
                            prev_base_dict[t] = float(pc) if (pc and pc > 0) else float(target_closes[t].iloc[0])
                        prev_base_s = pd.Series(prev_base_dict)
                        norm_df = (target_closes - prev_base_s) / prev_base_s * 100.0
                        if "FIJO" in etf_tickers_list:
                            norm_df["FIJO"] = 0.0

                        if fx_closes_raw is not None and not fx_closes_raw.empty:
                            target_fx = fx_closes_raw.reindex(target_idxs).ffill().bfill()
                            fx_prev = eurusd_prev or float(target_fx.iloc[0])
                            usd_fx_series = ((fx_prev / target_fx) - 1.0) * 100.0

                        weights_series = pd.Series(etf_weights)
                        weights_aligned = weights_series.reindex(norm_df.columns).fillna(0.0)
                        sim_pct = norm_df.dot(weights_aligned)

                        # Session markers for that regular session (converted accurately to Madrid time)
                        if target_idxs:
                            dt_sess_open_ny = datetime.combine(last_session, datetime.min.time().replace(hour=9, minute=30)).replace(tzinfo=ny_tz)
                            dt_sess_close_ny = datetime.combine(last_session, datetime.min.time().replace(hour=16, minute=0)).replace(tzinfo=ny_tz)
                            dt_sess_open_mad = dt_sess_open_ny.astimezone(madrid_tz)
                            dt_sess_close_mad = dt_sess_close_ny.astimezone(madrid_tz)
                            m_open = int(dt_sess_open_mad.timestamp())
                            m_close = int(dt_sess_close_mad.timestamp())
                            session_markers.append({
                                "time_unix": m_open,
                                "label": f"{dt_sess_open_mad.strftime('%H:%M')} • Apertura Regular",
                                "type": "regular_open",
                                "color": "#10b981",
                                "phase": "REGULAR",
                            })
                            session_markers.append({
                                "time_unix": m_close,
                                "label": f"{dt_sess_close_mad.strftime('%H:%M')} • Post-Market",
                                "type": "post_market",
                                "color": "#f59e0b",
                                "phase": "POST",
                            })

                else:
                    # Multi-day period (5d, 1mo): continuous cumulative return from start of period
                    closes_clean = closes_etfs.ffill().bfill()
                    base_s = closes_clean.iloc[0]
                    norm_df = (closes_clean - base_s) / base_s * 100.0
                    if "FIJO" in etf_tickers_list:
                        norm_df["FIJO"] = 0.0
                    if fx_closes_raw is not None and not fx_closes_raw.empty:
                        fx_b = fx_closes_raw.dropna().iloc[0] if not fx_closes_raw.dropna().empty else 1.0
                        usd_fx_series = ((fx_b / fx_closes_raw.reindex(closes_clean.index).ffill().bfill()) - 1.0) * 100.0
                    weights_series = pd.Series(etf_weights)
                    weights_aligned = weights_series.reindex(norm_df.columns).fillna(0.0)
                    sim_pct = norm_df.dot(weights_aligned)

                for pt_idx, (idx, val) in enumerate(sim_pct.items()):
                    dt = idx.to_pydatetime()
                    dt_madrid = dt.astimezone(madrid_tz) if dt.tzinfo is not None else dt
                    dt_ny = dt.astimezone(ny_tz) if dt.tzinfo is not None else dt
                    ny_d = dt_ny.date()

                    # Determine market phase in NY
                    mins_ny = dt_ny.hour * 60 + dt_ny.minute
                    if mins_ny < 9 * 60 + 30:
                        phase = "PRE"
                    elif mins_ny < 16 * 60:
                        phase = "REGULAR"
                    else:
                        phase = "POST"

                    t_unix = int(dt_madrid.timestamp())

                    if fetch_period == "1d":
                        lbl = dt_madrid.strftime("%H:%M")
                    elif fetch_period == "5d":
                        lbl = dt_madrid.strftime("%d %b %H:%M")
                    else:
                        lbl = dt_madrid.strftime("%d %b")

                    pct_val = round(float(val), 2)
                    usd_pt_chg = round(float(usd_fx_series.iloc[pt_idx]), 2) if (usd_fx_series is not None and pt_idx < len(usd_fx_series)) else usd_strength_pct
                    fx_point_contrib = round(usd_pt_chg * portfolio_usd_exposure, 2)
                    eur_pct_val = round(pct_val + fx_point_contrib, 2)

                    chart_points.append({
                        "time": dt_madrid.isoformat(),
                        "time_unix": t_unix,
                        "label": lbl,
                        "time_ny": dt_ny.strftime("%H:%M") if dt_ny.tzinfo else lbl,
                        "date": dt_madrid.strftime("%Y-%m-%d"),
                        "session_date": ny_d.isoformat(),
                        "phase": phase,
                        "simulated_pct": pct_val,
                        "simulated_amount": round(total_val * (pct_val / 100.0), 2),
                        "simulated_eur_pct": eur_pct_val,
                        "simulated_eur_amount": round(total_val * (eur_pct_val / 100.0), 2),
                        "usd_strength_pct": usd_pt_chg,
                    })
    except Exception as e:
        logger.warning(f"Error fetching ETF history download: {e}")

    # Sincronizar el último punto en tiempo real con la estimación viva de summary
    # Para period == '1d', chart_points y summary DEBEN ser 100% idénticos y sin picos artificiales.
    if chart_points and fetch_period == "1d":
        last_pt = chart_points[-1]
        now_unix = int(now_madrid.timestamp())
        is_today_live = (now_ny.weekday() < 5) and (last_pt.get("session_date") == now_ny.date().isoformat())

        if is_today_live:
            # Durante una sesión activa de hoy (lunes a viernes), mantener coherencia perfecta
            effective_sim_pct = simulated_daily_pct
            effective_eur_pct = simulated_eur_pct

            if now_unix - last_pt["time_unix"] >= 120:
                chart_points.append({
                    "time": now_madrid.isoformat(),
                    "time_unix": now_unix,
                    "label": now_madrid.strftime("%H:%M"),
                    "time_ny": now_ny.strftime("%H:%M"),
                    "date": now_madrid.strftime("%Y-%m-%d"),
                    "session_date": now_ny.date().isoformat(),
                    "phase": "PRE" if (now_ny.hour * 60 + now_ny.minute < 9 * 60 + 30) else "REGULAR" if (now_ny.hour * 60 + now_ny.minute < 16 * 60) else "POST",
                    "simulated_pct": effective_sim_pct,
                    "simulated_amount": simulated_daily_amount,
                    "simulated_eur_pct": effective_eur_pct,
                    "simulated_eur_amount": simulated_eur_amount,
                    "usd_strength_pct": usd_strength_pct,
                })
            else:
                last_pt["simulated_pct"] = effective_sim_pct
                last_pt["simulated_amount"] = simulated_daily_amount
                last_pt["simulated_eur_pct"] = effective_eur_pct
                last_pt["simulated_eur_amount"] = simulated_eur_amount
                last_pt["usd_strength_pct"] = usd_strength_pct
        else:
            # Cuando el mercado está CERRADO o en fin de semana, el summary DEBE reflejar exactamente
            # el cierre final de la serie histórica (chart_points[-1]), evitando cualquier salto o pico
            simulated_daily_pct = last_pt["simulated_pct"]
            simulated_daily_amount = last_pt["simulated_amount"]
            simulated_eur_pct = last_pt["simulated_eur_pct"]
            simulated_eur_amount = last_pt["simulated_eur_amount"]

    # ETFs summary list
    etfs_summary = []
    for t in etf_tickers_list:
        q = quotes.get(t, {})
        resolved_name = q.get("name")
        if not resolved_name or resolved_name == t:
            for p in PORTFOLIO_ETF_PROXIES.values():
                if p.get("ticker") == t:
                    resolved_name = p.get("name")
                    break
        etfs_summary.append({
            "ticker": t,
            "name": resolved_name or t,
            "weight": round(etf_weights.get(t, 0.0) * 100, 2),
            "price": q.get("price"),
            "regular_price": q.get("regular_price"),
            "pre_market_price": q.get("pre_market_price"),
            "post_market_price": q.get("post_market_price"),
            "change_pct": 0.0 if t == "FIJO" else q.get("change_pct"),
            "official_close_pct": 0.0 if t == "FIJO" else q.get("official_close_pct"),
            "official_close_price": q.get("official_close_price"),
            "is_indicative": False if t == "FIJO" else q.get("is_indicative", False),
            "proxy_used": None if t == "FIJO" else q.get("proxy_used"),
            "currency": "EUR" if t == "FIJO" else q.get("currency", "USD"),
        })

    # Session dates & human-readable labels: usar la fecha de sesión bursátil real de Wall Street
    latest_date_str = chart_points[-1].get("session_date") if (chart_points and "session_date" in chart_points[-1]) else (chart_points[-1]["date"] if chart_points else now_madrid.strftime("%Y-%m-%d"))
    is_session_today = (latest_date_str == now_ny.date().isoformat()) and (now_ny.weekday() < 5)
    try:
        ld = datetime.strptime(latest_date_str, "%Y-%m-%d")
        session_display = f"{DIAS_ES[ld.weekday()]}, {ld.day} {MESES_ES[ld.month]}."
    except Exception:
        session_display = latest_date_str

    # Determine if pre-market or extended hours
    mins_ny_now = now_ny.hour * 60 + now_ny.minute
    is_pre_market = (now_ny.weekday() < 5) and (mins_ny_now < 9 * 60 + 30)

    return _sanitize_for_json({
        "summary": {
            "total_value": round(total_val, 2),
            # Live simulation values (active futures / pre-market projection)
            "simulated_daily_pct": simulated_daily_pct,
            "simulated_daily_amount": simulated_daily_amount,
            "simulated_eur_pct": simulated_eur_pct,
            "simulated_eur_amount": simulated_eur_amount,
            # Official previous regular session close values (Investing.com style)
            "official_close_pct": official_close_pct,
            "official_close_amount": official_close_amount,
            "official_close_eur_pct": official_close_eur_pct,
            "official_close_eur_amount": official_close_eur_amount,
            "official_session_date": (unique_sessions[-2] if len(unique_sessions) > 1 and is_session_today else (unique_sessions[-1] if unique_sessions else now_ny.date())).isoformat() if unique_sessions else latest_date_str,
            "official_session_display": session_display if not is_session_today else "Cierre Anterior",
            "is_pre_market": is_pre_market,
            "pre_market_pct": simulated_daily_pct,
            "pre_market_amount": simulated_daily_amount,
            "pre_market_eur_pct": simulated_eur_pct,
            "pre_market_eur_amount": simulated_eur_amount,
            "pre_market_time": now_madrid.strftime("%H:%M:%S"),
            "market_state": urth_state,
            "as_of": _now_iso(),
            "session_date": latest_date_str,
            "session_display": session_display,
            "is_session_today": is_session_today,
            "timezone": "Europe/Madrid",
            "period": period,
            "has_extended_hours": True,
            "fx_info": {
                "eur_usd_rate": round(float(eurusd_rate), 4),
                "eur_usd_change_pct": round(float(eurusd_chg_pct), 2),
                "usd_strength_pct": usd_strength_pct,
                "portfolio_usd_exposure_pct": round(portfolio_usd_exposure * 100, 1),
                "fx_contribution_pct": fx_contribution_pct,
                "simulated_eur_pct": simulated_eur_pct,
                "simulated_eur_amount": simulated_eur_amount,
                "simulated_usd_pct": simulated_daily_pct,
                "simulated_usd_amount": simulated_daily_amount,
            },
        },
        "holdings": sorted(holdings, key=lambda x: x["fund_value"], reverse=True),
        "etfs_summary": sorted(etfs_summary, key=lambda x: x["weight"], reverse=True),
        "chart_points": chart_points,
        "session_markers": session_markers,
        "cache_timestamp": _now_iso(),
    })


async def _refresh_simulated_portfolio_in_background(cache_key: str, period: str, active: dict, navs: dict, asset_meta: dict):
    bg_key = f"sim_{cache_key}"
    if bg_key in _refreshing_keys:
        return
    _refreshing_keys.add(bg_key)
    try:
        data = await asyncio.to_thread(_fetch_simulated_portfolio_sync, period, active, navs, asset_meta)
        _sim_portfolio_cache[cache_key] = {"data": data, "ts": time.time()}
    except Exception as e:
        logger.debug(f"Background simulated portfolio refresh error: {e}")
    finally:
        _refreshing_keys.discard(bg_key)


@router.get("/simulated-portfolio")
async def get_simulated_portfolio(
    period: str = "1d",
    user_id: Optional[str] = "asier",
    broker: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """
    Simulated real-time fund portfolio performance based on liquid ETF equivalents
    (URTH, ACWI, XLK, COWZ, EEM, EWJ, FEZ, EFV) with intraday historical trajectory.
    """
    cache_key = f"{user_id}:{period}:{broker or 'all'}"
    now = time.time()
    if cache_key in _sim_portfolio_cache:
        entry = _sim_portfolio_cache[cache_key]
        if now - entry["ts"] < SIM_PORTFOLIO_CACHE_TTL:
            return entry["data"]

    target_user = user_id if user_id and user_id != "demo" else "asier"
    txs = _get_all_transactions(db, user_id=target_user)
    if not txs:
        txs = _get_all_transactions(db, user_id="asier")
    if broker and broker != "all":
        b_clean = broker.lower().replace("-", "").replace("_", "")
        if b_clean in ("traderep", "trade", "tr"):
            b_clean = "traderepublic"
        txs = [t for t in txs if t.get("broker", "").lower().replace("-", "").replace("_", "") == b_clean]
    positions = calculate_positions(txs)
    active = {k: v for k, v in positions.items() if v.get("shares", 0) > 0.0001 and not k.startswith("TR_")}

    from app.models import Asset
    from app.services.price_service import _price_cache as _svc_price_cache
    all_assets = {a.isin: a for a in db.query(Asset).all()}
    navs = {}
    asset_meta = {}
    for isin in active.keys():
        mem_cp = _svc_price_cache.get(isin)
        if mem_cp and mem_cp.get("price") and mem_cp["price"] > 0:
            navs[isin] = mem_cp["price"]
        else:
            cp = db.query(PriceCache).filter(PriceCache.isin == isin).order_by(PriceCache.date.desc()).first()
            navs[isin] = cp.price if cp and cp.price and cp.price > 0 else active[isin].get("avg_cost", 0)
        pos_txs = [t for t in txs if t["isin"] == isin]
        pos_broker = pos_txs[-1].get("broker", "myinvestor") if pos_txs else "myinvestor"
        asset_obj = all_assets.get(isin)
        asset_meta[isin] = {
            "name": asset_obj.name if asset_obj else isin,
            "broker": pos_broker,
        }

    # Stale-While-Revalidate: if we have stale data and _etf_intraday_cache is also expired, return stale immediately & refresh in background
    if cache_key in _sim_portfolio_cache and not (_etf_intraday_cache.get(period) and (now - _etf_intraday_cache[period]["ts"] < 45)):
        asyncio.create_task(_refresh_simulated_portfolio_in_background(cache_key, period, active, navs, asset_meta))
        return _sim_portfolio_cache[cache_key]["data"]

    data = await asyncio.to_thread(_fetch_simulated_portfolio_sync, period, active, navs, asset_meta)
    _sim_portfolio_cache[cache_key] = {"data": data, "ts": now}
    return data


# ── S&P 500 Real-Time Chart Endpoint ──────────────────────────────────────────
_sp500_chart_cache: dict = {}
SP500_CHART_CACHE_TTL = 30  # 30 seconds for responsive live feel
_sp500_ath_cache: dict = {"price": None, "date": None, "ts": 0.0}
SP500_ATH_CACHE_TTL = 6 * 3600  # 6 hours


def _get_sp500_ath_sync(current_price: float, day_high: float) -> tuple[float, str | None]:
    """Return cached 5-year / all-time high of S&P 500 (^GSPC) and its date."""
    now = time.time()
    ath_p = _sp500_ath_cache.get("price")
    ath_d = _sp500_ath_cache.get("date")
    if not ath_p or (now - _sp500_ath_cache.get("ts", 0.0)) > SP500_ATH_CACHE_TTL:
        try:
            import yfinance as yf
            hist = yf.Ticker("^GSPC").history(period="5y", auto_adjust=False)
            if not hist.empty and "High" in hist.columns:
                high_s = hist["High"].dropna()
                if not high_s.empty:
                    idx_max = high_s.idxmax()
                    ath_p = round(float(high_s.loc[idx_max]), 2)
                    ath_d = str(idx_max.date())
                    _sp500_ath_cache["price"] = ath_p
                    _sp500_ath_cache["date"] = ath_d
                    _sp500_ath_cache["ts"] = now
        except Exception as e:
            logger.warning(f"Error fetching S&P 500 ATH: {e}")

    live_max = max(current_price or 0.0, day_high or 0.0)
    if not ath_p or live_max > ath_p:
        ath_p = round(live_max, 2)
        ath_d = datetime.now().strftime("%Y-%m-%d")
    return ath_p, ath_d


def _fetch_sp500_chart_sync(period: str = "1d") -> dict:
    import yfinance as yf
    import pandas as pd
    from zoneinfo import ZoneInfo
    from datetime import datetime

    madrid_tz = ZoneInfo("Europe/Madrid")
    ny_tz = ZoneInfo("America/New_York")
    now_madrid = datetime.now(madrid_tz)
    now_ny = datetime.now(ny_tz)

    valid_periods = {"1d", "5d", "1mo"}
    p = period if period in valid_periods else "1d"

    q_gspc = _fetch_yahoo_chart_quote("^GSPC") or {}
    q_es = _fetch_yahoo_chart_quote("ES=F") or {}

    reg_p = _clean_float(q_gspc.get("regular_price") or q_gspc.get("price")) or 6900.0
    prev_c = _clean_float(q_gspc.get("prev_close")) or reg_p
    m_state = get_market_session_for_ticker("^GSPC")

    is_pre = m_state in ("PRE", "FUTURES", "POST")

    # Outside regular NYSE cash session (FUTURES / PRE / POST), baseline is the last completed cash close (reg_p),
    # and live price is projected via ES=F futures using the exact same formula as /api/market/indices.
    ref_c = reg_p if is_pre else (prev_c if (prev_c and prev_c > 0) else reg_p)

    es_prev = _clean_float(q_es.get("prev_close")) or 6935.0
    es_cur = _clean_float(q_es.get("price") or q_es.get("regular_price")) or es_prev
    es_pct = round((es_cur - es_prev) / es_prev * 100.0, 2) if (es_prev and es_prev > 0) else 0.0

    live_p = round(ref_c * (1.0 + es_pct / 100.0), 2) if is_pre else reg_p
    cur_p = live_p or reg_p
    chg_pts = round(cur_p - ref_c, 2)
    chg_pct = es_pct if is_pre else round((cur_p - ref_c) / ref_c * 100.0, 2)

    interval = "5m" if p == "1d" else "15m" if p == "5d" else "1h"
    dl_period = "5d" if p == "1d" else p
    prepost = (p == "1d")

    tickers = ["^GSPC", "ES=F", "SPY", "CSPX.L", "1655.T"] if p == "1d" else ["^GSPC"]
    df = yf.download(tickers, period=dl_period, interval=interval, prepost=prepost, progress=False)
    closes = df["Close"] if "Close" in df else df
    if closes.index.tz is None:
        closes.index = closes.index.tz_localize(ny_tz)

    points = []
    session_markers = []

    if p == "1d":
        gspc_s = closes["^GSPC"] if (isinstance(closes, pd.DataFrame) and "^GSPC" in closes) else None
        es_s = closes["ES=F"] if (isinstance(closes, pd.DataFrame) and "ES=F" in closes) else None
        spy_s = closes["SPY"] if (isinstance(closes, pd.DataFrame) and "SPY" in closes) else None
        cspx_s = closes["CSPX.L"] if (isinstance(closes, pd.DataFrame) and "CSPX.L" in closes) else None
        tky_s = closes["1655.T"] if (isinstance(closes, pd.DataFrame) and "1655.T" in closes) else None

        now_ny_d = now_ny.date()
        is_weekday = (now_madrid.weekday() < 5)

        # Match /simulated-portfolio exact 1D timeline: from yesterday's 22:00 Madrid (US close) up to now
        past_dates = sorted(list(set(
            idx.astimezone(madrid_tz).date()
            for idx in closes.index
            if idx.astimezone(madrid_tz).date() < now_madrid.date()
        )))
        yesterday_madrid_date = past_dates[-1] if past_dates else (now_madrid.date() - pd.Timedelta(days=1))

        today_idxs = [
            idx for idx in closes.index
            if (
                yesterday_madrid_date
                and idx.astimezone(madrid_tz).date() == yesterday_madrid_date
                and idx.astimezone(madrid_tz).hour >= 22
            )
            or (idx.astimezone(madrid_tz).date() == now_madrid.date())
        ]

        is_active_today = is_weekday and (len(today_idxs) >= 2 or is_pre)

        if is_active_today and today_idxs:
            es_raw_in_win = es_s.loc[today_idxs].dropna() if es_s is not None else pd.Series(dtype=float)
            has_live_es_bars = not es_raw_in_win.empty

            # Anchor ES=F at yesterday's 22:00 Madrid close so overnight projection starts cleanly at ref_c
            es_anchor = _clean_float(q_es.get("prev_close"))
            if has_live_es_bars:
                if not es_anchor or es_anchor <= 0:
                    es_anchor = float(es_raw_in_win.iloc[0])
                elif yesterday_madrid_date:
                    y_close_bars = es_raw_in_win[es_raw_in_win.index.map(
                        lambda x: x.astimezone(madrid_tz).date() == yesterday_madrid_date and x.astimezone(madrid_tz).hour == 22
                    )]
                    if not y_close_bars.empty:
                        es_anchor = float(y_close_bars.iloc[0])
            if not es_anchor or es_anchor <= 0:
                es_anchor = 1.0

            es_ffill = es_s.loc[today_idxs].ffill().bfill() if (es_s is not None and has_live_es_bars) else None
            gspc_win = gspc_s.loc[today_idxs] if gspc_s is not None else None

            # Build fallback international S&P 500 intraday series (Tokyo 1655.T + London CSPX.L + US SPY)
            # for post-holiday sessions where Yahoo's ES=F bar table has not rolled over yet
            intl_proj: dict = {}
            if not has_live_es_bars:
                rel_moves = []
                last_rel = 0.0
                tky_win = tky_s.loc[today_idxs].dropna() if tky_s is not None else pd.Series(dtype=float)
                tky_base = float(tky_win.iloc[0]) if not tky_win.empty else None
                cspx_win = cspx_s.loc[today_idxs].dropna() if cspx_s is not None else pd.Series(dtype=float)
                cspx_base = float(cspx_win.iloc[0]) if not cspx_win.empty else None
                spy_win = spy_s.loc[today_idxs].dropna() if spy_s is not None else pd.Series(dtype=float)
                spy_base = float(spy_win.iloc[0]) if not spy_win.empty else None

                tky_end_rel = ((float(tky_win.iloc[-1]) - tky_base) / tky_base) if (tky_base and tky_base > 0) else 0.0

                for idx in today_idxs:
                    if spy_base and spy_base > 0 and idx in spy_win.index:
                        last_rel = (float(spy_win.loc[idx]) - spy_base) / spy_base
                    elif cspx_base and cspx_base > 0 and idx in cspx_win.index:
                        last_rel = tky_end_rel + (float(cspx_win.loc[idx]) - cspx_base) / cspx_base
                    elif tky_base and tky_base > 0 and idx in tky_win.index:
                        last_rel = (float(tky_win.loc[idx]) - tky_base) / tky_base
                    rel_moves.append(last_rel)

                # Anchor start atyesterday 22:00 = ref_c and end at cur_p (ES=F live quote) while preserving real intraday swings
                n_bars = len(today_idxs)
                end_rel = rel_moves[-1] if rel_moves else 0.0
                target_mv = (cur_p - ref_c) / ref_c if (ref_c and ref_c > 0) else 0.0
                for i, idx in enumerate(today_idxs):
                    frac = i / max(1, n_bars - 1)
                    # Blend linear drift + actual intraday ETF deviations around the trend
                    dev = (rel_moves[i] - (end_rel * frac)) if rel_moves else 0.0
                    mv = (target_mv * frac) + dev
                    intl_proj[idx] = round(ref_c * (1.0 + mv), 2)

                # Prepend 22:00 yesterday close anchor point if today_idxs starts at 01:00 Tokyo
                if yesterday_madrid_date:
                    dt_y_close = datetime.combine(
                        yesterday_madrid_date, datetime.min.time().replace(hour=22)
                    ).replace(tzinfo=madrid_tz)
                    y_unix = int(dt_y_close.timestamp())
                    first_unix = int(today_idxs[0].timestamp())
                    if first_unix > y_unix + 300:
                        dt_y_ny = dt_y_close.astimezone(ny_tz)
                        points.append({
                            "time": dt_y_close.isoformat(),
                            "time_unix": y_unix,
                            "label": dt_y_close.strftime("%H:%M"),
                            "time_ny": dt_y_ny.strftime("%H:%M"),
                            "date": dt_y_close.strftime("%Y-%m-%d"),
                            "phase": "POST",
                            "price": round(ref_c, 2),
                            "change_pct": 0.0,
                            "change_pts": 0.0,
                        })

            for idx in today_idxs:
                dt_m = idx.astimezone(madrid_tz)
                dt_n = idx.astimezone(ny_tz)
                mins_ny = dt_n.hour * 60 + dt_n.minute
                is_today_ny = (dt_n.date() == now_ny_d)
                is_regular_bar = is_today_ny and (9 * 60 + 30 <= mins_ny < 16 * 60)
                is_post_bar = is_today_ny and (mins_ny >= 16 * 60)
                is_pre_bar = is_today_ny and (4 * 60 <= mins_ny < 9 * 60 + 30)

                p_val = None
                if is_regular_bar and gspc_win is not None and not pd.isna(gspc_win.loc[idx]):
                    p_val = round(float(gspc_win.loc[idx]), 2)
                elif es_ffill is not None and not pd.isna(es_ffill.loc[idx]):
                    ep_val = float(es_ffill.loc[idx])
                    es_mv = (ep_val - es_anchor) / es_anchor
                    p_val = round(ref_c * (1.0 + es_mv), 2)
                elif idx in intl_proj:
                    p_val = intl_proj[idx]
                elif gspc_win is not None and not pd.isna(gspc_win.loc[idx]):
                    p_val = round(float(gspc_win.loc[idx]), 2)

                if p_val is None or p_val <= 0:
                    continue

                pt_chg_pts = round(p_val - ref_c, 2)
                pt_chg_pct = round((p_val - ref_c) / ref_c * 100.0, 2)
                phase = (
                    "REGULAR" if is_regular_bar
                    else "POST" if is_post_bar
                    else "PRE" if is_pre_bar
                    else "FUTURES"
                )
                points.append({
                    "time": dt_m.isoformat(),
                    "time_unix": int(idx.timestamp()),
                    "label": dt_m.strftime("%H:%M"),
                    "time_ny": dt_n.strftime("%H:%M"),
                    "date": dt_m.strftime("%Y-%m-%d"),
                    "phase": phase,
                    "price": p_val,
                    "change_pct": pt_chg_pct,
                    "change_pts": pt_chg_pts,
                })

            # Always ensure the latest point reflects the exact live futures / index price (cur_p)
            now_unix = int(now_madrid.timestamp())
            live_phase = m_state if m_state in ("REGULAR", "PRE", "POST", "FUTURES") else ("PRE" if is_pre else "REGULAR")
            if not points or (now_unix - points[-1]["time_unix"] >= 60):
                points.append({
                    "time": now_madrid.isoformat(),
                    "time_unix": now_unix,
                    "label": now_madrid.strftime("%H:%M"),
                    "time_ny": now_ny.strftime("%H:%M"),
                    "date": now_madrid.strftime("%Y-%m-%d"),
                    "phase": live_phase,
                    "price": cur_p,
                    "change_pct": chg_pct,
                    "change_pts": chg_pts,
                })
            else:
                points[-1]["price"] = cur_p
                points[-1]["change_pct"] = chg_pct
                points[-1]["change_pts"] = chg_pts
                points[-1]["phase"] = live_phase

            # Identical 6 international session markers as /simulated-portfolio (Madrid time)
            if yesterday_madrid_date:
                dt_yesterday_close = datetime.combine(
                    yesterday_madrid_date, datetime.min.time().replace(hour=22)
                ).replace(tzinfo=madrid_tz)
                session_markers.append({
                    "time_unix": int(dt_yesterday_close.timestamp()),
                    "label": "22:00 • Cierre Ayer",
                    "type": "cierre_ayer",
                    "color": "#64748b",
                    "phase": "CLOSED",
                })

            t_tokyo = int(now_madrid.replace(hour=1, minute=0, second=0, microsecond=0).timestamp())
            if now_unix >= t_tokyo - 300:
                session_markers.append({
                    "time_unix": t_tokyo,
                    "label": "01:00 • Tokio",
                    "type": "tokyo",
                    "color": "#e11d48",
                    "phase": "REGULAR",
                })

            t_europa = int(now_madrid.replace(hour=9, minute=0, second=0, microsecond=0).timestamp())
            if now_unix >= t_europa - 300:
                session_markers.append({
                    "time_unix": t_europa,
                    "label": "09:00 • Europa",
                    "type": "europa",
                    "color": "#2563eb",
                    "phase": "REGULAR",
                })

            t_pre = int(now_madrid.replace(hour=10, minute=0, second=0, microsecond=0).timestamp())
            if now_unix >= t_pre - 300:
                session_markers.append({
                    "time_unix": t_pre,
                    "label": "10:00 • Pre-market",
                    "type": "pre_market",
                    "color": "#6366f1",
                    "phase": "PRE",
                })

            dt_today_ny_open = datetime.combine(
                now_ny_d, datetime.min.time().replace(hour=9, minute=30)
            ).replace(tzinfo=ny_tz)
            dt_mad_open = dt_today_ny_open.astimezone(madrid_tz)
            t_ny = int(dt_mad_open.timestamp())
            if now_unix >= t_ny - 300:
                session_markers.append({
                    "time_unix": t_ny,
                    "label": f"{dt_mad_open.strftime('%H:%M')} • Wall Street",
                    "type": "regular_open",
                    "color": "#10b981",
                    "phase": "REGULAR",
                })

            dt_today_ny_close = datetime.combine(
                now_ny_d, datetime.min.time().replace(hour=16, minute=0)
            ).replace(tzinfo=ny_tz)
            dt_mad_close = dt_today_ny_close.astimezone(madrid_tz)
            t_post = int(dt_mad_close.timestamp())
            if now_unix >= t_post - 300:
                session_markers.append({
                    "time_unix": t_post,
                    "label": f"{dt_mad_close.strftime('%H:%M')} • After-Hours",
                    "type": "post_market",
                    "color": "#f59e0b",
                    "phase": "POST",
                })
        else:
            # Weekend or closed: display last completed regular session (e.g. Friday)
            if gspc_s is not None:
                g_clean = gspc_s.dropna()
                dates = sorted(list(set(idx.astimezone(ny_tz).date() for idx in g_clean.index)))
                last_date = dates[-1] if dates else None
                if last_date:
                    sub = g_clean[g_clean.index.map(lambda x: x.astimezone(ny_tz).date() == last_date)]
                    for dt, pt_val in sub.items():
                        dt_m = dt.astimezone(madrid_tz)
                        dt_n = dt.astimezone(ny_tz)
                        p_val = round(float(pt_val), 2)
                        pt_chg_pts = round(p_val - ref_c, 2)
                        pt_chg_pct = round((p_val - ref_c) / ref_c * 100.0, 2)
                        points.append({
                            "time": dt_m.isoformat(),
                            "time_unix": int(dt.timestamp()),
                            "label": dt_m.strftime("%H:%M"),
                            "time_ny": dt_n.strftime("%H:%M"),
                            "date": dt_m.strftime("%Y-%m-%d"),
                            "phase": "REGULAR",
                            "price": p_val,
                            "change_pct": pt_chg_pct,
                            "change_pts": pt_chg_pts,
                        })

                    if not sub.empty:
                        last_dt = sub.index[-1]
                        session_markers.append({
                            "time_unix": int(last_dt.timestamp()),
                            "label": "22:00 • Cierre Oficial",
                            "type": "cierre_ayer",
                            "color": "#64748b",
                            "phase": "CLOSED",
                        })
    else:
        gspc_s = closes["^GSPC"] if (isinstance(closes, pd.DataFrame) and "^GSPC" in closes) else (closes if isinstance(closes, pd.Series) else closes.iloc[:,0])
        g_clean = gspc_s.dropna()
        base_p = float(g_clean.iloc[0]) if not g_clean.empty else ref_c
        for dt, p_val in g_clean.items():
            dt_m = dt.astimezone(madrid_tz)
            dt_n = dt.astimezone(ny_tz)
            val = round(float(p_val), 2)
            pt_chg_pts = round(val - base_p, 2)
            pt_chg_pct = round((val - base_p) / base_p * 100.0, 2)
            lbl = dt_m.strftime("%d %b, %H:%M") if p == "5d" else dt_m.strftime("%d %b")
            points.append({
                "time": dt_m.isoformat(),
                "time_unix": int(dt.timestamp()),
                "label": lbl,
                "time_ny": dt_n.strftime("%H:%M"),
                "date": dt_m.strftime("%Y-%m-%d"),
                "phase": "REGULAR",
                "price": val,
                "change_pct": pt_chg_pct,
                "change_pts": pt_chg_pts,
            })

    seen_times = set()
    dedup_points = []
    for pt in points:
        if pt["time_unix"] not in seen_times:
            seen_times.add(pt["time_unix"])
            dedup_points.append(pt)
    dedup_points.sort(key=lambda x: x["time_unix"])

    summary_prices = [pt["price"] for pt in dedup_points] if dedup_points else [cur_p]
    day_hi = max(summary_prices) if is_pre else (_clean_float(q_gspc.get("day_high")) or max(summary_prices))
    day_lo = min(summary_prices) if is_pre else (_clean_float(q_gspc.get("day_low")) or min(summary_prices))
    ath_p, ath_d = _get_sp500_ath_sync(cur_p, day_hi)
    dd_ath_pct = round(((cur_p - ath_p) / ath_p) * 100.0, 2) if ath_p and ath_p > 0 else 0.0
    if dd_ath_pct > 0:
        dd_ath_pct = 0.0

    summary = {
        "ticker": "^GSPC",
        "name": "S&P 500 (Wall Street)",
        "price": cur_p,
        "official_close_price": ref_c,
        "change": chg_pts,
        "change_pct": chg_pct,
        "market_state": m_state,
        "is_pre_market": is_pre,
        "day_high": round(day_hi, 2),
        "day_low": round(day_lo, 2),
        "prev_close": ref_c,
        "ath_price": ath_p,
        "ath_date": ath_d,
        "drawdown_from_ath_pct": dd_ath_pct,
        "period": p,
        "as_of": now_madrid.isoformat(),
    }

    return _sanitize_for_json({
        "summary": summary,
        "chart_points": dedup_points,
        "session_markers": session_markers,
    })


@router.get("/sp500-chart")
async def get_sp500_chart(period: str = "1d"):
    """Real-time S&P 500 chart data with pre-market futures bridge and TradingView-aligned points."""
    valid_periods = {"1d", "5d", "1mo"}
    p = period if period in valid_periods else "1d"
    now = time.time()
    if p in _sp500_chart_cache:
        entry = _sp500_chart_cache[p]
        if now - entry["ts"] < SP500_CHART_CACHE_TTL:
            return entry["data"]

    data = await asyncio.to_thread(_fetch_sp500_chart_sync, p)
    _sp500_chart_cache[p] = {"data": data, "ts": now}
    return data




# ── Curated stock universe with metadata ───────────────────────────────────────


# ── Sector Evolution & Rotation History (SPDR Sector ETFs) ─────────────────────
SECTOR_ETFS = [
    {"key": "tecnologia",   "sector": "Tecnología",          "ticker": "XLK", "color": "#3b82f6"},
    {"key": "consumo",      "sector": "Consumo Discrecional", "ticker": "XLY", "color": "#f59e0b"},
    {"key": "consumo_def",  "sector": "Consumo Defensivo",    "ticker": "XLP", "color": "#14b8a6"},
    {"key": "salud",        "sector": "Salud",               "ticker": "XLV", "color": "#ec4899"},
    {"key": "utilities",    "sector": "Utilities / Suministros", "ticker": "XLU", "color": "#6366f1"},
    {"key": "financiero",   "sector": "Financiero",          "ticker": "XLF", "color": "#10b981"},
    {"key": "industrial",   "sector": "Industrial",          "ticker": "XLI", "color": "#8b5cf6"},
    {"key": "comunicacion", "sector": "Comunicación",        "ticker": "XLC", "color": "#06b6d4"},
    {"key": "energia",      "sector": "Energía",             "ticker": "XLE", "color": "#ef4444"},
    {"key": "materias",     "sector": "Materias Primas",     "ticker": "GLD", "color": "#eab308"},
]

_sector_history_cache: dict[str, dict] = {}
SECTOR_HISTORY_CACHE_TTL = 43200  # 5 minutes


def _fetch_sector_history_sync(period: str = "10y") -> dict:
    import yfinance as yf
    import pandas as pd

    valid_periods = {"5d", "1mo", "3mo", "6mo", "1y", "2y", "3y", "5y", "10y"}
    if period not in valid_periods:
        period = "5y"

    interval = "1h" if period == "5d" else ("1mo" if period == "10y" else ("1wk" if period in ("2y", "3y", "5y") else "1d"))
    tickers = [s["ticker"] for s in SECTOR_ETFS] + ["SPY"]
    months_es = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]

    points = []
    sectors_summary = []
    benchmark_return_pct = 0.0

    try:
        df = yf.download(
            tickers,
            period=period,
            interval=interval,
            progress=False,
            threads=True,
            auto_adjust=True,
        )

        if not df.empty and "Close" in df:
            closes = df["Close"]
            if isinstance(closes, pd.Series):
                closes = closes.to_frame(name=tickers[0])
            closes = closes.ffill().bfill().dropna(how="all")

            if not closes.empty and len(closes) >= 2:
                base_row = closes.iloc[0]
                norm_df = ((closes - base_row) / base_row) * 100.0

                for idx, row in norm_df.iterrows():
                    dt = idx.to_pydatetime() if hasattr(idx, "to_pydatetime") else idx
                    m_es = months_es[dt.month - 1]
                    if period == "5d":
                        label = f"{dt.day:02d} {m_es} {dt.strftime('%H:%M')}"
                        date_str = f"{dt.day:02d} {m_es} {dt.year} {dt.strftime('%H:%M')}"
                    elif period in ("1mo", "3mo"):
                        label = f"{dt.day:02d} {m_es}"
                        date_str = f"{dt.day:02d} {m_es} {dt.year}"
                    elif period in ("6mo", "1y"):
                        label = f"{dt.day:02d} {m_es} {str(dt.year)[2:]}"
                        date_str = f"{dt.day:02d} {m_es} {dt.year}"
                    else:
                        label = f"{m_es} {dt.year}"
                        date_str = f"{dt.day:02d} {m_es} {dt.year}"

                    spy_val = row.get("SPY")
                    pt: dict = {
                        "date": date_str,
                        "iso_date": dt.strftime("%Y-%m-%d"),
                        "year": dt.year,
                        "label": label,
                        "benchmark": round(float(spy_val), 2) if (spy_val is not None and not pd.isna(spy_val)) else 0.0,
                    }
                    for s in SECTOR_ETFS:
                        tk = s["ticker"]
                        val = row.get(tk)
                        pt[s["key"]] = round(float(val), 2) if (val is not None and not pd.isna(val)) else 0.0
                    points.append(pt)

                last_row = norm_df.iloc[-1]
                prev_row = norm_df.iloc[-2] if len(norm_df) >= 2 else base_row * 0.0
                if "SPY" in last_row and not pd.isna(last_row.get("SPY")):
                    benchmark_return_pct = round(float(last_row.get("SPY", 0.0)), 2)

                for s in SECTOR_ETFS:
                    tk = s["ticker"]
                    cum_ret = round(float(last_row.get(tk, 0.0)), 2) if not pd.isna(last_row.get(tk)) else 0.0
                    prev_ret = float(prev_row.get(tk, 0.0)) if not pd.isna(prev_row.get(tk)) else 0.0
                    step_chg = round(cum_ret - prev_ret, 2)

                    series_vals = norm_df[tk].dropna().tolist() if tk in norm_df else [0.0]
                    max_ret = round(float(max(series_vals)), 2) if series_vals else cum_ret
                    min_ret = round(float(min(series_vals)), 2) if series_vals else cum_ret

                    sectors_summary.append({
                        "key": s["key"],
                        "sector": s["sector"],
                        "ticker": tk,
                        "color": s["color"],
                        "return_pct": cum_ret,
                        "step_change_pct": step_chg,
                        "high_pct": max_ret,
                        "low_pct": min_ret,
                    })
    except Exception as e:
        logger.warning(f"Error fetching sector evolution history ({period}): {e}")

    sectors_summary.sort(key=lambda x: x["return_pct"], reverse=True)

    return _sanitize_for_json({
        "period": period,
        "benchmark_return_pct": benchmark_return_pct,
        "points": points,
        "sectors": sectors_summary,
        "cache_timestamp": _now_iso(),
    })


async def _refresh_sector_history_in_background(period: str):
    bg_key = f"sector_{period}"
    if bg_key in _refreshing_keys:
        return
    _refreshing_keys.add(bg_key)
    try:
        data = await asyncio.to_thread(_fetch_sector_history_sync, period)
        if data.get("points"):
            _sector_history_cache[period] = {"data": data, "ts": time.time()}
    except Exception as e:
        logger.debug(f"Background sector history refresh error: {e}")
    finally:
        _refreshing_keys.discard(bg_key)


@router.get("/sector-history")
async def get_sector_history(period: str = "10y"):
    """Historical percentage evolution by market sector (SPDR Sector ETFs)."""
    now = time.time()
    if period in _sector_history_cache:
        entry = _sector_history_cache[period]
        if now - entry["ts"] < SECTOR_HISTORY_CACHE_TTL:
            return entry["data"]
        asyncio.create_task(_refresh_sector_history_in_background(period))
        return entry["data"]

    data = await asyncio.to_thread(_fetch_sector_history_sync, period)
    if data.get("points"):
        _sector_history_cache[period] = {"data": data, "ts": now}
    return data
