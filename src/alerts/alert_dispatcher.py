# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: alert_dispatcher.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Alert Dispatcher
- Applies alert rules to supervisor outputs
- Sends alerts through alert_engine
"""

from vegas21.src.alerts.alert_rules import quota_rule, backlog_rule, integrity_rule, ig_health_rule
from vegas21.src.alerts.alert_engine import send_alert
from vegas21.src.core.logging import log

def dispatch(supervisor_name: str, data: dict):
    rules = [quota_rule, backlog_rule, integrity_rule, ig_health_rule]
    for rule in rules:
        result = rule(data)
        if result:
            level, message, meta = result
            send_alert(level, f"{supervisor_name}: {message}", meta)
            log('alert_dispatched', supervisor=supervisor_name, level=level)
            return {'status': 'alert_sent', 'level': level}

    return {'status': 'ok'}
