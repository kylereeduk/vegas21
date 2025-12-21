# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: __init__.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Utility package init for Vegas 2.1
- Exposes common helper modules
"""

from .dates import utc_now, to_utc, parse_date, daterange
from .retry import retry
from .json_tools import dumps, loads
from .strings import safe_str, trim, normalise, slugify
from .types import to_int, to_float, to_bool
