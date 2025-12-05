# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: __init__.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Services Package
- Exposes all external service clients
"""

from .fmp_client import get_quote, get_daily_prices, get_fundamentals
from .ig_api import IGClient
from .ig_portfolio import IGPortfolio
