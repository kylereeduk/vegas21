# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: lint_runner.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Lint Runner
- Runs flake8 + black
- Ensures GK-Seal present
"""

import os
import subprocess
from vegas21.src.core.logging import log

ROOT = '.'
SEAL = 'Guru Codex Seal v1.0'

def check_seal(path):
    with open(path, 'r', errors='ignore') as f:
        head = f.read(300)
        return SEAL in head

def run():
    missing = []
    for root, _, files in os.walk(ROOT):
        for f in files:
            if f.endswith('.py'):
                p = os.path.join(root, f)
                if not check_seal(p):
                    missing.append(p)

    if missing:
        log('lint_missing_seal', files=missing)

    subprocess.run(['flake8', ROOT])
    subprocess.run(['black', ROOT])

    log('lint_runner_complete', missing=len(missing))
    return {'missing_seal': missing}
