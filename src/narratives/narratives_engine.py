# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.2 | File: narratives_engine.py | Version: 2.2 (ISIN-first)

import src.core.database as db
import datetime
import json


def _classify_signal(score):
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


def generate_daily_narrative():
    """
    Creates a single daily narrative summarizing:
    - strategy signal changes
    - qscore changes > 5
    - portfolio openings/closings/resizes/PnL alerts
    (ISIN-first version)
    """

    today = datetime.date.today()
    details = {
        "strategy_changes": [],
        "qscore_changes": [],
        "portfolio_changes": []
    }

    # -----------------------------------------------------
    # 1. STRATEGY MOVEMENTS TODAY (ISIN-first)
    # -----------------------------------------------------
    isins = db.fetch_all("SELECT DISTINCT isin FROM strategy_events_raw")

    for row in isins:
        isin = row["isin"]

        events = db.fetch_all(
            """
            SELECT score, timestamp
            FROM strategy_events_raw
            WHERE isin = %s
            ORDER BY timestamp DESC
            LIMIT 2
            """,
            (isin,)
        )

        if len(events) == 2:
            now = events[0]["score"]
            prev = events[1]["score"]

            s_now = _classify_signal(now)
            s_prev = _classify_signal(prev)

            if s_now != s_prev:
                details["strategy_changes"].append({
                    "isin": isin,
                    "from": s_prev,
                    "to": s_now,
                    "score_now": now
                })

    # -----------------------------------------------------
    # 2. QSCORE CHANGES > 5 (ISIN-first)
    # -----------------------------------------------------
    isins_q = db.fetch_all("SELECT DISTINCT isin FROM qscore_computed")

    for row in isins_q:
        isin = row["isin"]

        qs = db.fetch_all(
            """
            SELECT composite_qscore
            FROM qscore_computed
            WHERE isin = %s
            ORDER BY fiscal_date DESC
            LIMIT 2
            """,
            (isin,)
        )

        if len(qs) == 2:
            cur = qs[0]["composite_qscore"]
            prev = qs[1]["composite_qscore"]
            delta = cur - prev

            if abs(delta) > 5:
                details["qscore_changes"].append({
                    "isin": isin,
                    "previous": prev,
                    "current": cur,
                    "delta": delta
                })

    # -----------------------------------------------------
    # 3. PORTFOLIO EVENTS TODAY (ISIN-first)
    # -----------------------------------------------------
    live = db.fetch_all("SELECT * FROM portfolio_positions_enriched")
    hist = db.fetch_all(
        """
        SELECT *
        FROM portfolio_positions
        WHERE timestamp >= %s
        """,
        (today,)
    )

    live_map = {r["deal_id"]: r for r in live}
    hist_map = {r["deal_id"]: r for r in hist}

    # A) NEW POSITIONS
    for deal in live_map:
        if deal not in hist_map:
            details["portfolio_changes"].append({
                "event": "OPEN",
                "isin": live_map[deal]["isin"],
                "deal_id": deal,
                "size": float(live_map[deal]["size"])
            })

    # B) CLOSED POSITIONS
    for deal in hist_map:
        if deal not in live_map:
            details["portfolio_changes"].append({
                "event": "CLOSE",
                "isin": hist_map[deal]["isin"],
                "deal_id": deal
            })

    # C) RESIZE + PNL
    for deal, row_live in live_map.items():
        if deal in hist_map:
            row_hist = hist_map[deal]

            old_size = float(row_hist["size"])
            new_size = float(row_live["size"])

            if old_size > 0:
                if abs(new_size - old_size) / old_size > 0.2:
                    details["portfolio_changes"].append({
                        "event": "RESIZE",
                        "isin": row_live["isin"],
                        "deal_id": deal,
                        "old_size": old_size,
                        "new_size": new_size
                    })

            profit = float(row_live["profit"])
            if profit > 5:
                details["portfolio_changes"].append({
                    "event": "GAIN_ALERT",
                    "isin": row_live["isin"],
                    "deal_id": deal,
                    "profit": profit
                })
            elif profit < -5:
                details["portfolio_changes"].append({
                    "event": "LOSS_ALERT",
                    "isin": row_live["isin"],
                    "deal_id": deal,
                    "profit": profit
                })

    # -----------------------------------------------------
    # NARRATIVE TEXT
    # -----------------------------------------------------
    headline_parts = []
    if details["strategy_changes"]:
        headline_parts.append(f"{len(details['strategy_changes'])} strategy changes")
    if details["qscore_changes"]:
        headline_parts.append(f"{len(details['qscore_changes'])} QScore updates")
    if details["portfolio_changes"]:
        headline_parts.append(f"{len(details['portfolio_changes'])} portfolio events")

    headline = " | ".join(headline_parts) or "No significant changes today"

    body_lines = []

    for s in details["strategy_changes"]:
        body_lines.append(
            f"{s['isin']} moved from {s['from']} → {s['to']} (score {s['score_now']:.1f})."
        )

    for q in details["qscore_changes"]:
        body_lines.append(
            f"{q['isin']} QScore changed from {q['previous']} → {q['current']} (Δ {q['delta']:.1f})."
        )

    for p in details["portfolio_changes"]:
        if p["event"] == "OPEN":
            body_lines.append(f"New position opened ({p['isin']}, size {p['size']}).")
        elif p["event"] == "CLOSE":
            body_lines.append(f"Position closed ({p['isin']}).")
        elif p["event"] == "RESIZE":
            body_lines.append(
                f"{p['isin']} resized {p['old_size']} → {p['new_size']}."
            )
        elif p["event"] == "GAIN_ALERT":
            body_lines.append(
                f"{p['isin']} showing strong gain: {p['profit']}."
            )
        elif p["event"] == "LOSS_ALERT":
            body_lines.append(
                f"{p['isin']} showing loss: {p['profit']}."
            )

    body = "\n".join(body_lines) if body_lines else "No notable events today."

    # -----------------------------------------------------
    # INSERT INTO DB (ISIN-first)
    # -----------------------------------------------------
    db.execute(
        """
        INSERT INTO narratives (narrative_date, headline, body, details)
        VALUES (%s, %s, %s, %s)
        """,
        (
            today,
            headline,
            body,
            json.dumps(details)
        )
    )

    return {
        "date": str(today),
        "headline": headline,
        "events_summary": {
            "strategy": len(details["strategy_changes"]),
            "qscore": len(details["qscore_changes"]),
            "portfolio": len(details["portfolio_changes"])
        }
    }
