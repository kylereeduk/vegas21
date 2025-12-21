# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: portfolio_sync.py | Version: 2.2 (ISIN-first)

"""
Vegas 2.1 Local Portfolio Sync Engine (ISIN-first)
- Resolves IG epic → ticker → ISIN
- Computes exposure/PnL
- Writes enriched rows with ISIN identity
"""

from src.services.ig_portfolio import IGPortfolio
from src.core.database import execute
from src.core.logging import log
from src.core.isin_resolver import ticker_to_isin


def compute_exposure(direction: str, size: float, level: float):
    mult = 1 if direction.upper() == "BUY" else -1
    return mult * size * level


def run():
    log("portfolio_sync_local_start")

    ig = IGPortfolio()
    positions = ig.positions()   # IGPortfolio returns structured dicts

    for p in positions:

        epic = p["epic"]
        ticker = p.get("ticker")
        isin = ticker_to_isin(ticker) if ticker else None

        exposure = compute_exposure(
            p["direction"],
            p["size"],
            p["level"]
        )

        execute(
            """
            INSERT INTO portfolio_positions_enriched
                (isin, epic, direction, size, level, exposure, ts)
            VALUES (%s,%s,%s,%s,%s,%s,NOW())
            ON CONFLICT (epic)
            DO UPDATE SET
                isin = EXCLUDED.isin,
                size = EXCLUDED.size,
                level = EXCLUDED.level,
                exposure = EXCLUDED.exposure,
                ts = NOW()
            """,
            (
                isin,
                epic,
                p["direction"],
                p["size"],
                p["level"],
                exposure,
            ),
        )

    log("portfolio_sync_local_complete", count=len(positions))
    return {"status": "ok", "positions": len(positions)}
