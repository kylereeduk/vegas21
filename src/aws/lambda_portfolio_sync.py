# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: lambda_portfolio_sync.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Lambda: Portfolio Sync (IG → Neon)
Option B: Full sync from go-live forward
"""

import json
from vegas21.src.services.ig_portfolio import IGPortfolio
from vegas21.src.core.database import execute
from vegas21.src.core.logging import log

def handler(event, context):
    log('portfolio_sync_start')

    ig = IGPortfolio()
    positions = ig.positions()

    for p in positions:
        execute(
            "INSERT INTO portfolio_positions "
            "(epic, dealId, direction, size, level, stop, limit, ts) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s, NOW()) "
            "ON CONFLICT (dealId) DO UPDATE SET "
            "size=EXCLUDED.size, level=EXCLUDED.level, stop=EXCLUDED.stop, limit=EXCLUDED.limit, ts=NOW()",
            (
                p['epic'],
                p['dealId'],
                p['direction'],
                p['size'],
                p['level'],
                p.get('stop'),
                p.get('limit'),
            ),
        )

    log('portfolio_sync_complete', count=len(positions))

    return {'status': 'ok', 'positions': len(positions)}
