# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: lambda_portfolio_sync.py | Version: 2.2 (ISIN-first)

"""
Lambda: Portfolio Sync (IG → Neon)
ISIN-first Edition
- Fetches IG positions
- Resolves each EPIC → ISIN via symbol_catalog
- Inserts into portfolio_positions (raw)
- portfolio_positions_enriched is built downstream
"""

import json
from src.services.ig_portfolio import IGPortfolio
from src.core.database import execute, fetch_one
from src.core.logging import log


def epic_to_isin(epic: str):
    """
    Translate IG EPIC to ISIN via symbol_catalog.
    Returns None if mapping does not exist.
    """
    row = fetch_one(
        "SELECT isin FROM symbol_catalog WHERE epic = %s",
        (epic,)
    )
    return row["isin"] if row else None


def handler(event, context):
    log("portfolio_sync_start")

    ig = IGPortfolio()
    positions = ig.positions()
    inserted = 0

    for p in positions:
        epic = p["epic"]
        isin = epic_to_isin(epic)

        if not isin:
            log("portfolio_sync_missing_isin", epic=epic)
            continue

        execute(
            """
            INSERT INTO portfolio_positions
                (isin, epic, deal_id, direction, size, level, stop, limit_price, timestamp)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,NOW())
            ON CONFLICT (deal_id) DO UPDATE SET
                size      = EXCLUDED.size,
                direction = EXCLUDED.direction,
                level     = EXCLUDED.level,
                stop      = EXCLUDED.stop,
                limit_price     = EXCLUDED.limit_price,
                timestamp = NOW()
            """,
            (
                isin,
                epic,
                p["dealId"],
                p["direction"],
                float(p["size"]),
                float(p["level"]),
                p.get("stop"),
                p.get("limit_price"),
            ),
        )

        inserted += 1

    log("portfolio_sync_complete", positions=len(positions), inserted=inserted)

    return {"status": "ok", "positions": len(positions), "inserted": inserted}
