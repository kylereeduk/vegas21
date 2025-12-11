# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: portfolio_engine.py | Version: 2.2 (ISIN-first)

import json
import requests
import datetime
import src.core.database as db
from src.core.config import Config
from src.core.isin_resolver import ticker_to_isin


class PortfolioEngine:

    def __init__(self):
        self.base_url = "https://api.ig.com/gateway/deal"
        self.api_key = Config.require("IG_API_KEY")
        self.username = Config.require("IG_USERNAME")
        self.password = Config.require("IG_PASSWORD")
        self.cst = None
        self.xst = None

    # ----------------------------------------------------
    # Authentication
    # ----------------------------------------------------
    def login(self):
        url = f"{self.base_url}/session"
        payload = {"identifier": self.username, "password": self.password}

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

    def _headers(self):
        return {
            "X-IG-API-KEY": self.api_key,
            "CST": self.cst,
            "X-SECURITY-TOKEN": self.xst,
            "Accept": "application/json"
        }

    # ----------------------------------------------------
    # Fetch IG open positions
    # ----------------------------------------------------
    def fetch_positions(self):
        url = f"{self.base_url}/positions"
        r = requests.get(url, headers=self._headers())

        if r.status_code != 200:
            raise Exception(f"Failed to fetch IG positions: {r.text}")

        return r.json().get("positions", [])

    # ----------------------------------------------------
    # Enrichment helpers (ISIN-first)
    # ----------------------------------------------------
    def _epic_to_isin(self, epic):
        row = db.fetch_one(
            "SELECT ticker FROM symbol_alias WHERE ig_epic = %s LIMIT 1",
            (epic,)
        )
        if not row:
            return None
        return ticker_to_isin(row["ticker"])

    def _get_qscore(self, isin):
        row = db.fetch_one(
            """
            SELECT composite_qscore
            FROM qscore_computed
            WHERE isin = %s
            ORDER BY fiscal_date DESC
            LIMIT 1
            """,
            (isin,)
        )
        return row["composite_qscore"] if row else None

    def _get_strategy_score(self, isin):
        row = db.fetch_one(
            """
            SELECT score
            FROM strategy_events_raw
            WHERE isin = %s
            ORDER BY timestamp DESC
            LIMIT 1
            """,
            (isin,)
        )
        return row["score"] if row else None

    def _get_universes(self, isin):
        rows = db.fetch_all(
            """
            SELECT universe_name
            FROM universe_cache
            WHERE isin = %s
            """,
            (isin,)
        )
        return [r["universe_name"] for r in rows]

    # ----------------------------------------------------
    # Main routine — ISIN-first rewrite
    # ----------------------------------------------------
    def sync_portfolio(self):
        self.login()

        ig_positions = self.fetch_positions()
        now = datetime.datetime.utcnow()

        # wipe enriched live table
        db.execute("DELETE FROM portfolio_positions_enriched", ())

        for p in ig_positions:

            pos = p["position"]
            market = p["market"]

            epic = market.get("epic")

            # core identity resolved here
            isin = self._epic_to_isin(epic)

            qscore = self._get_qscore(isin) if isin else None
            strategy_score = self._get_strategy_score(isin) if isin else None
            universes = self._get_universes(isin) if isin else []

            size = float(pos.get("size", 0))
            open_level = float(pos.get("openLevel", 0))
            current_level = float(market.get("bid", 0))
            profit = float(pos.get("profitLoss", 0))
            direction = pos.get("direction")
            deal_id = pos.get("dealId")

            # live enriched row
            db.execute(
                """
                INSERT INTO portfolio_positions_enriched (
                    isin,
                    epic,
                    deal_id,
                    direction,
                    size,
                    open_level,
                    current_level,
                    profit,
                    qscore,
                    strategy_score,
                    universes
                )
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    isin,
                    epic,
                    deal_id,
                    direction,
                    size,
                    open_level,
                    current_level,
                    profit,
                    qscore,
                    strategy_score,
                    universes
                )
            )

            # append historic snapshot
            db.execute(
                """
                INSERT INTO portfolio_positions (
                    isin,
                    epic,
                    deal_id,
                    direction,
                    size,
                    open_level,
                    current_level,
                    profit,
                    qscore,
                    strategy_score,
                    timestamp
                )
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    isin,
                    epic,
                    deal_id,
                    direction,
                    size,
                    open_level,
                    current_level,
                    profit,
                    qscore,
                    strategy_score,
                    now
                )
            )

        return {"positions_synced": len(ig_positions)}
