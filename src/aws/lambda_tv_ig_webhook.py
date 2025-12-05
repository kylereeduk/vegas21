# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: lambda_tv_ig_webhook.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Lambda: TradingView → IG Execution Webhook
- Receives TV alert JSON
- Validates payload
- Executes market order via IG
"""

import json
from vegas21.src.services.ig_api import IGClient
from vegas21.src.core.logging import log

def handler(event, context):
    log('tv_webhook_received', raw=event)

    for record in event.get('Records', []):
        body = json.loads(record.get('body', '{}'))
        epic = body.get('epic')
        direction = body.get('direction')
        size = float(body.get('size', 1))

        if not epic or not direction:
            log('tv_webhook_invalid', epic=epic, direction=direction)
            continue

        ig = IGClient()
        res = ig.place_market(epic, direction, size)
        log('tv_webhook_executed', epic=epic, direction=direction, size=size, result=res)

    return {'status': 'ok'}
