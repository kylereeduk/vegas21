# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: s3_export.py | Version: 2.2 (ISIN-first)

import json
import boto3
import datetime
import src.core.database as db
from src.core.config import Config


class S3Exporter:

    def __init__(self):
        self.bucket = Config.require("AWS_S3_BUCKET")
        self.region = Config.require("AWS_REGION")

        self.client = boto3.client(
            "s3",
            aws_access_key_id=Config.require("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=Config.require("AWS_SECRET_ACCESS_KEY"),
            region_name=self.region
        )

    # ---------------------------------------------------------
    # INTERNAL UPLOAD
    # ---------------------------------------------------------
    def _upload(self, key: str, payload: dict):
        body = json.dumps(payload, indent=2)
        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=body,
            ContentType="application/json"
        )
        return {"uploaded_to": key}

    # ---------------------------------------------------------
    # 1) PORTFOLIO REPORT  (ISIN-first)
    # neon table: portfolio_positions_enriched
    # ---------------------------------------------------------
    def build_portfolio_report(self):

        rows = db.fetch_all(
            """
            SELECT
                isin,
                epic,
                deal_id,
                direction,
                size,
                level,
                exposure,
                profit,
                timestamp
            FROM portfolio_positions_enriched
            ORDER BY timestamp DESC
            """
        )

        return {
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "positions": rows
        }

    # ---------------------------------------------------------
    # 2) STRATEGY REPORT  (ISIN-first)
    # neon table: strategy_events_raw
    # ---------------------------------------------------------
    def build_strategy_report(self):

        rows = db.fetch_all(
            """
            SELECT isin, score, timestamp
            FROM strategy_events_raw
            WHERE timestamp >= NOW() - interval '1 day'
            ORDER BY timestamp DESC
            """
        )

        def classify(s):
            if s > 70: return "STRONG_BUY"
            if s > 55: return "BUY"
            if s < 30: return "STRONG_SELL"
            if s < 45: return "SELL"
            return "HOLD"

        signals = [
            {
                "isin": r["isin"],
                "score": r["score"],
                "signal": classify(r["score"]),
                "timestamp": r["timestamp"]
            }
            for r in rows
        ]

        return {
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "signals": signals
        }

    # ---------------------------------------------------------
    # 3) NARRATIVE REPORT  (ISIN-first)
    # neon table: narratives
    # ---------------------------------------------------------
    def build_narratives_report(self):

        row = db.fetch_one(
            """
            SELECT narrative_date, headline, body, details
            FROM narratives
            ORDER BY narrative_date DESC
            LIMIT 1
            """
        )

        if not row:
            return {
                "timestamp": datetime.datetime.utcnow().isoformat(),
                "headline": "No narratives available",
                "body": "",
                "details": {}
            }

        return {
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "headline": row["headline"],
            "body": row["body"],
            "details": row["details"]
        }

    # ---------------------------------------------------------
    # MASTER EXPORTER
    # ---------------------------------------------------------
    def run_export(self):

        date = datetime.date.today().isoformat()
        folder = f"vegas/reports/{date}/"

        portfolio_payload  = self.build_portfolio_report()
        strategy_payload   = self.build_strategy_report()
        narrative_payload  = self.build_narratives_report()

        out = {
            "portfolio":  self._upload(folder + "report_portfolio.json",   portfolio_payload),
            "strategy":   self._upload(folder + "report_strategy.json",    strategy_payload),
            "narratives": self._upload(folder + "report_narratives.json",  narrative_payload),
        }

        return out
