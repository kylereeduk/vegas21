# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: backfill_engine.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Backfill Engine
- Multi-year backfill orchestrator
- Uses FMP stable endpoints
- Writes candles and fundamentals into Neon
"""

from vegas21.src.services.fmp_client import get_daily_prices, get_fundamentals
from vegas21.src.core.database import execute
from vegas21.src.core.logging import log

def backfill_daily(ticker: str, years: int = 5):
    log('backfill_daily_start', ticker=ticker, years=years)
    days = years * 252
    data = get_daily_prices(ticker, days)
    candles = data.get('historical', [])

    for c in candles:
        execute(
            "INSERT INTO daily_prices (ticker,date,open,high,low,close,volume) VALUES (%s,%s,%s,%s,%s,%s,%s)"
            " ON CONFLICT (ticker,date) DO UPDATE SET open=EXCLUDED.open, high=EXCLUDED.high,"
            " low=EXCLUDED.low, close=EXCLUDED.close, volume=EXCLUDED.volume",
            (ticker, c['date'], c['open'], c['high'], c['low'], c['close'], c['volume'])
        )

    log('backfill_daily_complete', ticker=ticker, rows=len(candles))
    return len(candles)

def backfill_fundamentals(ticker: str):
    log('backfill_fundamentals_start', ticker=ticker)
    data = get_fundamentals(ticker)
    if not data:
        log('backfill_fundamentals_empty', ticker=ticker)
        return 0

    f = data[0] if isinstance(data, list) else data
    execute(
        "INSERT INTO fundamentals_main (ticker,name,sector,industry,currency,exchange,ipoDate)"
        " VALUES (%s,%s,%s,%s,%s,%s,%s)"
        " ON CONFLICT (ticker) DO UPDATE SET name=EXCLUDED.name, sector=EXCLUDED.sector, industry=EXCLUDED.industry,"
        " currency=EXCLUDED.currency, exchange=EXCLUDED.exchange, ipoDate=EXCLUDED.ipoDate",
        (
            ticker,
            f.get('companyName'),
            f.get('sector'),
            f.get('industry'),
            f.get('currency'),
            f.get('exchangeShortName'),
            f.get('ipoDate'),
        )
    )

    log('backfill_fundamentals_complete', ticker=ticker)
    return 1

def run(ticker: str, years: int = 5):
    d = backfill_daily(ticker, years)
    f = backfill_fundamentals(ticker)
    return {'ticker': ticker, 'daily_rows': d, 'fundamentals_rows': f}
