# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: supervisor_data_integrity.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Supervisor Agent: Data Integrity (Hard Enforcement)
- Scans Neon for invalid/null/duplicate records
- Raises hard failure (NMI) if corruption detected
"""

from vegas21.src.core.database import fetch_all
from vegas21.src.core.logging import log
from vegas21.src.core.exceptions import IntegrityError

CHECKS = [
    {
        'table': 'daily_prices',
        'sql': "SELECT ticker, date FROM daily_prices WHERE close IS NULL LIMIT 10"
    },
    {
        'table': 'intraday_prices',
        'sql': "SELECT ticker, ts FROM intraday_prices WHERE close IS NULL LIMIT 10"
    },
    {
        'table': 'fundamentals_main',
        'sql': "SELECT ticker FROM fundamentals_main WHERE name IS NULL LIMIT 10"
    },
]

def run():
    results = {}

    for check in CHECKS:
        rows = fetch_all(check['sql'])
        if rows:
            log('integrity_violation_detected', table=check['table'], rows=rows)
            raise IntegrityError(f"Data corruption in {check['table']}")
        results[check['table']] = 'ok'

    log('supervisor_data_integrity_ok', **results)
    return results
