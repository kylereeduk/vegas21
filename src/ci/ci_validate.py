# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: ci_validate.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
CI Validator
- Validates module imports
- Checks migration ordering
- Ensures required directories exist
"""

import os
import importlib
from vegas21.src.core.logging import log

REQUIRED_DIRS = [
    'src/core',
    'src/services',
    'src/supervisors',
    'src/strategy',
    'src/backfill',
    'src/qscore',
    'src/reports',
    'migrations'
]

def check_dirs():
    missing = [d for d in REQUIRED_DIRS if not os.path.isdir(d)]
    return missing

def check_imports():
    try:
        importlib.import_module('vegas21.src.core')
        importlib.import_module('vegas21.src.services')
        return []
    except Exception as e:
        return [str(e)]

def check_migrations():
    if not os.path.isdir('migrations'):
        return ['migrations directory missing']
    files = [f for f in os.listdir('migrations') if f.endswith('.sql')]
    nums = [int(f[:3]) for f in files if f[:3].isdigit()]
    if nums != sorted(nums):
        return ['migration numbering incorrect']
    return []

def validate():
    dirs = check_dirs()
    imports = check_imports()
    migrations = check_migrations()
    issues = dirs + imports + migrations
    log('ci_validate_checks', issues=issues)
    return issues
