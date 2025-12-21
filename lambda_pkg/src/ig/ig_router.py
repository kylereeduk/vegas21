# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ig_router.py | Version: 2.1

import json
import requests
from src.core.database import fetch_one, execute
from src.core.config import Config
from src.core.logging import log


class IGRouter:

    def __init__(self):
        self.base_url = "https://api.ig.com/gateway/deal"
        self.api_key = Config.require("IG_API_KEY")
        self.identifier = None
        self.cst = None
        self.xst = None

    # -----------------------------
    # Authentication
    # -----------------------------
    def login(self):
        url = f"{self.base_url}/session"
        payload = {
            "identifier": Config.require("IG_USERNAME"),
            "password": Config.require("IG_PASSWORD")
        }
        headers = {
            "X-IG-API-KEY": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        r = requests.post(url, data=json.dumps(payload), headers=headers)
        if r.status_code != 200:
            raise Exception(f"IG login failed: {r.text}")

        self.cst = r.headers.get("CST")
        self.xst = r.headers.get("X-SECURITY-TOKEN")

    # -----------------------------
    # Utility
    # -----------------------------
    def _headers(self):
        return {
            "X-IG-API-KEY": self.api_key,
            "CST": self.cst,
            "X-SECURITY-TOKEN": self.xst,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    def _resolve_epic(self, ticker: str):
        row = fetch_one(
            "SELECT ig_epic FROM symbol_alias WHERE ticker = %s",
            (ticker,)
        )
        if not row or not row["ig_epic"]:
            raise Exception(f"No IG epic found for ticker '{ticker}'")
        return row["ig_epic"]

    def _log_router_event(self, ticker, epic, action, payload, response):
        execute(
            """
            INSERT INTO router_events (ticker, epic, action, request_payload, response_status, response_body)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                ticker,
                epic,
                action,
                json.dumps(payload),
                response.status_code,
                response.text
            )
        )

    # -----------------------------
    # Market Order (BUY / SELL)
    # -----------------------------
    def submit_market(self, ticker: str, direction: str, size: float):
        epic = self._resolve_epic(ticker)

        if direction not in ("BUY", "SELL"):
            raise Exception("Invalid direction for market order")

        payload = {
            "epic": epic,
            "direction": direction,
            "size": size,
            "orderType": "MARKET",
            "forceOpen": True,
            "currencyCode": "GBP"  # OR base currency from config
        }

        url = f"{self.base_url}/positions/otc"
        r = requests.post(url, data=json.dumps(payload), headers=self._headers())

        self._log_router_event(ticker, epic, direction, payload, r)

        return {"ticker": ticker, "epic": epic, "action": direction, "status": r.status_code}

    # -----------------------------
    # Close or Reduce Position
    # -----------------------------
    def close_position(self, ticker: str, deal_id: str, size: float, direction: str):
        """
        direction is reversed: BUY position closes with SELL, SELL position closes with BUY.
        """
        epic = self._resolve_epic(ticker)

        payload = {
            "dealId": deal_id,
            "size": size,
            "direction": direction,
            "orderType": "MARKET"
        }

        url = f"{self.base_url}/positions/otc"
        r = requests.post(url, data=json.dumps(payload), headers=self._headers())

        self._log_router_event(ticker, epic, "close", payload, r)

        return {"ticker": ticker, "epic": epic, "action": "close", "status": r.status_code}

    # -------------------------------------------------
    # Envelope Dispatcher (Supervisor calls only this)
    # -------------------------------------------------
    def dispatch(self, instruction: dict):
        """
        instruction =
        {
            "ticker": "AAPL",
            "event": "BUY" | "SELL" | "STRONG_BUY" | "STRONG_SELL" | "CLOSE" | "REDUCE",
            "size": float,
            "deal_id": optional
        }
        """

        self.login()

        ticker = instruction["ticker"]
        event = instruction["event"]
        size = instruction.get("size", 1.0)
        deal_id = instruction.get("deal_id")

        if event in ("BUY", "STRONG_BUY"):
            return self.submit_market(ticker, "BUY", size)

        elif event in ("SELL", "STRONG_SELL"):
            return self.submit_market(ticker, "SELL", size)

        elif event == "CLOSE":
            if not deal_id:
                raise Exception("deal_id required for CLOSE event")
            return self.close_position(ticker, deal_id, size, direction="SELL")  # placeholder reverse

        elif event == "REDUCE":
            if not deal_id:
                raise Exception("deal_id required for REDUCE event")
            return self.close_position(ticker, deal_id, size, direction="SELL")

        else:
            raise Exception(f"Unknown IG event type '{event}'")
