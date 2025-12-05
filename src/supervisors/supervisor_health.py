# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: supervisor_health.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Supervisor Agent: Health Monitor
- Checks Neon DB health
- Checks FMP responsiveness
- Checks IG login viability
- Logs results for Vegas Supervisor Dashboard
"""

from vegas21.src.core.database import fetch_one
from vegas21.src.core.logging import log
from vegas21.src.services.fmp_client import get_quote
from vegas21.src.services.ig_api import IGClient

def run():
    results = {}

    # Neon check
    try:
        fetch_one('SELECT 1 AS ok')
        results['neon'] = 'ok'
    except Exception as e:
        results['neon'] = str(e)

    # FMP check
    try:
        get_quote('AAPL')
        results['fmp'] = 'ok'
    except Exception as e:
        results['fmp'] = str(e)

    # IG check
    try:
        IGClient()  # login only
        results['ig'] = 'ok'
    except Exception as e:
        results['ig'] = str(e)

    log('supervisor_health', **results)
    return results
