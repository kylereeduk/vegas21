# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: lambda_ingest_fundamentals.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Lambda: Fundamentals Ingestion
- Fetches fundamentals via FMP stable client
- Normalizes and stores into Neon fundamentals tables
"""

import json
from vegas21.src.services.fmp_client import get_fundamentals
from vegas21.src.core.database import execute
from vegas21.src.core.logging import log

def handler(event, context):
    log('fundamentals_ingest_event', raw=event)

    for record in event.get('Records', []):
        body = json.loads(record.get('body', '{}'))
        ticker = body.get('ticker')
        data = get_fundamentals(ticker)

        if not data:
            log('fundamentals_empty', ticker=ticker)
            continue

        f = data[0] if isinstance(data, list) else data

        execute(
            "INSERT INTO fundamentals_main (ticker, name, sector, industry, currency, exchange, ipoDate)"
            " VALUES (%s,%s,%s,%s,%s,%s,%s)"
            " ON CONFLICT (ticker) DO UPDATE SET "
            "name=EXCLUDED.name, sector=EXCLUDED.sector, industry=EXCLUDED.industry,"
            "currency=EXCLUDED.currency, exchange=EXCLUDED.exchange, ipoDate=EXCLUDED.ipoDate",
            (
                ticker,
                f.get('companyName'),
                f.get('sector'),
                f.get('industry'),
                f.get('currency'),
                f.get('exchangeShortName'),
                f.get('ipoDate'),
            ),
        )

        log('fundamentals_ingest_complete', ticker=ticker)

    return {'status': 'ok'}
