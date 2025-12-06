# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_etf_constituents.py | Author: Kyle × Guru
# Version: 2.1

import requests
from src.core.config import Config
from src.core.database import execute
from src.core.logging import log

FMP_KEY = Config.require("FMP_API_KEY")
BASE_URL = "https://financialmodelingprep.com/api/v3/etf-holdings"

def fetch_etf_holdings(symbol: str):
    url = f"{BASE_URL}/{symbol}?apikey={FMP_KEY}"
    r = requests.get(url)
    r.raise_for_status()
    payload = r.json()
    return payload.get("holdings", []) if isinstance(payload, dict) else []

def ingest_etf_constituents(symbol: str):
    log("etf_ingest_start", symbol=symbol)

    holdings = fetch_etf_holdings(symbol)
    if not holdings:
        log("etf_no_data", symbol=symbol)
        return {"symbol": symbol, "inserted": 0}

    # Clear previous snapshot
    execute("DELETE FROM etf_constituents WHERE etf_symbol=%s", (symbol,))

    count = 0
    for row in holdings:
        execute(
            """
            INSERT INTO etf_constituents
            (etf_symbol, holding_symbol, weight, asset_class, sector,
             shares, market_value, last_price)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                symbol,
                row.get("symbol"),
                row.get("weightPercentage"),
                row.get("assetClass"),
                row.get("sector"),
                row.get("sharesNumber"),
                row.get("marketValue"),
                row.get("lastPrice"),
            )
        )
        count += 1

    log("etf_ingest_done", symbol=symbol, inserted=count)
    return {"symbol": symbol, "inserted": count}
