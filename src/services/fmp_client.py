# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: fmp_client.py | Version: 2.2 (ISIN-first)

"""
Vegas 2.2 FMP Client (Stable Endpoint Only)
- Strictly uses /stable/ endpoints.
- No retry decorator (your project has no retry module).
- Pure thin wrapper used by ingestion modules.
"""

import requests
from typing import Dict, Any
from src.core.config import Config
from src.core.logging import log
from src.core.exceptions import APICallError

BASE = "https://financialmodelingprep.com/stable"
KEY = Config.require("FMP_API_KEY")


def _get(path: str) -> Any:
    """Internal GET wrapper."""
    url = f"{BASE}/{path}?apikey={KEY}"
    r = requests.get(url, timeout=10)

    if r.status_code != 200:
        log("fmp_error", url=url, status=r.status_code)
        raise APICallError(f"FMP error {r.status_code}: {url}")

    try:
        return r.json()
    except Exception:
        raise APICallError(f"Invalid JSON from FMP: {url}")


# ----------------------------------------------------------
# QUOTE (used by optional live monitoring)
# ----------------------------------------------------------
def get_quote(ticker: str):
    return _get(f"quote?symbol={ticker}")


# ----------------------------------------------------------
# DAILY PRICES (NOT used by Vegas ingestion — kept for utility)
# ----------------------------------------------------------
def get_daily_prices(ticker: str):
    # Correct stable endpoint:
    # /stable/historical-price-eod/full?symbol={ticker}
    return _get(f"historical-price-eod/full?symbol={ticker}")


# ----------------------------------------------------------
# FUNDAMENTALS (not used; Vegas uses ingest_fundamentals.py)
# ----------------------------------------------------------
def get_company_profile(ticker: str):
    return _get(f"profile?symbol={ticker}")
