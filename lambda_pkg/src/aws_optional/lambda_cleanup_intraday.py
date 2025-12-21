# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: lambda_cleanup_intraday.py | Version: 2.2 (ISIN-first)

import json
from src.core.database import execute
from src.core.logging import log

def handler(event, context):
    """
    Cleanup intraday_prices older than X days.
    intraday_prices schema uses:
        isin
        date        <-- timestamp of candle
        interval
        open/high/low/close/volume
    """
    days = event.get("days", 10)

    execute(
        """
        DELETE FROM intraday_prices
        WHERE date < NOW() - INTERVAL '%s days'
        """ % days
    )

    log("cleanup_intraday_complete", days=days)
    return {"status": "ok", "days": days}
