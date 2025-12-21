# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: supervisor.py | Version: 2.2 (ISIN-first)

import src.core.database as db
from src.ingest.ingest_daily import ingest_daily
from src.ingest.ingest_intraday import ingest_intraday
from src.ingest.ingest_fundamentals import ingest_fundamentals
from src.ingest.ingest_dividends import ingest_dividends
#from src.ingest.ingest_etf_constituents import ingest_etf_constituents
from src.core.logging import log


def run_supervisor():
    """
    Supervisor (ISIN-first):
    - Reads ingestion_plan
    - Resolves universes to ISIN lists
    - Dispatches ingestion modules using ISIN as the identity
    """

    # Heartbeat
    log("supervisor_heartbeat")
    db.execute(
        """
        INSERT INTO supervisor_events (agent, status, detail)
        VALUES ('supervisor', 'heartbeat', '{"ok":true}')
        """
    )

    # Load plan
    plan = db.fetch_all(
        """
        SELECT id, lane, universe, isin
        FROM ingestion_plan
        WHERE status = 'active'
        ORDER BY priority
        """
    )

    executed = 0
    errors = 0

    for row in plan:

        lane     = row["lane"]      # e.g. daily / intraday / fundamentals / etc
        universe = row["universe"]  # universe name
        direct   = row["isin"]      # explicit ISIN override (optional)

        # Determine ISIN list for this task
        if direct:
            isins = [direct]

        else:
            isins = [
                r["isin"]
                for r in db.fetch_all(
                    """
                    SELECT isin
                    FROM universe_cache
                    WHERE universe_name = %s
                    """,
                    (universe,)
                )
                if r["isin"]
            ]

        for isin in isins:
            try:
                # Dispatch ingestion
                if lane == "daily":
                    ingest_daily(isin)

                elif lane == "intraday":
                    ingest_intraday(isin, interval="5min")

                elif lane == "fundamentals":
                    ingest_fundamentals(isin)

                elif lane == "dividends":
                    ingest_dividends(isin)

                #elif lane == "etf_constituents":
                #    # ETF calls require ticker internally — handled inside module
                #    ingest_etf(isin)

                else:
                    raise ValueError(f"Unknown ingestion lane '{lane}'")

                # Success log
                db.execute(
                    """
                    INSERT INTO supervisor_events (agent, status, detail)
                    VALUES ('supervisor', 'success', %s)
                    """,
                    (f'{{"lane":"{lane}","isin":"{isin}"}}',)
                )

            except Exception as e:
                errors += 1

                db.execute(
                    """
                    INSERT INTO supervisor_events (agent, status, detail)
                    VALUES ('supervisor', 'error', %s)
                    """,
                    (f'{{"lane":"{lane}","isin":"{isin}","err":"{str(e)}"}}',)
                )

            executed += 1

    return {"executed": executed, "errors": errors}
