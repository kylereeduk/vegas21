# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: qscore_engine.py | Version: 2.2 (ISIN-first)

"""
Q-Score Engine (ISIN-first, Vegas 2.2)
- Reads fundamentals_extended (ISIN + JSON attributes)
- Extracts QScore components
- Writes qscore_metrics_raw
- Computes composite score
- Writes qscore_computed
"""

from src.core.database import fetch_one, execute
from src.core.logging import log


# ---------------------------------------------------------
# ATTRIBUTE EXTRACTION (JSONB → Components)
# ---------------------------------------------------------
def extract_components(attrs: dict):
    """
    Map fundamentals JSON -> QScore components.
    Missing fields default to 0.
    """

    return {
        "profitability":   attrs.get("returnOnEquity")      or 0,
        "leverage":        attrs.get("debtToEquity")        or 0,
        "efficiency":      attrs.get("returnOnAssets")      or 0,
        "growth":          attrs.get("revenueGrowth")       or 0,
        "stability":       attrs.get("beta")                or 0,
        "valuation":       attrs.get("pe")                  or 0,
    }


# ---------------------------------------------------------
# SCORING MODEL
# ---------------------------------------------------------
def composite_score(c):
    """
    Normalised Q-Score model used in Vegas 2.2.
    """

    p = c["profitability"]
    l = 1 / (1 + abs(c["leverage"]))
    e = c["efficiency"]
    g = c["growth"]
    s = 1 / (1 + abs(c["stability"]))
    v = 1 / (1 + abs(c["valuation"]))

    return p + l + e + g + s + v


# ---------------------------------------------------------
# MAIN PIPELINE
# ---------------------------------------------------------
def run(isin: str):
    log("qscore_start", isin=isin)

    # Latest fundamentals row for ISIN
    row = fetch_one(
        """
        SELECT fiscal_date, attributes
        FROM fundamentals_extended
        WHERE isin = %s
        ORDER BY fiscal_date DESC
        LIMIT 1
        """,
        (isin,)
    )

    if not row:
        log("qscore_no_fundamentals", isin=isin)
        return {"isin": isin, "status": "no_data"}

    fiscal_date = row["fiscal_date"]
    attrs = row["attributes"] or {}

    # Extract and score
    c = extract_components(attrs)
    q = composite_score(c)

    # -----------------------------------------------------
    # WRITE RAW METRICS
    # -----------------------------------------------------
    execute(
        """
        INSERT INTO qscore_metrics_raw
            (isin, fiscal_date, profitability, leverage, efficiency, growth, stability, valuation)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (isin, fiscal_date) DO UPDATE SET
            profitability = EXCLUDED.profitability,
            leverage      = EXCLUDED.leverage,
            efficiency    = EXCLUDED.efficiency,
            growth        = EXCLUDED.growth,
            stability     = EXCLUDED.stability,
            valuation     = EXCLUDED.valuation
        """,
        (
            isin,
            fiscal_date,
            c["profitability"],
            c["leverage"],
            c["efficiency"],
            c["growth"],
            c["stability"],
            c["valuation"],
        )
    )

    # -----------------------------------------------------
    # WRITE COMPUTED SCORE
    # -----------------------------------------------------
    execute(
        """
        INSERT INTO qscore_computed
            (isin, fiscal_date, composite_qscore)
        VALUES (%s,%s,%s)
        ON CONFLICT (isin, fiscal_date) DO UPDATE SET
            composite_qscore = EXCLUDED.composite_qscore
        """,
        (isin, fiscal_date, q)
    )

    log("qscore_complete", isin=isin, qscore=q)

    return {"isin": isin, "fiscal_date": fiscal_date, "qscore": q}
