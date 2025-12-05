# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: lambda_ingestion_router.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Lambda: Ingestion Router
- Receives SQS or EventBridge triggers
- Determines ingestion lane (daily, intraday, fundamentals)
- Dispatches work to lane-specific Lambdas
"""

import json
import boto3
from vegas21.src.core.logging import log
from vegas21.src.core.config import Config

sqs = boto3.client('sqs')

QUEUE_DAILY = Config.get('QUEUE_DAILY')
QUEUE_INTRADAY = Config.get('QUEUE_INTRADAY')
QUEUE_FUNDAMENTALS = Config.get('QUEUE_FUNDAMENTALS')

def handler(event, context):
    log('router_event_received', raw=event)

    for record in event.get('Records', []):
        body = json.loads(record.get('body', '{}'))
        ticker = body.get('ticker')
        lane = body.get('lane')

        if lane == 'daily':
            target = QUEUE_DAILY
        elif lane == 'intraday':
            target = QUEUE_INTRADAY
        elif lane == 'fundamentals':
            target = QUEUE_FUNDAMENTALS
        else:
            log('router_invalid_lane', ticker=ticker, lane=lane)
            continue

        sqs.send_message(QueueUrl=target, MessageBody=json.dumps(body))
        log('router_dispatched', ticker=ticker, lane=lane, queue=target)

    return {'status': 'ok'}
