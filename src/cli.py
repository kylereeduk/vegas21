# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: cli.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 CLI Dispatcher
- Maps commands to engines
- backfill, qscore, health, export, strategy test
"""

import sys
from vegas21.src.backfill.backfill_engine import run as backfill_run
from vegas21.src.qscore.qscore_engine import run as qscore_run
from vegas21.src.supervisors.supervisor_health import run as health_run
from vegas21.src.reports.s3_report_writer import write_portfolio
from vegas21.src.strategy.strategy_engine import process_signal
from vegas21.src.core.logging import log

def run_cli():
    if len(sys.argv) < 2:
        print('Usage: python main.py <command> [args]')
        return

    cmd = sys.argv[1]

    if cmd == 'backfill':
        ticker = sys.argv[2]
        years = int(sys.argv[3]) if len(sys.argv) > 3 else 5
        print(backfill_run(ticker, years))

    elif cmd == 'qscore':
        ticker = sys.argv[2]
        print(qscore_run(ticker))

    elif cmd == 'health':
        print(health_run())

    elif cmd == 'export_portfolio':
        print(write_portfolio())

    elif cmd == 'strategy_test':
        payload = sys.argv[2]
        print(process_signal(eval(payload)))

    else:
        print(f'Unknown command: {cmd}')
        log('cli_unknown_command', cmd=cmd)
