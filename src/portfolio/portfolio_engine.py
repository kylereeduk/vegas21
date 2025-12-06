# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: portfolio_engine.py | Version: 2.1

import json
import requests
import datetime
import src.core.database as db
from src.core.config import Config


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

        data = r.json()
        return data.get("positions", [])

    # ----------------------------------------------------
    # Enrichment helpers
    # ----------------------------------------------------
    def _epic_to_ticker(self, epic):
        row = db.fetch_one(
            "SELECT ticker FROM symbol_alias WHERE ig_epic = %s",
            (epic,)
        )
        return row["ticker"] if row else None

    def _get_qscore(self, ticker):
        row = db.fetch_one(
            """
            SELECT composite_qscore
            FROM qscore_computed
            WHERE ticker = %s
            ORDER BY fiscal_date DESC
            LIMIT 1
            """,
            (ticker,)
        )
        return row["composite_qscore"] if row else None

    def _get_strategy_score(self, ticker):
        row = db.fetch_one(
            """
            SELECT score
            FROM strategy_events_raw
            WHERE ticker = %s
            ORDER BY timestamp DESC
            LIMIT 1
            """,
            (ticker,)
        )
        return row["score"] if row else None

    def _get_universes(self, ticker):
        rows = db.fetch_all(
            """
            SELECT universe_name
            FROM universe_cache
            WHERE ticker = %s
            """,
            (ticker,)
        )
        return [r["universe_name"] for r in rows]

    # ----------------------------------------------------
    # Main routine
    # ----------------------------------------------------
    def sync_portfolio(self):
        """
        1. Login to IG
        2. Fetch open positions
        3. Wipe portfolio_positions_enriched
        4. Insert enriched live positions
        5. Append snapshot to portfolio_positions (history)
        """
        self.login()

        ig_positions = self.fetch_positions()
        now = datetime.datetime.utcnow()

        # ----------------------------------------------------
        # Wipe enriched table
        # ----------------------------------------------------
        db.execute("DELETE FROM portfolio_positions_enriched", ())

        # ----------------------------------------------------
        # Process each IG position
        # ----------------------------------------------------
        for p in ig_positions:

            # IG structure:
            # p["position"]["dealId"]
            # p["market"]["epic"]
            pos = p["position"]
            market = p["market"]

            epic = market.get("epic")
            ticker = self._epic_to_ticker(epic)

            # still track position even if no ticker → symbol_alias incomplete
            qscore = self._get_qscore(ticker) if ticker else None
            strategy_score = self._get_strategy_score(ticker) if ticker else None
            universes = self._get_universes(ticker) if ticker else []

            size = float(pos.get("size", 0))
            direction = pos.get("direction")
            open_level = float(pos.get("openLevel", 0))
            current_level = float(market.get("bid", 0))
            profit = float(pos.get("profitLoss", 0))

            # ----------------------------------------------------
            # Insert LIVE snapshot → portfolio_positions_enriched
            # ----------------------------------------------------
            db.execute(
                """
                INSERT INTO portfolio_positions_enriched (
                    ticker,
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
                    ticker,
                    epic,
                    pos.get("dealId"),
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

            # ----------------------------------------------------
            # Append historical snapshot → portfolio_positions
            # ----------------------------------------------------
            db.execute(
                """
                INSERT INTO portfolio_positions (
                    ticker,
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
                    ticker,
                    epic,
                    pos.get("dealId"),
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
