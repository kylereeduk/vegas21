# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: lambda_ingestion_router.py | Version: 2.2 (ISIN-first)

"""
Lambda: Ingestion Router (ISIN-first)
- Receives SQS or EventBridge triggers
- Expects: { "isin": "...", "lane": "daily|intraday|fundamentals" }
- Routes message to appropriate ingestion queue
"""

import json
import boto3
from src.core.logging import log
from src.core.config import Config

sqs = boto3.client("sqs")

QUEUE_DAILY         = Config.get("QUEUE_DAILY")
QUEUE_INTRADAY      = Config.get("QUEUE_INTRADAY")
QUEUE_FUNDAMENTALS  = Config.get("QUEUE_FUNDAMENTALS")


def handler(event, context):
    log("router_event_received", raw=event)

    for record in event.get("Records", []):
        body = json.loads(record.get("body", "{}"))
        isin = body.get("isin")
        lane = body.get("lane")

        if not isin:
            log("router_error", reason="missing_isin", body=body)
            continue

        # Route lane → queue
        if lane == "daily":
            queue = QUEUE_DAILY
        elif lane == "intraday":
            queue = QUEUE_INTRADAY
        elif lane == "fundamentals":
            queue = QUEUE_FUNDAMENTALS
        else:
            log("router_invalid_lane", isin=isin, lane=lane)
            continue

        # Dispatch to target queue
        sqs.send_message(QueueUrl=queue, MessageBody=json.dumps(body))

        log("router_dispatched", isin=isin, lane=lane, queue=queue)

    return {"status": "ok"}
