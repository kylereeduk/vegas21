# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: portfolio_exporter.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Portfolio Exporter
- Pulls enriched portfolio from Neon
- Returns CSV + JSON structures
"""

from vegas21.src.core.database import fetch_all
from vegas21.src.core.logging import log
import csv
import io
import json

def fetch_portfolio():
    return fetch_all(
        "SELECT epic, dealId, direction, size, level, exposure, ts FROM portfolio_positions_enriched ORDER BY ts DESC"
    )

def to_json(rows):
    return json.dumps(rows, indent=4)

def to_csv(rows):
    if not rows:
        return ''
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()

def export():
    rows = fetch_portfolio()
    log('portfolio_export_generated', rows=len(rows))
    return {
        'json': to_json(rows),
        'csv': to_csv(rows),
        'rows': rows
    }
