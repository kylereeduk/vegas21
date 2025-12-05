# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: lambda_backfill_daily.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

import json
from vegas21.src.services.fmp_client import get_daily_prices
from vegas21.src.core.database import execute
from vegas21.src.core.logging import log

def handler(event, context):
    ticker = event.get('ticker') or 'AAPL'
    data = get_daily_prices(ticker, days=3000)
    candles = data.get('historical', [])

    for c in candles:
        execute(
            "INSERT INTO daily_prices (ticker, date, open, high, low, close, volume) VALUES (%s,%s,%s,%s,%s,%s,%s)"
            " ON CONFLICT (ticker,date) DO UPDATE SET open=EXCLUDED.open, high=EXCLUDED.high, low=EXCLUDED.low, close=EXCLUDED.close, volume=EXCLUDED.volume",
            (ticker, c.get('date'), c.get('open'), c.get('high'), c.get('low'), c.get('close'), c.get('volume')),
        )

    log('backfill_daily_complete', ticker=ticker, rows=len(candles))
    return {'ticker': ticker, 'rows': len(candles)}
