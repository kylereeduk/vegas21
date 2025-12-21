# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter.
# Project: Vegas 2.2 | File: ingest_etf.py | Author: Kyle × Guru | Version: 1.0 | Date: 2025-12-10

import requests
from datetime import datetime
from src.core.database import fetch_one, fetch_all, execute
from src.core.config import Config
#from src.core.alias_resolver import resolve_ticker_to_isin
from src.core.isin_resolver import ticker_to_isin as resolve_ticker_to_isin
from src.core.isin_resolver import isin_to_ticker as resolve_ticker_from_isin



KEY = Config.require("FMP_API_KEY")
FMP_BASE = "https://financialmodelingprep.com/stable"

# ------------------------------------------------------------
# Hard-coded ETF hierarchy mappings (extend later as needed)
# ------------------------------------------------------------
ETF_HIERARCHY = {
    "XLK": {
        "sector": "Technology",
        "strategy": "Rotation"
    },
    "XLF": {
        "sector": "Financials",
        "strategy": "Rotation"
    }
}

# ------------------------------------------------------------
# Resolve ticker from ISIN via symbol_catalog
# ------------------------------------------------------------



# ------------------------------------------------------------
# Fetch ETF metadata from FMP (name, currency, etc.)
# ------------------------------------------------------------
def fetch_etf_profile(ticker: str):
    url = f"{FMP_BASE}/etf/profile/{ticker}?apikey={KEY}"
    resp = requests.get(url)
    if resp.status_code != 200:
        raise Exception(f"ETF profile fetch failed: {resp.text}")

    data = resp.json()
    return data[0] if data else None

# ------------------------------------------------------------
# Fetch ETF constituents from FMP
# ------------------------------------------------------------
def fetch_etf_constituents(ticker: str):
    url = f"{FMP_BASE}/etf-holdings/{ticker}?apikey={KEY}"
    resp = requests.get(url)
    if resp.status_code != 200:
        raise Exception(f"ETF constituents fetch failed: {resp.text}")

    data = resp.json()
    return data.get("holdings", [])

# ------------------------------------------------------------
# Ingest ETF Master (metadata)
# ------------------------------------------------------------
def upsert_etf_master(isin: str, ticker: str, profile: dict):
    sql = """
        INSERT INTO etf_master (isin, ticker, name, currency, provider, updated_at)
        VALUES (%s, %s, %s, %s, %s, now())
        ON CONFLICT (isin)
        DO UPDATE SET
            ticker = EXCLUDED.ticker,
            name = EXCLUDED.name,
            currency = EXCLUDED.currency,
            provider = EXCLUDED.provider,
            updated_at = now()
        RETURNING id;
    """
    params = (
        isin,
        ticker,
        profile.get("companyName"),
        profile.get("currency"),
        profile.get("exchangeShortName"),
    )
    row = fetch_one(sql, params)
    return row[0]

# ------------------------------------------------------------
# Ingest ETF Lookup (aux metadata)
# ------------------------------------------------------------
def upsert_etf_lookup(isin: str, ticker: str, profile: dict):
    sql = """
        INSERT INTO etf_lookup (isin, ticker, provider, asset_class, master_region, region_primary, currency, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, now())
        ON CONFLICT (isin)
        DO UPDATE SET
            ticker = EXCLUDED.ticker,
            provider = EXCLUDED.provider,
            asset_class = EXCLUDED.asset_class,
            master_region = EXCLUDED.master_region,
            region_primary = EXCLUDED.region_primary,
            currency = EXCLUDED.currency;
    """
    params = (
        isin,
        ticker,
        profile.get("exchangeShortName"),
        profile.get("sector"),         # often empty for ETFs — acceptable
        profile.get("country"),
        profile.get("industry"),       # often empty for ETFs — acceptable
        profile.get("currency"),
    )
    execute(sql, params)

# ------------------------------------------------------------
# Ingest ETF Map (hierarchy tags)
# ------------------------------------------------------------
def upsert_etf_map(etf_id: int, ticker: str):
    if ticker not in ETF_HIERARCHY:
        return  # skip if no mapping provided

    for level, value in ETF_HIERARCHY[ticker].items():
        sql = """
            INSERT INTO etf_map (etf_id, hierarchy_level, hierarchy_value)
            VALUES (%s, %s, %s)
            ON CONFLICT DO NOTHING;
        """
        execute(sql, (etf_id, level, value))

# ------------------------------------------------------------
# Ingest ETF Constituents (your existing logic extended)
# ------------------------------------------------------------
def upsert_etf_constituents(isin: str, ticker: str, constituents):
    # Delete existing constituents first
    execute("DELETE FROM etf_constituents WHERE isin = %s", (isin,))

    sql = """
        INSERT INTO etf_constituents (
            isin,                      -- added in V2.2
            etf_symbol,
            holding_symbol,
            holding_name,
            weight,
            shares,
            market_value,
            percent_change
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    for row in constituents:
        params = (
            isin,
            ticker,
            row.get("symbol"),
            row.get("name"),
            row.get("weight"),
            row.get("shares"),
            row.get("marketValue"),
            row.get("changes"),
        )
        execute(sql, params)

# ------------------------------------------------------------
# Unified Orchestrator
# ------------------------------------------------------------
def ingest_etf(isin: str):
    ticker = resolve_ticker_from_isin(isin)
    if not ticker:
        raise Exception(f"No ticker found in symbol_catalog for ISIN: {isin}")

    profile = fetch_etf_profile(ticker)
    if not profile:
        raise Exception(f"No ETF profile returned for ticker {ticker}")

    constituents = fetch_etf_constituents(ticker)

    # Step 1: Populate etf_master
    etf_id = upsert_etf_master(isin, ticker, profile)

    # Step 2: Populate lookup
    upsert_etf_lookup(isin, ticker, profile)

    # Step 3: Populate hierarchy map
    upsert_etf_map(etf_id, ticker)

    # Step 4: Populate constituents
    upsert_etf_constituents(isin, ticker, constituents)

    return {"isin": isin,"ticker": ticker,"constituents_count": len(constituents),"status": "ETF ingestion complete"}


# End • Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E









# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_etf_constituents.py | Version: 2.1 (ISIN-first)

# import requests
# from src.core.config import Config
# from src.core.database import execute, fetch_one
# #from src.core.alias_resolver import resolve_ticker_to_isin
# from src.core.isin_resolver import ticker_to_isin as resolve_ticker_to_isin

# FMP = Config.require("FMP_API_KEY")
# BASE = "https://financialmodelingprep.com/stable"

# def ingest_etf_constituents(etf_ticker: str):
#     """
#     ETF constituents are ONLY available by ETF ticker in FMP.
#     Holdings return sub-tickers → we resolve each to ISIN.
#     """

#     #url = f"{BASE}/etf-holdings/{etf_ticker}?apikey={FMP}"
#     url = f"{BASE}/etf-holdings/{etf_ticker}?apikey={FMP}"

#     r = requests.get(url)
#     r.raise_for_status()
#     payload = r.json()

#     rows = payload.get("holdings", [])

#     inserted = 0

#     for row in rows:
#         holding_ticker = row.get("symbol")
#         weight = row.get("weightPercentage")

#         if not holding_ticker:
#             continue

#         # Convert holding ticker → ISIN
#         isin = resolve_ticker_to_isin(holding_ticker)
#         if not isin:
#             continue

#         sql = """
#             INSERT INTO etf_constituents (etf_symbol, holding_symbol, weight, isin)
#             VALUES (%s, %s, %s, %s)
#             ON CONFLICT (etf_symbol, holding_symbol)
#             DO UPDATE SET weight = EXCLUDED.weight;
#         """
#         execute(sql, (etf_ticker, holding_ticker, weight, isin))
#         inserted += 1

#     return {"etf": etf_ticker, "inserted": inserted}
