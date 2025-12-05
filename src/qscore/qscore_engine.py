# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: qscore_engine.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Q‑Score Engine
- Computes profitability, leverage, efficiency, growth, stability, valuation
- Writes raw + computed metrics to Neon
"""

from vegas21.src.core.database import execute
from vegas21.src.core.logging import log
from vegas21.src.services.fmp_client import get_fundamentals

def compute_components(f):
    return {
        'profitability': (f.get('returnOnEquity') or 0),
        'leverage': (f.get('debtToEquity') or 0),
        'efficiency': (f.get('returnOnAssets') or 0),
        'growth': (f.get('revenueGrowth') or 0),
        'stability': (f.get('beta') or 0),
        'valuation': (f.get('pe') or 0),
    }

def score(components):
    p = components['profitability']
    l = 1 / (1 + abs(components['leverage']))
    e = components['efficiency']
    g = components['growth']
    s = 1 / (1 + abs(components['stability']))
    v = 1 / (1 + abs(components['valuation']))
    return p + l + e + g + s + v

def run(ticker: str):
    log('qscore_start', ticker=ticker)
    data = get_fundamentals(ticker)
    if not data:
        log('qscore_no_data', ticker=ticker)
        return

    f = data[0] if isinstance(data, list) else data
    c = compute_components(f)
    q = score(c)

    execute(
        "INSERT INTO qscore_metrics_raw (ticker, date, profitability, leverage, efficiency, growth, stability, valuation)"
        " VALUES (%s, NOW(), %s,%s,%s,%s,%s,%s)",
        (ticker, c['profitability'], c['leverage'], c['efficiency'], c['growth'], c['stability'], c['valuation']),
    )

    execute(
        "INSERT INTO qscore_computed (ticker, date, qscore) VALUES (%s, NOW(), %s)",
        (ticker, q),
    )

    log('qscore_complete', ticker=ticker, qscore=q)
    return {'ticker': ticker, 'qscore': q}
