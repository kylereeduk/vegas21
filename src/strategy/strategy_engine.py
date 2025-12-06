# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: strategy_engine.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Strategy Engine
- Consumes TradingView signal payloads
- Validates required fields
- Emits strategy events into Neon
- Hands execution to IG Risk Layer (Portfolio)
"""


# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: strategy_engine.py | Version: 2.1

import src.core.database as db
import statistics


def _mean(values):
    clean = [v for v in values if v is not None]
    if not clean:
        return None
    return sum(clean) / len(clean)


def _get_daily_context(ticker: str):
    """
    Fetch last 50 daily candles for SMA20, SMA50, HH/HL logic.
    """
    rows = db.fetch_all(
        """
        SELECT date, close
        FROM daily_prices
        WHERE ticker = %s
        ORDER BY date DESC
        LIMIT 60
        """,
        (ticker,)
    )
    return rows[::-1]  # chronological


def _get_intraday_context(ticker: str):
    """
    Fetch last 20 intraday candles for HH/HL phase rules.
    """
    rows = db.fetch_all(
        """
        SELECT datetime, close
        FROM intraday_prices
        WHERE ticker = %s AND interval = '5min'
        ORDER BY datetime DESC
        LIMIT 20
        """,
        (ticker,)
    )
    return rows[::-1]


def _sma(data, length):
    if len(data) < length:
        return None
    return sum(d["close"] for d in data[-length:]) / length


def _daily_score(daily_rows, volatility=0.03):
    if len(daily_rows) < 3:
        return None

    close = daily_rows[-1]["close"]
    sma20 = _sma(daily_rows, 20)
    sma50 = _sma(daily_rows, 50)

    # Higher-high / higher-low logic:
    # if last 3 closes ascending → trend considered UP
    trend_up = (
        daily_rows[-3]["close"] < daily_rows[-2]["close"] < daily_rows[-1]["close"]
    )

    score = 0

    if sma20 and close > sma20:
        score += 1
    if sma20 and sma50 and sma20 > sma50:
        score += 1
    if volatility < 0.03:  # placeholder threshold
        score += 1
    if trend_up:
        score += 1

    return (score / 4) * 100


def _intraday_score(intra_rows):
    if len(intra_rows) < 4:
        return None

    close = intra_rows[-1]["close"]
    sma20 = _sma(intra_rows, 20)

    # higher lows
    hl = intra_rows[-3]["close"] < intra_rows[-2]["close"] < intra_rows[-1]["close"]
    # higher highs
    hh = intra_rows[-3]["close"] < intra_rows[-2]["close"] < intra_rows[-1]["close"]

    score = 0

    if sma20 and close > sma20:
        score += 1
    if hl:
        score += 1
    if hh:
        score += 1

    return (score / 3) * 100


def ingest_strategy_compute(ticker: str):
    """
    Compute final strategy score and store in strategy_events_raw.
    """

    # Get QScore
    qrow = db.fetch_one(
        """
        SELECT composite_qscore, isin
        FROM qscore_computed
        WHERE ticker = %s
        ORDER BY fiscal_date DESC
        LIMIT 1
        """,
        (ticker,)
    )

    if not qrow:
        return {"ticker": ticker, "status": "no_qscore"}

    qscore_component = qrow["composite_qscore"]
    isin = qrow["isin"]

    # Daily component
    daily_rows = _get_daily_context(ticker)
    daily_component = _daily_score(daily_rows)

    # Intraday component
    intra_rows = _get_intraday_context(ticker)
    intraday_component = _intraday_score(intra_rows)

    final_score = _mean([qscore_component, daily_component, intraday_component])

    # Write raw strategy signal
    db.execute(
        """
        INSERT INTO strategy_events_raw (ticker, isin, score)
        VALUES (%s, %s, %s)
        """,
        (ticker, isin, final_score)
    )

    return {
        "ticker": ticker,
        "score": final_score
    }






#import json
#from src.core.logging import log
#from src.core.database import execute
#from src.portfolio.risk_layer import check_trade
#from src.services.ig_api import IGClient

#def process_signal(signal: dict):
#    epic = signal.get('epic')
#    direction = signal.get('direction')
#    size = float(signal.get('size', 1))
#    level = float(signal.get('level', 0))
#
#    if not epic or not direction:
#        log('strategy_invalid_signal', signal=str(signal))
#        return {'status': 'invalid'}
#
#    risk = check_trade(epic, direction, size, level)
#
#    # Write strategy event
#    execute(
#        "INSERT INTO strategy_events (epic, direction, size, level, ts) VALUES (%s,%s,%s,%s,NOW())",
#        (epic, direction, size, level),
#    )
#
#    # Execute via IG
#    ig = IGClient()
#    res = ig.place_market(epic, direction, size)
#
 #   log('strategy_executed', epic=epic, direction=direction, size=size, result=res)
#    return {'status': 'executed', 'ig': res}
