# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: supervisor.py | Version: 2.1

import src.core.database as db
from src.ingest.ingest_daily import ingest_daily
from src.ingest.ingest_intraday import ingest_intraday
from src.ingest.ingest_fundamentals import ingest_fundamentals
from src.ingest.ingest_dividends import ingest_dividends
from src.ingest.ingest_etf_constituents import ingest_etf_constituents


def run_supervisor():
    """
    Supervisor = scheduler + dispatcher.
    Executes ingestion_plan rows in priority order.
    """

    # Heartbeat
    db.execute(
        """
        INSERT INTO supervisor_events (agent, status, detail)
        VALUES ('supervisor', 'heartbeat', '{"ok":true}')
        """
    )

    # Load ingestion plan (active only, ordered)
    plan = db.fetch_all(
        """
        SELECT id, lane, universe, ticker
        FROM ingestion_plan
        WHERE status = 'active'
        ORDER BY priority
        """
    )

    executed = 0
    errors = 0

    for row in plan:
        task      = row["lane"]       # ingestion type
        universe  = row["universe"]   # universe name
        plan_tick = row["ticker"]     # optional direct ticker

        # Determine tickers to process
        if plan_tick:
            tickers = [{"ticker": plan_tick}]
        else:
            tickers = db.fetch_all(
                """
                SELECT ticker
                FROM universe_cache
                WHERE universe_name = %s
                  AND ticker IS NOT NULL
                """,
                (universe,)
            )

        for t in tickers:
            ticker = t["ticker"]

            try:
                # Dispatch ingestion task
                if task == "daily":
                    ingest_daily(ticker)

                elif task == "intraday":
                    ingest_intraday(ticker, interval="5min")

                elif task == "fundamentals":
                    ingest_fundamentals(ticker)

                elif task == "dividends":
                    ingest_dividends(ticker)

                elif task == "etf_constituents":
                    ingest_etf_constituents(ticker)

                else:
                    raise ValueError(f"Unknown ingestion lane '{task}'")

                # Success log
                db.execute(
                    """
                    INSERT INTO supervisor_events (agent, status, detail)
                    VALUES ('supervisor', 'success', %s)
                    """,
                    (f'{{"task":"{task}","ticker":"{ticker}"}}',)
                )

            except Exception as e:
                errors += 1

                # Error log
                db.execute(
                    """
                    INSERT INTO supervisor_events (agent, status, detail)
                    VALUES ('supervisor', 'error', %s)
                    """,
                    (f'{{"task":"{task}","ticker":"{ticker}","err":"{str(e)}"}}',)
                )

            executed += 1

    return {"executed": executed, "errors": errors}
