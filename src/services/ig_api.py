# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: ig_api.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
IG REST API Client (Hybrid Local/AWS)
- Session authentication (API key + identifier + password)
- Secure header management
- Market/limit order placement
- Position lookup
- Trade close
"""

import requests
from typing import Dict, Any
from ..core.config import Config
from ..core.logging import log
from ..core.exceptions import APICallError
from ..core.utils.retry import retry

API_KEY = Config.require("IG_API_KEY")
IDENTIFIER = Config.require("IG_IDENTIFIER")
PASSWORD = Config.require("IG_PASSWORD")

BASE_URL = "https://api.ig.com/gateway/deal"

class IGClient:
    def __init__(self):
        self.api_key = API_KEY
        self.identifier = IDENTIFIER
        self.password = PASSWORD
        self.security_token = None
        self.cst = None
        self.session = requests.Session()
        self._login()

    def _headers(self):
        h = {
            "X-IG-API-KEY": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        if self.security_token:
            h["X-SECURITY-TOKEN"] = self.security_token
        if self.cst:
            h["CST"] = self.cst
        return h

    @retry(attempts=3)
    def _login(self):
        url = f"{BASE_URL}/session"
        payload = {
            "identifier": self.identifier,
            "password": self.password
        }
        r = self.session.post(url, json=payload, headers=self._headers())
        if r.status_code not in (200, 201):
            raise APICallError("IG Login Failed")
        self.cst = r.headers.get("CST")
        self.security_token = r.headers.get("X-SECURITY-TOKEN")
        log("ig_login_success")

    @retry(attempts=3)
    def get_positions(self):
        url = f"{BASE_URL}/positions"
        r = self.session.get(url, headers=self._headers())
        if r.status_code != 200:
            raise APICallError("Failed to fetch positions")
        return r.json()

    @retry(attempts=3)
    def place_market(self, epic: str, direction: str, size: float):
        url = f"{BASE_URL}/positions/otc"
        payload = {
           "epic": epic,
           "direction": direction.upper(),
           "size": size,
           "orderType": "MARKET",
           "currencyCode": "GBP"
        }
        r = self.session.post(url, json=payload, headers=self._headers())
        if r.status_code not in (200, 201):
            raise APICallError("Market order failed")
        return r.json()

    @retry(attempts=3)
    def close_position(self, deal_id: str, size: float, direction: str):
        url = f"{BASE_URL}/positions/otc"
        payload = {
            "dealId": deal_id,
            "size": size,
            "direction": direction.upper(),
            "orderType": "MARKET"
        }
        r = self.session.post(url, json=payload, headers=self._headers())
        if r.status_code not in (200, 201):
            raise APICallError("Close order failed")
        return r.json()
