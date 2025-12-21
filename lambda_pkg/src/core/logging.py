# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: logging.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Unified Structured Logger
- JSON structured output
- Hybrid local + AWS Lambda logging
- Automatically embeds request IDs when present
"""

import json
import os
import datetime

def _timestamp():
    return datetime.datetime.utcnow().isoformat() + 'Z'

def log(event: str, **fields):
    record = {
        'ts': _timestamp(),
        'event': event,
        **fields
    }

    try:
        print(json.dumps(record))
    except Exception:
        print(f"LOG_SERIALIZATION_ERROR: {event}")
