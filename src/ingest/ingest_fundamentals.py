# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_fundamentals.py | Version: 2.2 (ISIN-first)

import requests
from datetime import datetime
from src.core.config import Config
from src.core.database import fetch_one, fetch_all, execute
from src.core.isin_resolver import isin_to_ticker
from psycopg.types.json import Json

BASE = "https://financialmodelingprep.com/stable"
KEY = Config.require("FMP_API_KEY")


# ------------------------------------------------------------
# Fetch any fundamentals endpoint from FMP
# ------------------------------------------------------------
def fetch_json(endpoint: str, ticker: str):
    url = f"{BASE}/{endpoint}?symbol={ticker}&apikey={KEY}"
    r = requests.get(url)
    r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else None


# ------------------------------------------------------------
# Merge income, balance sheet, cashflow, metrics → period set
# ------------------------------------------------------------
def fetch_fundamentals(isin: str):
    ticker = isin_to_ticker(isin)
    if not ticker:
        return []

    income   = fetch_json("income-statement", ticker)
    balance  = fetch_json("balance-sheet-statement", ticker)
    cashflow = fetch_json("cash-flow-statement", ticker)
    metrics  = fetch_json("key-metrics", ticker)

    if not (income and balance and cashflow and metrics):
        return []

    fundamentals = {}

    def merge(block):
        for row in block:
            date = row.get("date") or row.get("fiscalDateEnding")
            if not date:
                continue
            fundamentals.setdefault(date, {}).update(row)

    merge(income)
    merge(balance)
    merge(cashflow)
    merge(metrics)

    results = []
    for date, attrs in fundamentals.items():
        results.append({
            "fiscal_date": date,
            "period": attrs.get("period", "annual"),
            "attributes": attrs
        })
    return results


# ------------------------------------------------------------
# SAVE to fundamentals_extended (ISIN-first)
# ------------------------------------------------------------
def ingest_fundamentals(isin: str):
    rows = fetch_fundamentals(isin)
    if not rows:
        return {"isin": isin, "inserted": 0}

    sql = """
        INSERT INTO fundamentals_extended
            (isin, fiscal_date, attributes)
        VALUES (%s, %s, %s)
        ON CONFLICT (isin, fiscal_date) DO NOTHING
    """

    count = 0
    for row in rows:
        execute(sql, (
            isin,
            row["fiscal_date"],
            Json(row["attributes"])
        ))
        count += 1

    return {"isin": isin, "inserted": count}
