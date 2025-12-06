# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_fundamentals.py | Version: 2.1

import requests
from src.core.database import execute
from src.core.config import Config
from psycopg.types.json import Json


BASE = "https://financialmodelingprep.com/stable"
KEY = Config.require("FMP_API_KEY")

def fetch_json(endpoint: str, symbol: str):
    url = f"{BASE}/{endpoint}?symbol={symbol}&apikey={KEY}"
    r = requests.get(url)
    r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else None


def fetch_fundamentals(symbol: str):
    income = fetch_json("income-statement", symbol)
    balance = fetch_json("balance-sheet-statement", symbol)
    cashflow = fetch_json("cash-flow-statement", symbol)
    metrics = fetch_json("key-metrics", symbol)

    if not (income and balance and cashflow and metrics):
        return None

    # Store by fiscalDateEnding
    fundamentals = {}

    def merge(data):
        for row in data:
            date = row.get("date") or row.get("fiscalDateEnding")
            if not date:
                continue
            if date not in fundamentals:
                fundamentals[date] = {}
            fundamentals[date].update(row)

    merge(income)
    merge(balance)
    merge(cashflow)
    merge(metrics)

    # Convert to list of {date, json_attributes}
    results = []
    for d, attrs in fundamentals.items():
        results.append({
            "fiscal_date": d,
            "period": attrs.get("period", "annual"),
            "attributes": attrs
        })

    return results


def ingest_fundamentals(symbol: str):
    rows = fetch_fundamentals(symbol)

    if not rows:
        return {"symbol": symbol, "inserted": 0}

    sql = """
        INSERT INTO fundamentals_extended
            (ticker, fiscal_date, period, attributes)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (ticker, fiscal_date, period) DO NOTHING
    """

    count = 0
    for row in rows:
        execute(sql, (
            symbol,
            row["fiscal_date"],
            row["period"],
            Json(row["attributes"])
        ))
        count += 1

    return {"symbol": symbol, "inserted": count}
