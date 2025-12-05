# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: portfolio_sync.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Local Portfolio Sync Engine
- Complements AWS Lambda sync
- Computes exposure, P/L, directional bias
- Updates Neon with enriched metrics
"""

from vegas21.src.services.ig_portfolio import IGPortfolio
from vegas21.src.core.database import execute
from vegas21.src.core.logging import log

def compute_exposure(direction: str, size: float, level: float):
    mult = 1 if direction.upper() == 'BUY' else -1
    return mult * size * level

def run():
    log('portfolio_sync_local_start')
    ig = IGPortfolio()
    positions = ig.positions()

    for p in positions:
        exposure = compute_exposure(p['direction'], p['size'], p['level'])
        execute(
            "INSERT INTO portfolio_positions_enriched "
            "(dealId, epic, direction, size, level, exposure, ts) "
            "VALUES (%s,%s,%s,%s,%s,%s,NOW()) "
            "ON CONFLICT (dealId) DO UPDATE SET "
            "size=EXCLUDED.size, level=EXCLUDED.level, exposure=EXCLUDED.exposure, ts=NOW()",
            (
                p['dealId'],
                p['epic'],
                p['direction'],
                p['size'],
                p['level'],
                exposure,
            ),
        )

    log('portfolio_sync_local_complete', count=len(positions))
    return {'status': 'ok', 'positions': len(positions)}
