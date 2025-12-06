# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_daily.py | Version: 2.1

import requests
from datetime import datetime
from src.core.database import execute
from src.core.config import Config

BASE = "https://financialmodelingprep.com/stable"
KEY = Config.require("FMP_API_KEY")


def fetch_daily(symbol: str):
    url = f"{BASE}/historical-price-eod/full?symbol={symbol}&apikey={KEY}"
    r = requests.get(url)
    r.raise_for_status()

    data = r.json()   # list, not dict
    if not isinstance(data, list) or len(data) == 0:
        return None

    return data


def ingest_daily(symbol: str):
    rows = fetch_daily(symbol)

    if not rows:
        return {"symbol": symbol, "inserted": 0}

    count = 0

    for row in rows:
        sql = """
            INSERT INTO daily_prices (ticker, date, open, high, low, close, volume)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (ticker, date) DO NOTHING
        """

        execute(
            sql,
            (
                symbol,
                row["date"],
                row["open"],
                row["high"],
                row["low"],
                row["close"],
                row["volume"]
            )
        )

        count += 1

    return {"symbol": symbol, "inserted": count}






#def fetch_daily(symbol: str):
#    url = f"{BASE}/historical-price-eod/full?symbol={symbol}&apikey={KEY}"
#    r = requests.get(url)
#    r.raise_for_status()
#
 #   data = r.json()
#    if not data or "historical" not in data:
#        return None
#
#    return data["historical"]
#
#def ingest_daily(symbol: str):
#    historical = fetch_daily(symbol)
#    if not historical:
#        return {"symbol": symbol, "inserted": 0}
#
#    count = 0
#    for row in historical:
#        date = row["date"]
#        open_ = row["open"]
#        high = row["high"]
#        low = row["low"]
#        close = row["close"]
#        volume = row["volume"]
#
#        sql = """
#            INSERT INTO daily_prices (ticker, date, open, high, low, close, volume)
#            VALUES (%s, %s, %s, %s, %s, %s, %s)
#            ON CONFLICT DO NOTHING
#        """
#
#        execute(sql, (symbol, date, open_, high, low, close, volume))
#        count += 1
#
#    return {"symbol": symbol, "inserted": count}
