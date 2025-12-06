# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_intraday.py | Version: 2.1

import requests
from datetime import datetime
from src.core.database import execute
from src.core.config import Config

BASE = "https://financialmodelingprep.com/stable"
KEY = Config.require("FMP_API_KEY")


def fetch_intraday(symbol: str, interval: str = "1min"):
    """
    Fetch intraday candles from FMP.
    Endpoint returns a list of rows:
    [
      {
        "date": "2024-11-29 15:35:00",
        "open": ...,
        "high": ...,
        "low": ...,
        "close": ...,
        "volume": ...
      },
      ...
    ]
    """
    url = f"{BASE}/historical-chart/{interval}?symbol={symbol}&apikey={KEY}"

    r = requests.get(url)
    r.raise_for_status()

    data = r.json()
    if not isinstance(data, list) or len(data) == 0:
        return None

    return data


def ingest_intraday(symbol: str, interval: str = "1min"):
    """
    Insert intraday candles into intraday_prices.
    Primary key: (ticker, timestamp)
    """
    rows = fetch_intraday(symbol, interval)

    if not rows:
        return {"symbol": symbol, "interval": interval, "inserted": 0}

    count = 0

    for row in rows:
        sql = """
            INSERT INTO intraday_prices
                (ticker, timestamp, open, high, low, close, volume, interval)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (ticker, timestamp) DO NOTHING
        """

        # FMP intraday timestamp format: "YYYY-MM-DD HH:MM:SS"
        ts = row["date"]

        execute(
            sql,
            (
                symbol,
                ts,
                row["open"],
                row["high"],
                row["low"],
                row["close"],
                row["volume"],
                interval
            )
        )

        count += 1

    return {"symbol": symbol, "interval": interval, "inserted": count}
