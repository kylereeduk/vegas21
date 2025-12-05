# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: deploy_neon.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Neon Deployment Utility
- Applies schema migrations
- Seeds default universe data
- Verifies schema health
"""

from vegas21.src.core.migration_manager import run_migrations
from vegas21.src.core.database import fetch_one, execute
from vegas21.src.core.logging import log

def seed_universe():
    execute("INSERT INTO symbol_catalog (ticker, exchange, active) VALUES ('AAPL','NASDAQ',true) ON CONFLICT DO NOTHING")
    execute("INSERT INTO symbol_catalog (ticker, exchange, active) VALUES ('MSFT','NASDAQ',true) ON CONFLICT DO NOTHING")
    log('seed_universe_complete')

def health_check():
    try:
        res = fetch_one("SELECT COUNT(*) AS c FROM symbol_catalog")
        log('neon_health_ok', count=res['c'])
        return True
    except Exception as e:
        log('neon_health_fail', error=str(e))
        return False

def deploy():
    log('deploy_neon_start')
    mig = run_migrations()
    seed_universe()
    ok = health_check()
    return {'migrations': mig, 'healthy': ok}
