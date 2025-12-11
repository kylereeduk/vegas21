# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: lambda_ingest_intraday.py | Version: 2.2 (ISIN-first)

"""
AWS Lambda — Intraday Price Ingestion (ISIN-first)
- Event contains ISIN (not ticker)
- Resolve ticker via symbol_catalog
- Fetch FMP intraday candles (stable endpoint)
- Store results into intraday_prices using ISIN as primary identity
"""

import json
from src.core.logging import log
from src.core.database import execute
from src.core.isin_resolver import isin_to_ticker
from src.services.fmp_client import _get


def handler(event, context):
    log("lambda_intraday_trigger", raw=event)

    for record in event.get("Records", []):
        body = json.loads(record.get("body", "{}"))
        isin = body.get("isin")
        interval = body.get("interval", "5min")  # default, since 1min not available to your plan

        if not isin:
            log("lambda_intraday_error", reason="missing_isin")
            continue

        ticker = isin_to_ticker(isin)
        if not ticker:
            log("lambda_intraday_error", reason="unknown_isin", isin=isin)
            continue

        # Fetch intraday data (stable)
        path = f"historical-chart/{interval}/{ticker}"
        candles = _get(path)

        inserted = 0
        for c in candles:
            execute(
                """
                INSERT INTO intraday_prices
                    (isin, date, interval, open, high, low, close, volume)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (isin, date, interval) DO UPDATE SET
                    open   = EXCLUDED.open,
                    high   = EXCLUDED.high,
                    low    = EXCLUDED.low,
                    close  = EXCLUDED.close,
                    volume = EXCLUDED.volume
                """,
                (
                    isin,
                    c.get("date"),
                    interval,
                    c.get("open"),
                    c.get("high"),
                    c.get("low"),
                    c.get("close"),
                    c.get("volume"),
                ),
            )
            inserted += 1

        log(
            "lambda_intraday_complete",
            isin=isin,
            ticker=ticker,
            interval=interval,
            rows=inserted
        )

    return {"status": "ok"}
