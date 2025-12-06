# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: alert_engine.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Alert Engine
- Writes alerts into Neon
- Forwards critical alerts to AWS SNS
"""


# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: alerts_engine.py | Version: 2.1

import src.core.database as db
import datetime
import json


# ------------------------------------
# Strategy threshold classification
# ------------------------------------
def classify_signal(score: float):
    if score is None:
        return None
    if score > 70:
        return "STRONG_BUY"
    if score > 55:
        return "BUY"
    if score < 30:
        return "STRONG_SELL"
    if score < 45:
        return "SELL"
    return "HOLD"


# ------------------------------------
# Utility: write alert event
# ------------------------------------
def _write_alert(ticker, event_type, severity, message, details=None):
    db.execute(
        """
        INSERT INTO alert_events (ticker, event_type, severity, message, details)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (ticker, event_type, severity, message, json.dumps(details or {}))
    )


# ------------------------------------
# Main alert processor per ticker
# ------------------------------------
def process_alerts_for_ticker(ticker: str):
    """
    Called by supervisor after strategy_compute and portfolio_sync.
    Evaluates 3 domains of alerts:
       1) Strategy threshold crossings
       2) QScore change > 5
       3) Portfolio open/close/size/PnL alerts
    """

    # -----------------------------------
    # 1) STRATEGY THRESHOLD CROSSINGS
    # -----------------------------------
    strat_rows = db.fetch_all(
        """
        SELECT score, timestamp
        FROM strategy_events_raw
        WHERE ticker = %s
        ORDER BY timestamp DESC
        LIMIT 2
        """,
        (ticker,)
    )

    if len(strat_rows) == 2:
        current = strat_rows[0]["score"]
        previous = strat_rows[1]["score"]

        signal_now = classify_signal(current)
        signal_prev = classify_signal(previous)

        if signal_now != signal_prev:
            if signal_now != "HOLD":
                _write_alert(
                    ticker,
                    event_type=signal_now,
                    severity="HIGH" if signal_now in ("STRONG_BUY", "STRONG_SELL") else "MEDIUM",
                    message=f"{ticker} changed from {signal_prev} → {signal_now}",
                    details={"previous": previous, "current": current}
                )

    # -----------------------------------
    # 2) QSCORE CHANGE ALERT
    # -----------------------------------
    qrows = db.fetch_all(
        """
        SELECT composite_qscore
        FROM qscore_computed
        WHERE ticker = %s
        ORDER BY fiscal_date DESC
        LIMIT 2
        """,
        (ticker,)
    )

    if len(qrows) == 2:
        q_now = qrows[0]["composite_qscore"]
        q_prev = qrows[1]["composite_qscore"]
        delta = abs(q_now - q_prev)

        if delta > 5:
            _write_alert(
                ticker,
                event_type="QSCORE_CHANGE",
                severity="MEDIUM",
                message=f"QScore shifted by {delta:.1f} points",
                details={"previous": q_prev, "current": q_now, "delta": delta}
            )

    # -----------------------------------
    # 3) PORTFOLIO ALERTS
    # -----------------------------------
    # Live snapshot
    live = db.fetch_all(
        """
        SELECT deal_id, size, profit
        FROM portfolio_positions_enriched
        WHERE ticker = %s
        """,
        (ticker,)
    )

    # Historical last snapshot containing this ticker
    hist = db.fetch_all(
        """
        SELECT deal_id, size, profit
        FROM portfolio_positions
        WHERE ticker = %s
        ORDER BY timestamp DESC
        LIMIT 20
        """,
        (ticker,)
    )

    # Build lookup maps
    live_map = {r["deal_id"]: r for r in live}
    hist_map = {r["deal_id"]: r for r in hist}

    # A) New positions
    for deal in live_map:
        if deal not in hist_map:
            _write_alert(
                ticker,
                event_type="POSITION_OPEN",
                severity="MEDIUM",
                message=f"Opened new position {deal}",
                details={"deal_id": deal}
            )

    # B) Closed positions
    for deal in hist_map:
        if deal not in live_map:
            _write_alert(
                ticker,
                event_type="POSITION_CLOSED",
                severity="MEDIUM",
                message=f"Closed position {deal}",
                details={"deal_id": deal}
            )

    # C) Resized positions
    for deal, lrow in live_map.items():
        if deal in hist_map:
            old_size = float(hist_map[deal]["size"])
            new_size = float(lrow["size"])
            if old_size > 0:
                change = abs(new_size - old_size) / old_size
                if change > 0.2:
                    _write_alert(
                        ticker,
                        event_type="POSITION_RESIZED",
                        severity="LOW",
                        message=f"Position {deal} size changed by {change*100:.1f}%",
                        details={"old_size": old_size, "new_size": new_size}
                    )

    # D/E) PnL Alerts
    for deal, lrow in live_map.items():
        profit = float(lrow["profit"])
        if profit < -5:
            _write_alert(
                ticker,
                event_type="LOSS_ALERT",
                severity="HIGH",
                message=f"Unrealized loss alert: {profit}",
                details={"deal_id": deal}
            )
        elif profit > 5:
            _write_alert(
                ticker,
                event_type="GAIN_ALERT",
                severity="MEDIUM",
                message=f"Unrealized gain alert: {profit}",
                details={"deal_id": deal}
            )

    return {"ticker": ticker, "alerts_processed": True}




#import boto3
#from src.core.database import execute
#from src.core.logging import log
#from src.core.config import Config
#
#sns = boto3.client('sns')
#SNS_TOPIC = Config.get('SNS_ALERTS_TOPIC')
#
#def send_alert(level: str, message: str, meta: dict = None):
#    meta = meta or {}
#    execute(
#        "INSERT INTO alerts (level, message, meta, ts) VALUES (%s,%s,%s,NOW())",
#        (level, message, str(meta)),
#    )
#    log('alert_recorded', level=level, message=message)
#
 #   if level.lower() == 'critical' and SNS_TOPIC:
#        sns.publish(TopicArn=SNS_TOPIC, Message=message)
#        log('alert_sns_sent', message=message)
#
#    return {'status': 'sent', 'level': level}
