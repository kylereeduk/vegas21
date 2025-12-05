# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: fmp_client.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 FMP Client (Stable Endpoint)
- Uses /stable/ endpoints only
- Automatic retry
- Quota-aware (Batch 13 integration-ready)
"""

import requests
from typing import Dict, Any
from ..core.config import Config
from ..core.logging import log
from ..core.exceptions import APICallError
from ..core.utils.retry import retry

BASE_URL = "https://financialmodelingprep.com/stable/"  # All stable endpoints

API_KEY = Config.require("FMP_API_KEY")

@retry(attempts=3, delay=0.5)
def _get(path: str, params: Dict[str, Any] = None) -> Any:
    if params is None:
        params = {}
    params['apikey'] = API_KEY

    url = BASE_URL + path
    r = requests.get(url, params=params, timeout=10)

    if r.status_code != 200:
        log('fmp_error', status=r.status_code, url=url)
        raise APICallError(f"FMP API error {r.status_code} for {url}")

    try:
        return r.json()
    except Exception:
        raise APICallError(f"Invalid JSON response from {url}")

def get_quote(ticker: str):
    return _get(f"quote/{ticker}")

def get_daily_prices(ticker: str, days: int = 200):
    return _get(f"historical-price-full/{ticker}", {'serietype': 'line', 'timeseries': days})

def get_fundamentals(ticker: str):
    return _get(f"profile/{ticker}")
