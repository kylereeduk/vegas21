# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_intraday.py | Version: 2.1 (ISIN-first)

import requests
from datetime import datetime
from src.core.config import Config
from src.core.database import fetch_one, fetch_all, execute
from src.core.isin_resolver import isin_to_ticker

BASE = "https://financialmodelingprep.com/stable"
KEY = Config.require("FMP_API_KEY")


def fetch_intraday(isin: str, interval: str = "5min"):
    """
    Intraday candles require ticker → resolve from ISIN.
    FMP intraday endpoint (stable):
      /historical-chart/{interval}/{ticker}
    """
    ticker = isin_to_ticker(isin)
    if not ticker:
        return []

    url = f"{BASE}/historical-chart/{interval}?symbol={ticker}&apikey={KEY}"

    r = requests.get(url)
    r.raise_for_status()
    return r.json() or []


def ingest_intraday(isin: str, interval: str = "5min"):
    """
    Store ISIN-based intraday candles.
    Unique key = (isin, date, interval)
    """
    rows = fetch_intraday(isin, interval)
    inserted = 0

    sql = """
        INSERT INTO intraday_prices
            (isin, date, interval, open, high, low, close, volume)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (isin, date, interval) DO NOTHING;
    """

    for row in rows:
        dt_raw = row.get("date")
        if not dt_raw:
            continue

        try:
            dt = datetime.fromisoformat(dt_raw)
        except:
            continue

        execute(
            sql,
            (
                isin,
                dt,
                interval,
                float(row.get("open") or 0),
                float(row.get("high") or 0),
                float(row.get("low") or 0),
                float(row.get("close") or 0),
                int(float(row.get("volume") or 0)),
            ),
        )
        inserted += 1

    return {"isin": isin, "interval": interval, "inserted": inserted}
