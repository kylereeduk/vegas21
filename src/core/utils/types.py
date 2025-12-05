# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: types.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Utility: Type Helpers
- Coercion helpers
- Safe numeric converters
- Boolean parsing
"""

def to_int(value, default=None):
    try:
        return int(value)
    except Exception:
        return default

def to_float(value, default=None):
    try:
        return float(value)
    except Exception:
        return default

def to_bool(value):
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    return str(value).strip().lower() in {'1','true','yes','y'}
