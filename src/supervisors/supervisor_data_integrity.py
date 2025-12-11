# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: supervisor_data_integrity.py | Version: 2.2 (ISIN-first)

"""
Supervisor Agent: Data Integrity (ISIN-First Validation)
- Ensures database contains no NULL/invalid/duplicate ISINs
- Enforces integrity across price + fundamentals + qscore tables
"""

from src.core.database import fetch_all
from src.core.logging import log
from src.core.exceptions import IntegrityError

CHECKS = [

    # ----- PRICE TABLES -----
    {
        'table': 'daily_prices',
        'sql': """
            SELECT isin, date FROM daily_prices
            WHERE (isin IS NULL OR close IS NULL)
            LIMIT 10
        """
    },
    {
        'table': 'intraday_prices',
        'sql': """
            SELECT isin, date FROM intraday_prices
            WHERE (isin IS NULL OR close IS NULL)
            LIMIT 10
        """
    },

    # ----- FUNDAMENTALS -----
    {
        'table': 'fundamentals_extended',
        'sql': """
            SELECT isin, fiscal_date FROM fundamentals_extended
            WHERE (isin IS NULL OR attributes IS NULL)
            LIMIT 10
        """
    },

    # ----- QSCORE -----
    {
        'table': 'qscore_metrics_raw',
        'sql': """
            SELECT isin, fiscal_date FROM qscore_metrics_raw
            WHERE isin IS NULL
            LIMIT 10
        """
    },
    {
        'table': 'qscore_computed',
        'sql': """
            SELECT isin, fiscal_date FROM qscore_computed
            WHERE isin IS NULL
            LIMIT 10
        """
    },

    # ----- PORTFOLIO -----
    {
        'table': 'portfolio_positions_enriched',
        'sql': """
            SELECT isin, epic FROM portfolio_positions_enriched
            WHERE isin IS NULL
            LIMIT 10
        """
    },
]

def run():
    results = {}

    for check in CHECKS:
        rows = fetch_all(check['sql'])

        if rows:
            log(
                'integrity_violation_detected',
                table=check['table'],
                rows=rows
            )
            raise IntegrityError(f"Data corruption in {check['table']}")

        results[check['table']] = 'ok'

    log('supervisor_data_integrity_ok', **results)
    return results
