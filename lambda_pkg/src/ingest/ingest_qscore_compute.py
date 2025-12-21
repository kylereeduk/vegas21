# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_qscore_compute.py | Version: 2.2 (ISIN-first)

import src.core.database as db


# ----------------------------
# Metric groups
# ----------------------------

PROFIT_METRICS = [
    "gross_margin", "operating_margin", "net_margin",
    "return_on_assets", "return_on_equity", "roic",
    "ebit_margin", "ebitda_margin",
]

LEVERAGE_METRICS = [
    "debt_to_equity", "total_debt", "long_term_debt",
    "interest_coverage", "debt_to_assets", "equity_multiplier",
]

EFFICIENCY_METRICS = [
    "asset_turnover", "inventory_turnover", "receivables_turnover",
    "payables_turnover", "days_sales_outstanding",
    "days_inventory_outstanding", "days_payables_outstanding",
]

GROWTH_METRICS = [
    "revenue_growth", "net_income_growth", "eps_growth", "fcf_growth",
    "operating_income_growth", "gross_profit_growth",
]

STABILITY_METRICS = [
    "volatility", "beta", "revenue_stability",
    "operating_cf_per_share", "operating_cf_ratio",
    "earnings_stability",
]

VALUATION_METRICS = [
    "pe_ratio", "ps_ratio", "pb_ratio",
    "enterprise_value", "ev_ebitda", "ev_revenue",
]


def _mean(values):
    clean = [v for v in values if v is not None]
    return sum(clean) / len(clean) if clean else None


# ------------------------------------------------------------
# ISIN-FIRST VERSION
# ------------------------------------------------------------
def ingest_qscore_compute(isin: str):
    """
    Compute QScore using the MOST RECENT period from qscore_metrics_raw.
    ISIN is now the identity key.
    """

    row = db.fetch_one(
        """
        SELECT *
        FROM qscore_metrics_raw
        WHERE isin = %s
        ORDER BY fiscal_date DESC
        LIMIT 1
        """,
        (isin,)
    )

    if not row:
        return {"isin": isin, "status": "no_raw_metrics"}

    fiscal_date = row["fiscal_date"]

    # Category scores
    profitability_score = _mean([row[m] for m in PROFIT_METRICS])
    leverage_score       = _mean([row[m] for m in LEVERAGE_METRICS])
    efficiency_score     = _mean([row[m] for m in EFFICIENCY_METRICS])
    growth_score         = _mean([row[m] for m in GROWTH_METRICS])
    stability_score      = _mean([row[m] for m in STABILITY_METRICS])
    valuation_score      = _mean([row[m] for m in VALUATION_METRICS])

    composite_qscore = _mean([
        profitability_score,
        leverage_score,
        efficiency_score,
        growth_score,
        stability_score,
        valuation_score
    ])

    # Persist
    db.execute(
        """
        INSERT INTO qscore_computed (
            isin,
            fiscal_date,
            profitability_score,
            leverage_score,
            efficiency_score,
            growth_score,
            stability_score,
            valuation_score,
            composite_qscore
        )
        VALUES (
            %s,%s,%s,%s,%s,%s,%s,%s,%s
        )
        ON CONFLICT (isin, fiscal_date)
        DO UPDATE SET
            profitability_score = EXCLUDED.profitability_score,
            leverage_score      = EXCLUDED.leverage_score,
            efficiency_score    = EXCLUDED.efficiency_score,
            growth_score        = EXCLUDED.growth_score,
            stability_score     = EXCLUDED.stability_score,
            valuation_score     = EXCLUDED.valuation_score,
            composite_qscore    = EXCLUDED.composite_qscore
        """,
        (
            isin,
            fiscal_date,
            profitability_score,
            leverage_score,
            efficiency_score,
            growth_score,
            stability_score,
            valuation_score,
            composite_qscore
        )
    )

    return {"isin": isin, "fiscal_date": fiscal_date, "composite_qscore": composite_qscore}
