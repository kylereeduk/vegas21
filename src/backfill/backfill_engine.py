# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: backfill_engine.py | Version: 2.2 (ISIN-first)

"""
Backfill Engine — Vegas 2.2 (ISIN-first)
Provides full-history reload for ALL supported datasets:
    - Daily prices
    - Fundamentals (extended)
    - QScore (raw + computed)
This engine is NOT used by the supervisor.
It is manually invoked for emergency/initial backfills.
"""

from src.core.logging import log
from src.core.database import execute, fetch_one
from src.core.isin_resolver import isin_to_ticker
from src.services.fmp_client import _get
from src.ingestion.ingest_qscore_preprocess import qscore_preprocess
from src.ingestion.ingest_qscore_compute import qscore_compute


# ---------------------------------------------------------
# DAILY PRICE BACKFILL (ISIN-FIRST)
# ---------------------------------------------------------
def backfill_daily(isin: str, years: int = 10):
    log("backfill_daily_start", isin=isin, years=years)

    ticker = isin_to_ticker(isin)
    if not ticker:
        log("backfill_daily_no_ticker", isin=isin)
        return 0

    path = f"historical-price-eod/full?symbol={ticker}"
    data = _get(path)

    candles = data.get("historical", data) if isinstance(data, dict) else data
    if not candles:
        log("backfill_daily_empty", isin=isin)
        return 0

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
                c.get("volume"),
            )
        )
        inserted += 1

    log("backfill_daily_done", isin=isin, rows=inserted)
    return inserted


# ---------------------------------------------------------
# FUNDAMENTALS BACKFILL (ISIN-FIRST)
# ---------------------------------------------------------
def backfill_fundamentals(isin: str):
    log("backfill_fundamentals_start", isin=isin)

    ticker = isin_to_ticker(isin)
    if not ticker:
        log("fundamentals_no_ticker", isin=isin)
        return 0

    path = f"financial-statement-full-as-reported/{ticker}"
    data = _get(path)

    rows = data if isinstance(data, list) else []
    if not rows:
        log("fundamentals_empty", isin=isin)
        return 0

    inserted = 0
    for f in rows:
        fiscal_date = f.get("date")
        if not fiscal_date:
            continue

        execute(
            """
            INSERT INTO fundamentals_extended (isin, fiscal_date, attributes)
            VALUES (%s,%s,%s)
            ON CONFLICT (isin, fiscal_date) DO UPDATE SET
                attributes = EXCLUDED.attributes
            """,
            (isin, fiscal_date, f)
        )
        inserted += 1

    log("fundamentals_backfill_done", isin=isin, rows=inserted)
    return inserted


# ---------------------------------------------------------
# QSCORE BACKFILL (ISIN-FIRST)
# ---------------------------------------------------------
def backfill_qscore(isin: str):
    log("backfill_qscore_start", isin=isin)

    # For each fiscal_date in fundamentals, recompute QScore chain
    fundamentals = fetch_one(
        """
        SELECT COUNT(*) AS n
        FROM fundamentals_extended
        WHERE isin = %s
        """,
        (isin,)
    )

    if not fundamentals or fundamentals["n"] == 0:
        log("qscore_backfill_no_fundamentals", isin=isin)
        return 0

    # qscore_preprocess + qscore_compute already write to correct tables
    pre = qscore_preprocess(isin)
    comp = qscore_compute(isin)

    log("backfill_qscore_done", isin=isin)
    return pre + comp


# ---------------------------------------------------------
# MASTER BACKFILL WORKFLOW
# ---------------------------------------------------------
def run(isin: str, years: int = 10):
    log("backfill_run_start", isin=isin)

    d = backfill_daily(isin, years)
    f = backfill_fundamentals(isin)
    q = backfill_qscore(isin)

    out = {
        "isin": isin,
        "daily_rows": d,
        "fundamentals_rows": f,
        "qscore_rows": q
    }

    log("backfill_run_complete", **out)
    return out
