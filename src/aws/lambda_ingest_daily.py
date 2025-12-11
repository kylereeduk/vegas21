# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: lambda_ingest_daily.py | Version: 2.2 (ISIN-first)

"""
AWS Lambda: Daily Price Ingestion (ISIN-first)
- Event contains ISIN, not ticker
- Resolve ticker -> fetch FMP -> write daily_prices using ISIN
"""

import json
from src.services.fmp_client import get_daily_prices
from src.core.database import execute
from src.core.logging import log
from src.core.isin_resolver import isin_to_ticker


def handler(event, context):
    log("lambda_daily_ingest_trigger", raw=event)

    records = event.get("Records", [])
    for r in records:
        body = json.loads(r.get("body", "{}"))

        isin = body.get("isin")
        if not isin:
            log("lambda_ingest_error", reason="missing_isin")
            continue

        ticker = isin_to_ticker(isin)
        if not ticker:
            log("lambda_ingest_error", reason="unknown_isin", isin=isin)
            continue

        # Fetch FMP daily candles
        data = get_daily_prices(ticker)
        candles = data.get("historical", []) if isinstance(data, dict) else data

        inserted = 0

        for c in candles:
            execute(
                """
                INSERT INTO daily_prices
                    (isin, date, open, high, low, close, volume)
                VALUES (%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (isin, date)
                DO UPDATE SET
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
                    c.get("volume"),
                ),
            )
            inserted += 1

        log("lambda_daily_ingest_done", isin=isin, ticker=ticker, rows=inserted)

    return {"status": "ok"}
