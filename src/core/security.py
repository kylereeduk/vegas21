# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: security.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Security Module
- Implements Guru NMI Protocol v1.0
- Sanitises sensitive keys
- Redacts secrets before logging
- Blocks unsafe outputs
"""

from typing import Any, Dict
from .logging import log

SENSITIVE_KEYS = {
    'api_key', 'apikey', 'fmp_api_key', 'neon_key', 'password', 'secret', 'token'
}

class Security:
    @staticmethod
    def redact(data: Dict[str, Any]) -> Dict[str, Any]:
        out = {}
        for k, v in data.items():
            if any(key in k.lower() for key in SENSITIVE_KEYS):
                out[k] = '***REDACTED***'
            else:
                out[k] = v
        return out

    @staticmethod
    def nmi_check(data: Dict[str, Any]):
        # Trigger NMI if sensitive data leaks
        for k in data.keys():
            if any(key in k.lower() for key in SENSITIVE_KEYS):
                log('nmi_trigger', field=k)
                raise RuntimeError(f'NMI BLOCK: Sensitive field detected: {k}')

    @staticmethod
    def safe_log(event: str, **fields):
        redacted = Security.redact(fields)
        log(event, **redacted)
