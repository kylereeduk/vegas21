# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: deploy_neon.py | Version: 2.2

"""
Neon Deployment (Vegas 2.2 — ISIN-first)
- Verifies schema
- Seeds universes using ISIN
- Confirms fundamental, price, portfolio tables exist
- Performs health validation for ingestion readiness
"""

from src.core.database import fetch_one, fetch_all, execute
from src.core.logging import log


# ---------------------------------------------------------
# SEED UNIVERSE REGISTRY (ISIN-FIRST)
# ---------------------------------------------------------
def seed_universe():
    """
    Seeds ONLY universe_registry + universe_cache,
    NOT symbol_catalog (that must be curated manually or via CSV load).
    """
    execute("""
        INSERT INTO universe_registry (universe_name, description)
        VALUES 
            ('INTRADAY', '5-minute ingestion universe'),
            ('DAILY', 'Daily price ingestion universe'),
            ('WEEKLY', 'Weekly fundamentals universe')
        ON CONFLICT (universe_name) DO NOTHING
    """)

    log("seed_universe_registry_ok")


# ---------------------------------------------------------
# SCHEMA HEALTH CHECK
# ---------------------------------------------------------
def check_table(name):
    row = fetch_one(
        "SELECT to_regclass(%s) AS ok",
        (name,)
    )
    return row and row["ok"] is not None


def health_check():
    required = [
        "symbol_catalog",
        "daily_prices",
        "intraday_prices",
        "fundamentals_extended",
        "qscore_metrics_raw",
        "qscore_computed",
        "portfolio_positions_enriched",
        "strategy_events_raw",
        "narratives",
        "alert_events",
        "universe_registry",
        "universe_cache",
    ]

    missing = [t for t in required if not check_table(t)]

    if missing:
        log("neon_schema_missing", missing=missing)
        return {"healthy": False, "missing": missing}

    log("neon_schema_ok")
    return {"healthy": True, "missing": []}


# ---------------------------------------------------------
# MASTER DEPLOY OPERATION
# ---------------------------------------------------------
def deploy():
    log("deploy_neon_start")

    seed_universe()
    health = health_check()

    log("deploy_neon_complete", health=health)
    return health
