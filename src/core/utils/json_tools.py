# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: json_tools.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Utility: JSON Helpers
- Safe serialization
- Compact dumps for logs
- Pretty dumps for reports
"""

import json
from datetime import datetime, date

def _default(o):
    if isinstance(o, (datetime, date)):
        return o.isoformat()
    return str(o)

def dumps(data, pretty: bool = False):
    if pretty:
        return json.dumps(data, default=_default, indent=4, sort_keys=True)
    return json.dumps(data, default=_default, separators=(',', ':'))

def loads(s: str):
    return json.loads(s)
