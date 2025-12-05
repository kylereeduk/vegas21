# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: lambda_cleanup_intraday.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

import json
from vegas21.src.core.database import execute
from vegas21.src.core.logging import log

def handler(event, context):
    days = event.get('days', 10)
    execute("DELETE FROM intraday_prices WHERE ts < NOW() - INTERVAL '%s days'" % days)
    log('cleanup_intraday_complete', days=days)
    return {'status': 'ok', 'days': days}
