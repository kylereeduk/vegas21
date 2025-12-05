# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: alert_rules.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Alert Rules
- Quota alerts
- Backlog alerts
- Integrity alerts
- IG health alerts
"""

def quota_rule(data):
    if data.get('status') == 'error':
        return ('critical', 'FMP quota or latency failure', data)
    if data.get('latency', 0) > 2:
        return ('warning', 'High FMP latency', data)
    return None

def backlog_rule(data):
    if data.get('daily', 0) > 500:
        return ('critical', 'Daily queue backlog high', data)
    if data.get('intraday', 0) > 2000:
        return ('critical', 'Intraday queue backlog high', data)
    return None

def integrity_rule(ok):
    if ok.get('status') == 'error':
        return ('critical', 'Data integrity failure', ok)
    return None

def ig_health_rule(data):
    if data.get('ig') != 'ok':
        return ('critical', 'IG login failure', data)
    return None
