# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: ingest_dividends.py | Author: Kyle × Guru
# Version: 2.1

import requests
from src.core.config import Config
from src.core.database import execute
from src.core.logging import log

FMP_KEY = Config.require("FMP_API_KEY")
BASE_URL = "https://financialmodelingprep.com/api/v3/historical-price-full/stock_dividend"

def fetch_dividends(symbol: str):
    url = f"{BASE_URL}/{symbol}?apikey={FMP_KEY}"
    r = requests.get(url)
    r.raise_for_status()
    payload = r.json()
    return payload.get("historical", []) if isinstance(payload, dict) else []

def ingest_dividends(symbol: str):
    log("dividends_ingest_start", symbol=symbol)

    events = fetch_dividends(symbol)
    if not events:
        log("dividends_none", symbol=symbol)
        return {"symbol": symbol, "inserted": 0}

    count = 0
    for row in events:
        execute(
            """
            INSERT INTO dividends
            (ticker, ex_date, payment_date, declared_date, record_date,
             announcement_date, frequency, amount, adj_amount, currency, notes)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT DO NOTHING
            """,
            (
                symbol,
                row.get("date"),               # ex-dividend date
                row.get("paymentDate"),
                row.get("declarationDate"),
                row.get("recordDate"),
                row.get("announcementDate"),
                row.get("frequency"),
                row.get("dividend"),           # raw amount
                row.get("adjDividend"),        # adjusted
                row.get("currency"),
                row.get("notes"),
            )
        )
        count += 1

    log("dividends_ingest_done", symbol=symbol, inserted=count)
    return {"symbol": symbol, "inserted": count}
