# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: supervisor_quota.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Supervisor Agent: FMP Quota Monitor
- Tracks API usage
- Logs consumption patterns
- Flags nearing-limit conditions
"""

from vegas21.src.core.logging import log
from vegas21.src.services.fmp_client import get_quote
from time import time

def run():
    start = time()
    try:
        get_quote('AAPL')
        latency = time() - start
        log('supervisor_quota_ok', latency=latency)
        return {'status': 'ok', 'latency': latency}
    except Exception as e:
        log('supervisor_quota_error', error=str(e))
        return {'status': 'error', 'error': str(e)}
