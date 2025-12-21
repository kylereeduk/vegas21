# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: ig_portfolio.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
IG Portfolio Service
- Fetch open positions
- Convert IG format → normalized Vegas structure
- Provides helpers for P/L, direction, exposure
"""

from typing import Dict, Any, List
from .ig_api import IGClient
from ..core.logging import log

class IGPortfolio:
    def __init__(self):
        self.client = IGClient()

    def positions(self) -> List[Dict[str, Any]]:
        raw = self.client.get_positions()
        results = []
        for p in raw.get('positions', []):
            deal = p.get('position', {})
            results.append({
                'epic': deal.get('epic'),
                'dealId': deal.get('dealId'),
                'direction': deal.get('direction'),
                'size': float(deal.get('size', 0)),
                'level': float(deal.get('level', 0)),
                'stop': deal.get('stopLevel'),
                'limit_price': deal.get('limitLevel'),
            })
        log('ig_portfolio_positions', count=len(results))
        return results
