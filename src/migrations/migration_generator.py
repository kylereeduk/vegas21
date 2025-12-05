# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: migration_generator.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Migration Generator
- Auto-creates sequential SQL migration files
- Ensures numbering continuity
- Enforces Vegas naming standards
"""

import os
from datetime import datetime
from vegas21.src.core.logging import log

MIGRATIONS_DIR = 'migrations'

def _next_number():
    files = [f for f in os.listdir(MIGRATIONS_DIR) if f.endswith('.sql') and f[:3].isdigit()]
    if not files:
        return 1
    nums = sorted(int(f[:3]) for f in files)
    return nums[-1] + 1

def create_migration(name: str):
    n = _next_number()
    fname = f"{n:03d}_{name}.sql"
    path = os.path.join(MIGRATIONS_DIR, fname)

    with open(path, 'w') as f:
        f.write(f"-- Migration {n}: {name}\n-- Created {datetime.utcnow().isoformat()}Z\n\n")

    log('migration_generated', file=fname)
    return path
