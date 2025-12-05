# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: strings.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Utility: String Helpers
- Safe trimming
- Normalisation
- Slug generation
"""

import re

def safe_str(value) -> str:
    return '' if value is None else str(value)

def trim(value: str) -> str:
    return safe_str(value).strip()

def normalise(value: str) -> str:
    return re.sub(r'\s+', ' ', trim(value)).lower()

def slugify(value: str) -> str:
    v = normalise(value)
    v = re.sub(r'[^a-z0-9]+', '-', v)
    return v.strip('-')
