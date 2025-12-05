# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: strategy_engine.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Strategy Engine
- Consumes TradingView signal payloads
- Validates required fields
- Emits strategy events into Neon
- Hands execution to IG Risk Layer (Portfolio)
"""

import json
from vegas21.src.core.logging import log
from vegas21.src.core.database import execute
from vegas21.src.portfolio.risk_layer import check_trade
from vegas21.src.services.ig_api import IGClient

def process_signal(signal: dict):
    epic = signal.get('epic')
    direction = signal.get('direction')
    size = float(signal.get('size', 1))
    level = float(signal.get('level', 0))

    if not epic or not direction:
        log('strategy_invalid_signal', signal=str(signal))
        return {'status': 'invalid'}

    risk = check_trade(epic, direction, size, level)

    # Write strategy event
    execute(
        "INSERT INTO strategy_events (epic, direction, size, level, ts) VALUES (%s,%s,%s,%s,NOW())",
        (epic, direction, size, level),
    )

    # Execute via IG
    ig = IGClient()
    res = ig.place_market(epic, direction, size)

    log('strategy_executed', epic=epic, direction=direction, size=size, result=res)
    return {'status': 'executed', 'ig': res}
