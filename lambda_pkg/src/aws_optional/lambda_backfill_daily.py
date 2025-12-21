# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: lambda_backfill_daily.py | Version: 2.2 (ISIN-first)

"""
AWS Lambda — Daily Backfill (ISIN-first)
Used for full-history loading or reloading assets.
Event structure:
{
    "isin": "US0378331005",
    "years": 10   (optional)
}
"""

import json
from src.core.logging import log
from src.core.database import execute
from src.core.isin_resolver import isin_to_ticker
from src.services.fmp_client import _get


def handler(event, context):

    isin = event.get("isin")
    if not isin:
        log("backfill_error", reason="missing_isin", event=event)
        return {"status": "error", "reason": "missing_isin"}

    years = event.get("years", 10)

    ticker = isin_to_ticker(isin)
    if not ticker:
        log("backfill_error", reason="unknown_isin", isin=isin)
        return {"status": "error", "reason": "unknown_isin"}

    # FMP stable endpoint
    path = f"historical-price-eod/full?symbol={ticker}"
    data = _get(path)

    # FMP returns either:
    # { "symbol": "...", "historical": [ ... ] }
    # or directly a list
    candles = data.get("historical", data) if isinstance(data, dict) else data

    inserted = 0

    for c in candles:
        execute(
            """
            INSERT INTO daily_prices
                (isin, date, open, high, low, close, volume)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (isin, date) DO UPDATE SET
                open   = EXCLUDED.open,
                high   = EXCLUDED.high,
                low    = EXCLUDED.low,
                close  = EXCLUDED.close,
                volume = EXCLUDED.volume
            """,
            (
                isin,
                c.get("date"),
                c.get("open"),
                c.get("high"),
                c.get("low"),
                c.get("close"),
                c.get("volume")
            )
        )
        inserted += 1

    log("backfill_daily_complete", isin=isin, ticker=ticker, rows=inserted)

    return {
        "isin": isin,
        "ticker": ticker,
        "rows_inserted": inserted
    }
