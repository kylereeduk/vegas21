# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: narratives_engine.py | Version: 2.1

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
    - portfolio openings/closings/scaling/PnL alerts
    """

    today = datetime.date.today()
    details = {
        "strategy_changes": [],
        "qscore_changes": [],
        "portfolio_changes": []
    }

    # -----------------------------------------------------
    # 1. Strategy movements today
    # -----------------------------------------------------
    tickers = db.fetch_all("SELECT DISTINCT ticker FROM strategy_events_raw")

    for t in tickers:
        ticker = t["ticker"]

        rows = db.fetch_all(
            """
            SELECT score, timestamp
            FROM strategy_events_raw
            WHERE ticker = %s
            ORDER BY timestamp DESC
            LIMIT 2
            """,
            (ticker,)
        )

        if len(rows) == 2:
            now = rows[0]["score"]
            prev = rows[1]["score"]

            sig_now = _classify_signal(now)
            sig_prev = _classify_signal(prev)

            if sig_now != sig_prev:
                details["strategy_changes"].append({
                    "ticker": ticker,
                    "from": sig_prev,
                    "to": sig_now,
                    "score_now": now
                })

    # -----------------------------------------------------
    # 2. QScore changes > 5
    # -----------------------------------------------------
    qtickers = db.fetch_all("SELECT DISTINCT ticker FROM qscore_computed")

    for t in qtickers:
        ticker = t["ticker"]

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
            cur = qrows[0]["composite_qscore"]
            prev = qrows[1]["composite_qscore"]
            delta = cur - prev

            if abs(delta) > 5:
                details["qscore_changes"].append({
                    "ticker": ticker,
                    "previous": prev,
                    "current": cur,
                    "delta": delta
                })

    # -----------------------------------------------------
    # 3. Portfolio events today
    # -----------------------------------------------------
    live = db.fetch_all("SELECT * FROM portfolio_positions_enriched")
    hist = db.fetch_all(
        """
        SELECT *
        FROM portfolio_positions
        WHERE timestamp >= %s
        ORDER BY timestamp DESC
        """,
        (today,)
    )

    live_map = {r["deal_id"]: r for r in live}
    hist_map = {r["deal_id"]: r for r in hist}

    # A) openings
    for deal in live_map:
        if deal not in hist_map:
            details["portfolio_changes"].append({
                "event": "OPEN",
                "ticker": live_map[deal]["ticker"],
                "deal_id": deal,
                "size": float(live_map[deal]["size"])
            })

    # B) closings
    for deal in hist_map:
        if deal not in live_map:
            details["portfolio_changes"].append({
                "event": "CLOSE",
                "ticker": hist_map[deal]["ticker"],
                "deal_id": deal
            })

    # C) resize + pnl alerts
    for deal, lrow in live_map.items():
        if deal in hist_map:
            old = hist_map[deal]
            old_size = float(old["size"])
            new_size = float(lrow["size"])
            if old_size > 0:
                if abs(new_size - old_size) / old_size > 0.2:
                    details["portfolio_changes"].append({
                        "event": "RESIZE",
                        "ticker": lrow["ticker"],
                        "deal_id": deal,
                        "old_size": old_size,
                        "new_size": new_size
                    })

            profit = float(lrow["profit"])
            if profit > 5:
                details["portfolio_changes"].append({
                    "event": "GAIN_ALERT",
                    "ticker": lrow["ticker"],
                    "deal_id": deal,
                    "profit": profit
                })
            elif profit < -5:
                details["portfolio_changes"].append({
                    "event": "LOSS_ALERT",
                    "ticker": lrow["ticker"],
                    "deal_id": deal,
                    "profit": profit
                })

    # -----------------------------------------------------
    # Build narrative text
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
            f"{s['ticker']} moved from {s['from']} → {s['to']} (score {s['score_now']:.1f})."
        )

    for q in details["qscore_changes"]:
        body_lines.append(
            f"{q['ticker']} QScore changed from {q['previous']} → {q['current']} (Δ {q['delta']:.1f})."
        )

    for p in details["portfolio_changes"]:
        if p["event"] == "OPEN":
            body_lines.append(f"New position opened in {p['ticker']} (size {p['size']}).")
        elif p["event"] == "CLOSE":
            body_lines.append(f"Position closed in {p['ticker']}.")
        elif p["event"] == "RESIZE":
            body_lines.append(
                f"{p['ticker']} position resized {p['old_size']} → {p['new_size']}."
            )
        elif p["event"] == "GAIN_ALERT":
            body_lines.append(
                f"{p['ticker']} showing strong gain: {p['profit']}."
            )
        elif p["event"] == "LOSS_ALERT":
            body_lines.append(
                f"{p['ticker']} showing notable loss: {p['profit']}."
            )

    body = "\n".join(body_lines) if body_lines else "No notable events today."

    # -----------------------------------------------------
    # Insert into narratives table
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
