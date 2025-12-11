# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: alert_engine.py | Version: 2.2 (ISIN-first)

"""
Alert Engine (ISIN-first)
Three alert domains:
  1) Strategy threshold crossings
  2) QScore changes > 5
  3) Portfolio events (open/close/resize/PnL)
Writes into alert_events (ISIN-based).
"""

import json
import datetime
import src.core.database as db
from src.core.logging import log


# ---------------------------------------------------------
# SIGNAL CLASSIFICATION
# ---------------------------------------------------------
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


# ---------------------------------------------------------
# Write alert (ISIN-first)
# ---------------------------------------------------------
def _write_alert(isin, event_type, severity, message, details=None):
    db.execute(
        """
        INSERT INTO alert_events (isin, event_type, severity, message, details, ts)
        VALUES (%s,%s,%s,%s,%s,NOW())
        """,
        (isin, event_type, severity, message, json.dumps(details or {}))
    )


# ---------------------------------------------------------
# Main processor for one ISIN
# ---------------------------------------------------------
def process_alerts_for_isin(isin: str):
    log("alert_engine_start", isin=isin)

    # -----------------------------------------------------
    # 1) STRATEGY THRESHOLD ALERTS
    # -----------------------------------------------------
    strat = db.fetch_all(
        """
        SELECT score, timestamp
        FROM strategy_events_raw
        WHERE isin = %s
        ORDER BY timestamp DESC
        LIMIT 2
        """,
        (isin,)
    )

    if len(strat) == 2:
        cur = strat[0]["score"]
        prev = strat[1]["score"]

        s_now = classify_signal(cur)
        s_prev = classify_signal(prev)

        if s_now != s_prev:
            _write_alert(
                isin,
                event_type="STRATEGY_SIGNAL",
                severity="HIGH" if s_now in ("STRONG_BUY", "STRONG_SELL") else "MEDIUM",
                message=f"{isin}: strategy moved {s_prev} → {s_now}",
                details={"previous": prev, "current": cur}
            )

    # -----------------------------------------------------
    # 2) QSCORE CHANGE > 5
    # -----------------------------------------------------
    qrows = db.fetch_all(
        """
        SELECT composite_qscore
        FROM qscore_computed
        WHERE isin = %s
        ORDER BY fiscal_date DESC
        LIMIT 2
        """,
        (isin,)
    )

    if len(qrows) == 2:
        q1 = qrows[0]["composite_qscore"]
        q0 = qrows[1]["composite_qscore"]
        delta = q1 - q0

        if abs(delta) > 5:
            _write_alert(
                isin,
                event_type="QSCORE_CHANGE",
                severity="MEDIUM",
                message=f"{isin}: QScore changed {q0} → {q1}",
                details={"previous": q0, "current": q1, "delta": delta}
            )

    # -----------------------------------------------------
    # 3) PORTFOLIO ALERTS (ISIN-first)
    # -----------------------------------------------------

    # Live enriched view
    live = db.fetch_all(
        """
        SELECT deal_id, size, profit
        FROM portfolio_positions_enriched
        WHERE isin = %s
        """,
        (isin,)
    )

    # Latest historical snapshots
    hist = db.fetch_all(
        """
        SELECT deal_id, size, profit
        FROM portfolio_positions
        WHERE isin = %s
        ORDER BY timestamp DESC
        LIMIT 20
        """,
        (isin,)
    )

    live_map = {r["deal_id"]: r for r in live}
    hist_map = {r["deal_id"]: r for r in hist}

    # A) Position opened
    for deal in live_map:
        if deal not in hist_map:
            _write_alert(
                isin,
                event_type="POSITION_OPEN",
                severity="MEDIUM",
                message=f"{isin}: opened position {deal}",
                details={"deal_id": deal}
            )

    # B) Position closed
    for deal in hist_map:
        if deal not in live_map:
            _write_alert(
                isin,
                event_type="POSITION_CLOSED",
                severity="MEDIUM",
                message=f"{isin}: closed position {deal}",
                details={"deal_id": deal}
            )

    # C) Position resized > 20%
    for deal, l in live_map.items():
        if deal in hist_map:
            old = float(hist_map[deal]["size"])
            new = float(l["size"])
            if old > 0:
                change = abs(new - old) / old
                if change > 0.2:
                    _write_alert(
                        isin,
                        event_type="POSITION_RESIZED",
                        severity="LOW",
                        message=f"{isin}: position {deal} resized by {change*100:.1f}%",
                        details={"old": old, "new": new}
                    )

    # D) PnL alerts
    for deal, l in live_map.items():
        profit = float(l["profit"])
        if profit < -5:
            _write_alert(
                isin,
                event_type="LOSS_ALERT",
                severity="HIGH",
                message=f"{isin}: loss alert {profit}",
                details={"deal_id": deal}
            )
        elif profit > 5:
            _write_alert(
                isin,
                event_type="GAIN_ALERT",
                severity="MEDIUM",
                message=f"{isin}: gain alert {profit}",
                details={"deal_id": deal}
            )

    return {"isin": isin, "alerts_processed": True}
