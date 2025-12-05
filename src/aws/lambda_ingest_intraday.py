# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: lambda_ingest_intraday.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Lambda: Intraday Price Ingestion
- Fetches intraday candles via FMP stable client
- Writes normalized records to Neon
"""

import json
from vegas21.src.services.fmp_client import _get
from vegas21.src.core.database import execute
from vegas21.src.core.logging import log

def handler(event, context):
    log('intraday_ingest_event', raw=event)

    for record in event.get('Records', []):
        body = json.loads(record.get('body', '{}'))
        ticker = body.get('ticker')

        # Intraday endpoint example: /historical-chart/1min/{ticker}
        data = _get(f"historical-chart/1min/{ticker}")

        for c in data:
            execute(
                "INSERT INTO intraday_prices (ticker, ts, open, high, low, close, volume)"
                " VALUES (%s,%s,%s,%s,%s,%s,%s)"
                " ON CONFLICT (ticker, ts) DO UPDATE SET "
                "open=EXCLUDED.open, high=EXCLUDED.high, low=EXCLUDED.low, close=EXCLUDED.close, volume=EXCLUDED.volume",
                (
                    ticker,
                    c.get('date'),  # Intraday timestamp
                    c.get('open'),
                    c.get('high'),
                    c.get('low'),
                    c.get('close'),
                    c.get('volume'),
                ),
            )

        log('intraday_ingest_complete', ticker=ticker, rows=len(data))

    return {'status': 'ok'}
