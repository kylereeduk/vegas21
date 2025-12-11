# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: sync_universe.py | Version: 2.1 (ISIN-first)

from src.core.database import execute, fetch

def sync_universe(universe_name: str, isins: list[str]):
    """
    Universe = authoritative list of ISINs.
    Enrichment pulls ticker/exchange/asset_type from symbol_catalog.
    """

    # 1. Remove old rows for this universe
    execute("DELETE FROM universe_cache WHERE universe_name = %s", (universe_name,))

    inserted = 0

    for isin in isins:
        row = fetch("SELECT ticker, exchange, asset_type FROM symbol_catalog WHERE isin = %s", (isin,))

        ticker = row["ticker"] if row else None
        exchange = row["exchange"] if row else None
        asset_type = row["asset_type"] if row else None

        sql = """
            INSERT INTO universe_cache (isin, ticker, exchange, asset_type, universe_name)
            VALUES (%s, %s, %s, %s, %s)
        """
        execute(sql, (isin, ticker, exchange, asset_type, universe_name))
        inserted += 1

    return {"universe": universe_name, "inserted": inserted}
