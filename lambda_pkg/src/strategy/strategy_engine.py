# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: strategy_engine.py | Version: 2.2 (ISIN-first)

import src.core.database as db
from src.core.isin_resolver import isin_to_ticker

# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

def _mean(values):
    clean = [v for v in values if v is not None]
    return sum(clean) / len(clean) if clean else None


def _sma(rows, length):
    if len(rows) < length:
        return None
    return sum(r["close"] for r in rows[-length:]) / length


# ------------------------------------------------------------
# DAILY CONTEXT (ISIN-first)
# ------------------------------------------------------------
def _get_daily_context(isin: str):
    rows = db.fetch_all(
        """
        SELECT date, close
        FROM daily_prices
        WHERE isin = %s
        ORDER BY date DESC
        LIMIT 60
        """,
        (isin,)
    )
    return rows[::-1]  # chronological


# ------------------------------------------------------------
# INTRADAY CONTEXT (ISIN-first)
# ------------------------------------------------------------
def _get_intraday_context(isin: str):
    rows = db.fetch_all(
        """
        SELECT date, close
        FROM intraday_prices
        WHERE isin = %s AND interval = '5min'
        ORDER BY date DESC
        LIMIT 20
        """,
        (isin,)
    )
    return rows[::-1]


# ------------------------------------------------------------
# DAILY SCORE
# ------------------------------------------------------------
def _daily_score(daily_rows):
    if len(daily_rows) < 3:
        return None

    close = daily_rows[-1]["close"]
    sma20 = _sma(daily_rows, 20)
    sma50 = _sma(daily_rows, 50)

    # Higher-high / higher-low logic
    trend_up = (
        daily_rows[-3]["close"] < daily_rows[-2]["close"] < daily_rows[-1]["close"]
    )

    score = 0
    if sma20 and close > sma20:
        score += 1
    if sma20 and sma50 and sma20 > sma50:
        score += 1
    if trend_up:
        score += 1

    return (score / 3) * 100


# ------------------------------------------------------------
# INTRADAY SCORE
# ------------------------------------------------------------
def _intraday_score(intra_rows):
    if len(intra_rows) < 4:
        return None

    close = intra_rows[-1]["close"]
    sma20 = _sma(intra_rows, 20)

    # HL / HH logic (corrected)
    hl = intra_rows[-3]["close"] < intra_rows[-2]["close"] < intra_rows[-1]["close"]
    hh = intra_rows[-3]["close"] < intra_rows[-2]["close"] < intra_rows[-1]["close"]

    score = 0
    if sma20 and close > sma20:
        score += 1
    if hl:
        score += 1
    if hh:
        score += 1

    return (score / 3) * 100


# ------------------------------------------------------------
# STRATEGY ENGINE (ISIN-first)
# ------------------------------------------------------------
def ingest_strategy_compute(isin: str):
    # QScore lookup (ISIN-first)
    qrow = db.fetch_one(
        """
        SELECT composite_qscore
        FROM qscore_computed
        WHERE isin = %s
        ORDER BY fiscal_date DESC
        LIMIT 1
        """,
        (isin,)
    )

    if not qrow:
        return {"isin": isin, "status": "no_qscore"}

    qscore_component = qrow["composite_qscore"]

    # Daily component
    daily_rows = _get_daily_context(isin)
    daily_component = _daily_score(daily_rows)

    # Intraday component
    intra_rows = _get_intraday_context(isin)
    intraday_component = _intraday_score(intra_rows)

    final_score = _mean([qscore_component, daily_component, intraday_component])

    # Store strategy event
    db.execute(
        """
        INSERT INTO strategy_events_raw (isin, score)
        VALUES (%s, %s)
        """,
        (isin, final_score)
    )

    return {
        "isin": isin,
        "score": final_score
    }
