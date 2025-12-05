# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: tv_signal_router.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
TradingView Signal Router
- Normalises TradingView alert payload
- Validates structure
- Routes into the Strategy Engine
"""

import json
from vegas21.src.core.logging import log
from vegas21.src.strategy.strategy_engine import process_signal

REQUIRED_FIELDS = ['epic', 'direction', 'size', 'level']

def route(raw_payload: str):
    try:
        data = json.loads(raw_payload)
    except Exception:
        log('tv_router_invalid_json', raw=raw_payload)
        return {'status': 'invalid_json'}

    for field in REQUIRED_FIELDS:
        if field not in data:
            log('tv_router_missing_field', field=field, raw=data)
            return {'status': 'invalid', 'missing': field}

    log('tv_router_valid', epic=data['epic'], direction=data['direction'])
    return process_signal(data)
