# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: ig_api.py | Version: 2.2 (ISIN-safe, no retry import)

"""
IG REST API Client (Clean Vegas 2.2 Edition)
- Removes broken retry import (no core/utils folder)
- Uses pure session logic
- Fully compatible with ig_portfolio + portfolio_engine
"""

import requests
from typing import Dict, Any
from src.core.config import Config
from src.core.logging import log
from src.core.exceptions import APICallError

BASE_URL = "https://api.ig.com/gateway/deal"

API_KEY     = Config.require("IG_API_KEY")
IDENTIFIER  = Config.require("IG_IDENTIFIER")
PASSWORD    = Config.require("IG_PASSWORD")


class IGClient:
    def __init__(self):
        self.api_key = API_KEY
        self.identifier = IDENTIFIER
        self.password = PASSWORD
        self.cst = None
        self.security_token = None
        self.session = requests.Session()
        self._login()

    # ----------------------------------------------------
    # CORE HEADERS
    # ----------------------------------------------------
    def _headers(self):
        h = {
            "X-IG-API-KEY": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if self.cst:
            h["CST"] = self.cst
        if self.security_token:
            h["X-SECURITY-TOKEN"] = self.security_token
        return h

    # ----------------------------------------------------
    # LOGIN
    # ----------------------------------------------------
    def _login(self):
        url = f"{BASE_URL}/session"
        payload = {"identifier": self.identifier, "password": self.password}

        r = self.session.post(url, json=payload, headers=self._headers())
        if r.status_code not in (200, 201):
            raise APICallError(f"IG Login Failed: {r.text}")

        self.cst = r.headers.get("CST")
        self.security_token = r.headers.get("X-SECURITY-TOKEN")
        log("ig_login_success")

    # ----------------------------------------------------
    # POSITIONS
    # ----------------------------------------------------
    def get_positions(self):
        url = f"{BASE_URL}/positions"
        r = self.session.get(url, headers=self._headers())

        if r.status_code != 200:
            raise APICallError(f"Failed to fetch positions: {r.text}")

        return r.json()

    # ----------------------------------------------------
    # MARKET ORDER
    # ----------------------------------------------------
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
            raise APICallError(f"Market order failed: {r.text}")

        return r.json()

    # ----------------------------------------------------
    # CLOSE POSITION
    # ----------------------------------------------------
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
            raise APICallError(f"Close position failed: {r.text}")

        return r.json()
