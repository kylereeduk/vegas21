# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: migration_applier.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Migration Applier
- CLI wrapper around the core migration_manager
- Applies pending migrations
"""

from vegas21.src.core.migration_manager import run_migrations
from vegas21.src.core.logging import log

def apply():
    res = run_migrations()
    log('migrations_applied', **res)
    return res
