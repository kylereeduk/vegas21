# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: lambda_health_check.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

import json
import boto3
from vegas21.src.core.database import fetch_one
from vegas21.src.core.logging import log
from vegas21.src.services.fmp_client import get_quote
from vegas21.src.services.ig_api import IGClient

def handler(event, context):
    results = {}

    # Neon
    try:
        fetch_one("SELECT 1 AS ok")
        results['neon'] = 'ok'
    except Exception as e:
        results['neon'] = str(e)

    # FMP
    try:
        get_quote('AAPL')
        results['fmp'] = 'ok'
    except Exception as e:
        results['fmp'] = str(e)

    # IG
    try:
        IGClient()  # login
        results['ig'] = 'ok'
    except Exception as e:
        results['ig'] = str(e)

    log('lambda_health_check', results=results)
    return results
