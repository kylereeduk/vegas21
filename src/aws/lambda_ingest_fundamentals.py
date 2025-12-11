# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: lambda_ingest_fundamentals.py | Version: 2.2 (ISIN-first)

"""
AWS Lambda: Fundamentals Ingestion (ISIN-first)
- Event contains ISIN
- Resolve ticker
- Fetch all fundamentals via ingest_fundamentals() pipeline
"""

import json
from src.core.logging import log
from src.core.isin_resolver import isin_to_ticker
from src.ingest.ingest_fundamentals import ingest_fundamentals


def handler(event, context):
    log("lambda_fundamentals_trigger", raw=event)

    for record in event.get("Records", []):
        body = json.loads(record.get("body", "{}"))
        isin = body.get("isin")

        if not isin:
            log("lambda_fundamentals_error", reason="missing_isin")
            continue

        ticker = isin_to_ticker(isin)
        if not ticker:
            log("lambda_fundamentals_error", reason="unknown_isin", isin=isin)
            continue

        # Run full fundamentals ingestion pipeline
        result = ingest_fundamentals(isin)

        log(
            "lambda_fundamentals_complete",
            isin=isin,
            ticker=ticker,
            inserted=result.get("inserted", 0)
        )

    return {"status": "ok"}
