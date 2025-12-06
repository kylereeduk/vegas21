# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_qscore_preprocess.py | Version: 2.1

import src.core.database as db


# ----------------------------
# Fixed QScore Attribute Map
# ----------------------------

QSCORE_FIELDS = {
    # PROFITABILITY
    "gross_margin":               "grossProfitRatio",
    "operating_margin":           "operatingIncomeRatio",
    "net_margin":                 "netIncomeRatio",
    "return_on_assets":           "returnOnAssets",
    "return_on_equity":           "returnOnEquity",
    "roic":                       "roic",
    "ebit_margin":                "ebitPerRevenue",
    "ebitda_margin":              "ebitdaPerRevenue",

    # LEVERAGE
    "debt_to_equity":             "debtToEquity",
    "total_debt":                 "totalDebt",
    "long_term_debt":             "longTermDebt",
    "interest_coverage":          "interestCoverage",
    "debt_to_assets":             "debtToAssets",
    "equity_multiplier":          "equityMultiplier",

    # EFFICIENCY
    "asset_turnover":             "assetTurnover",
    "inventory_turnover":         "inventoryTurnover",
    "receivables_turnover":       "receivablesTurnover",
    "payables_turnover":          "payablesTurnover",
    "days_sales_outstanding":     "daysSalesOutstanding",
    "days_inventory_outstanding": "daysInventoryOutstanding",
    "days_payables_outstanding":  "daysPayablesOutstanding",

    # GROWTH
    "revenue_growth":             "revenueGrowth",
    "net_income_growth":          "netIncomeGrowth",
    "eps_growth":                 "epsgrowth",
    "fcf_growth":                 "freeCashFlowGrowth",
    "operating_income_growth":    "operatingIncomeGrowth",
    "gross_profit_growth":        "grossProfitGrowth",

    # STABILITY
    "volatility":                 "volatility",
    "beta":                       "beta",
    "revenue_stability":          "revenueStability",
    "operating_cf_per_share":     "operatingCashFlowPerShare",
    "operating_cf_ratio":         "operatingCashFlowRatio",
    "earnings_stability":         "earningsStability",

    # VALUATION
    "pe_ratio":                   "peRatio",
    "ps_ratio":                   "priceToSalesRatio",
    "pb_ratio":                   "pbRatio",
    "enterprise_value":           "enterpriseValue",
    "ev_ebitda":                  "evToEbitda",
    "ev_revenue":                 "evToRevenue",
}


def ingest_qscore_preprocess(ticker: str):
    """
    Extracts the fixed QScore fields from fundamentals_extended.attributes
    for ALL fiscal periods of a ticker.
    Stores results into qscore_metrics_raw.
    """

    fundamentals = db.fetch_all(
        """
        SELECT fiscal_date, period, attributes, isin
        FROM fundamentals_extended
        WHERE ticker = %s
        ORDER BY fiscal_date ASC
        """,
        (ticker,)
    )

    if not fundamentals:
        return {"ticker": ticker, "periods": 0}

    inserted = 0

    for row in fundamentals:
        attrs = row["attributes"] or {}
        fiscal_date = row["fiscal_date"]
        period = row["period"]
        isin = row["isin"]

        # Extract only curated QScore fields, tolerant of missing keys
        extracted = {
            field: attrs.get(json_key, None)
            for field, json_key in QSCORE_FIELDS.items()
        }

        # Insert or update into qscore_metrics_raw
        db.execute(
            """
            INSERT INTO qscore_metrics_raw (
                ticker,
                fiscal_date,
                period,
                isin,
                -- QScore curated fields:
                gross_margin,
                operating_margin,
                net_margin,
                return_on_assets,
                return_on_equity,
                roic,
                ebit_margin,
                ebitda_margin,

                debt_to_equity,
                total_debt,
                long_term_debt,
                interest_coverage,
                debt_to_assets,
                equity_multiplier,

                asset_turnover,
                inventory_turnover,
                receivables_turnover,
                payables_turnover,
                days_sales_outstanding,
                days_inventory_outstanding,
                days_payables_outstanding,

                revenue_growth,
                net_income_growth,
                eps_growth,
                fcf_growth,
                operating_income_growth,
                gross_profit_growth,

                volatility,
                beta,
                revenue_stability,
                operating_cf_per_share,
                operating_cf_ratio,
                earnings_stability,

                pe_ratio,
                ps_ratio,
                pb_ratio,
                enterprise_value,
                ev_ebitda,
                ev_revenue
            )
            VALUES (
                %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s
            )
            ON CONFLICT (ticker, fiscal_date)
            DO UPDATE SET
                gross_margin = EXCLUDED.gross_margin,
                operating_margin = EXCLUDED.operating_margin,
                net_margin = EXCLUDED.net_margin,
                return_on_assets = EXCLUDED.return_on_assets,
                return_on_equity = EXCLUDED.return_on_equity,
                roic = EXCLUDED.roic,
                ebit_margin = EXCLUDED.ebit_margin,
                ebitda_margin = EXCLUDED.ebitda_margin,

                debt_to_equity = EXCLUDED.debt_to_equity,
                total_debt = EXCLUDED.total_debt,
                long_term_debt = EXCLUDED.long_term_debt,
                interest_coverage = EXCLUDED.interest_coverage,
                debt_to_assets = EXCLUDED.debt_to_assets,
                equity_multiplier = EXCLUDED.equity_multiplier,

                asset_turnover = EXCLUDED.asset_turnover,
                inventory_turnover = EXCLUDED.inventory_turnover,
                receivables_turnover = EXCLUDED.receivables_turnover,
                payables_turnover = EXCLUDED.payables_turnover,
                days_sales_outstanding = EXCLUDED.days_sales_outstanding,
                days_inventory_outstanding = EXCLUDED.days_inventory_outstanding,
                days_payables_outstanding = EXCLUDED.days_payables_outstanding,

                revenue_growth = EXCLUDED.revenue_growth,
                net_income_growth = EXCLUDED.net_income_growth,
                eps_growth = EXCLUDED.eps_growth,
                fcf_growth = EXCLUDED.fcf_growth,
                operating_income_growth = EXCLUDED.operating_income_growth,
                gross_profit_growth = EXCLUDED.gross_profit_growth,

                volatility = EXCLUDED.volatility,
                beta = EXCLUDED.beta,
                revenue_stability = EXCLUDED.revenue_stability,
                operating_cf_per_share = EXCLUDED.operating_cf_per_share,
                operating_cf_ratio = EXCLUDED.operating_cf_ratio,
                earnings_stability = EXCLUDED.earnings_stability,

                pe_ratio = EXCLUDED.pe_ratio,
                ps_ratio = EXCLUDED.ps_ratio,
                pb_ratio = EXCLUDED.pb_ratio,
                enterprise_value = EXCLUDED.enterprise_value,
                ev_ebitda = EXCLUDED.ev_ebitda,
                ev_revenue = EXCLUDED.ev_revenue
            """,
            (
                ticker,
                fiscal_date,
                period,
                isin,
                *extracted.values()
            )
        )

        inserted += 1

    return {"ticker": ticker, "periods": inserted}
