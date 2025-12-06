# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: sync_universe.py | Version: 2.1

import src.core.database as db

def sync_universe(universe_name: str):

    exists = db.fetch_one(
        "SELECT universe_name FROM universe_registry WHERE universe_name = %s",
        (universe_name,)
    )
    if not exists:
        raise ValueError(f"Universe '{universe_name}' not found in universe_registry")

    members = db.fetch_all(
        """
        SELECT isin, ticker, exchange, asset_type
        FROM universe_cache
        WHERE universe_name = %s
        """,
        (universe_name,)
    )
    if not members:
        return {"universe": universe_name, "updated": 0, "reason": "no members"}

    catalog = db.fetch_all(
        """
        SELECT isin, ticker, exchange, asset_type
        FROM symbol_catalog
        """
    )
    catalog_map = {row["isin"]: row for row in catalog}

    updated = 0

    for row in members:
        isin = row["isin"]
        if isin not in catalog_map:
            continue

        cat = catalog_map[isin]

        new_ticker     = row["ticker"]     or cat["ticker"]
        new_exchange   = row["exchange"]   or cat["exchange"]
        new_asset_type = row["asset_type"] or cat["asset_type"]

        if (
            new_ticker == row["ticker"]
            and new_exchange == row["exchange"]
            and new_asset_type == row["asset_type"]
        ):
            continue

        db.execute(
            """
            UPDATE universe_cache
            SET ticker = %s,
                exchange = %s,
                asset_type = %s
            WHERE universe_name = %s
              AND isin = %s
            """,
            (
                new_ticker,
                new_exchange,
                new_asset_type,
                universe_name,
                isin
            )
        )

        updated += 1

    return {"universe": universe_name, "updated": updated}
