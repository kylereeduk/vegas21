# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: alert_engine.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Alert Engine
- Writes alerts into Neon
- Forwards critical alerts to AWS SNS
"""

import boto3
from vegas21.src.core.database import execute
from vegas21.src.core.logging import log
from vegas21.src.core.config import Config

sns = boto3.client('sns')
SNS_TOPIC = Config.get('SNS_ALERTS_TOPIC')

def send_alert(level: str, message: str, meta: dict = None):
    meta = meta or {}
    execute(
        "INSERT INTO alerts (level, message, meta, ts) VALUES (%s,%s,%s,NOW())",
        (level, message, str(meta)),
    )
    log('alert_recorded', level=level, message=message)

    if level.lower() == 'critical' and SNS_TOPIC:
        sns.publish(TopicArn=SNS_TOPIC, Message=message)
        log('alert_sns_sent', message=message)

    return {'status': 'sent', 'level': level}
