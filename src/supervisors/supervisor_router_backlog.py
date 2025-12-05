# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: supervisor_router_backlog.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Supervisor Agent: Router Backlog Monitor
- Checks SQS queues for ingestion backlog
- Alerts when lanes are congested
"""

import boto3
from vegas21.src.core.config import Config
from vegas21.src.core.logging import log

sqs = boto3.client('sqs')

QUEUE_DAILY = Config.get('QUEUE_DAILY')
QUEUE_INTRADAY = Config.get('QUEUE_INTRADAY')
QUEUE_FUNDAMENTALS = Config.get('QUEUE_FUNDAMENTALS')

def _queue_length(url):
    attrs = sqs.get_queue_attributes(QueueUrl=url, AttributeNames=['ApproximateNumberOfMessages'])
    return int(attrs['Attributes'].get('ApproximateNumberOfMessages', 0))

def run():
    daily = _queue_length(QUEUE_DAILY)
    intra = _queue_length(QUEUE_INTRADAY)
    funda = _queue_length(QUEUE_FUNDAMENTALS)

    log('supervisor_router_backlog', daily=daily, intraday=intra, fundamentals=funda)

    return {
        'daily': daily,
        'intraday': intra,
        'fundamentals': funda,
    }
