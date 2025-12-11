# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_daily.py | Version: 2.1 (ISIN-first)

import requests
from datetime import datetime
from src.core.config import Config
from src.core.database import fetch_one, fetch_all, execute
from src.core.isin_resolver import isin_to_ticker

BASE = "https://financialmodelingprep.com/stable"
KEY = Config.require("FMP_API_KEY")


def fetch_daily(isin: str):
    """
    FMP daily endpoint (full history).
    Works only with ticker → resolve from ISIN.
    """
    ticker = isin_to_ticker(isin)
    if not ticker:
        return []

    url = f"{BASE}/historical-price-eod/full?symbol={ticker}&apikey={KEY}"
    r = requests.get(url)
    r.raise_for_status()
    data = r.json()

    # FMP sometimes returns {"symbol": "...", "historical": [...]}
    if isinstance(data, dict):
        return data.get("historical", [])

    # Sometimes returns [] directly
    return data or []


def ingest_daily(isin: str):
    """
    Store daily OHLCV for ISIN.
    Unique key = (isin, date)
    """
    rows = fetch_daily(isin)
    inserted = 0

    sql = """
        INSERT INTO daily_prices
            (isin, date, open, high, low, close, volume)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (isin, date) DO NOTHING;
    """

    for row in rows:
        date_val = row.get("date")
        if not date_val:
            continue

        # Parse date safely
        try:
            dt = datetime.fromisoformat(date_val)
        except:
            continue

        execute(
            sql,
            (
                isin,
                dt,
                float(row.get("open") or 0),
                float(row.get("high") or 0),
                float(row.get("low") or 0),
                float(row.get("close") or 0),
                int(float(row.get("volume") or 0)),
            ),
        )
        inserted += 1

    return {"isin": isin, "inserted": inserted}
