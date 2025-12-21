# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: ingest_dividends.py | Version: 2.2
# Date: {{TODAY}}

import requests
from datetime import datetime
from src.core.database import execute, fetch_one
from src.core.config import Config
from src.core.isin_resolver import isin_to_ticker
from src.core.logging import log

BASE = "https://financialmodelingprep.com/stable"
KEY  = Config.require("FMP_API_KEY")


def ingest_dividends_for_isin(isin: str):
    
    """
    Ingest TRUE corporate dividend events for a single ISIN.
    Uses the correct endpoint:
    https://financialmodelingprep.com/stable/dividends?symbol={ticker}
    """
    ticker = isin_to_ticker(isin)
    if not ticker:
        raise ValueError(f"No ticker found for ISIN {isin}")

    url = f"{BASE}/dividends?symbol={ticker}&apikey={KEY}"
    r = requests.get(url)
    r.raise_for_status()

    events = r.json()
    if not isinstance(events, list):
        log(f"[dividends] Unexpected payload for {isin}: {events}")
        return {"isin": isin, "inserted": 0}

    inserted = 0

    for row in events:
        ex_date = row.get("date")
        if not ex_date:
            continue  # skip malformed rows

        sql = """
        INSERT INTO dividends (isin,    ex_date,    payment_date,    declared_date,    record_date,    announcement_date,    frequency,    amount,    adj_amount,    currency,    notes)
        VALUES (               %(isin)s,%(ex_date)s,%(payment_date)s,%(declared_date)s,%(record_date)s,%(announcement_date)s,%(frequency)s,%(amount)s,%(adj_amount)s,%(currency)s,%(notes)s)

        ON CONFLICT (isin, ex_date)
        DO UPDATE SET
            payment_date      = EXCLUDED.payment_date,
            declared_date     = EXCLUDED.declared_date,
            record_date       = EXCLUDED.record_date,
            announcement_date = EXCLUDED.announcement_date,
            frequency         = EXCLUDED.frequency,
            amount            = EXCLUDED.amount,
            adj_amount        = EXCLUDED.adj_amount,
            currency          = EXCLUDED.currency,
            notes             = EXCLUDED.notes;
        """
        #updated_at        = NOW();

         # Clean date fields: empty-string → None
        def clean(x):
            return x if x not in ("", None) else None

        params = {
            "isin": isin,
            "ex_date": ex_date,

            # FMP fields
            "payment_date":      clean(row.get("paymentDate")),
            "declared_date":     clean(row.get("declarationDate")),
            "record_date":       clean(row.get("recordDate")),
            "announcement_date": clean(row.get("announcementDate")),
            "frequency":         row.get("frequency"),
            "amount":            row.get("dividend"),
            "adj_amount":        row.get("adjustedDividend"),
            "currency":          row.get("currency"),
            "notes":             None,
        }

        execute(sql, params)
        inserted += 1

    return {"isin": isin, "inserted": inserted}






# # Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# # Project: Vegas 2.2 | File: ingest_dividends.py | Version: 2.2 | Date: 2025-12-10

# import requests
# from datetime import datetime
# from src.core.config import Config
# from src.core.database import execute
# from src.core.isin_resolver import isin_to_ticker

# BASE = "https://financialmodelingprep.com/stable"
# KEY = Config.require("FMP_API_KEY")


# def ingest_dividends_for_isin(isin: str) -> dict:
#     """
#     Fetch dividend history from FMP for a given ISIN (auto-resolve ticker),
#     insert into `dividends` table, return summary.
#     """

#     ticker = isin_to_ticker(isin)
#     if not ticker:
#         return {"isin": isin, "error": "Ticker not found in symbol_catalog"}

#     url = f"{BASE}/historical-price-eod/dividend-adjusted?symbol={ticker}&apikey={KEY}"
#     r = requests.get(url)
#     r.raise_for_status()

#     payload = r.json()
#     rows = payload.get("historical", [])

#     inserted = 0

#     for row in rows:
#         ex_date = row.get("date")
#         amount = row.get("dividend")

#         if not ex_date or amount is None:
#             continue

#         execute(
#             """
#             INSERT INTO dividends (isin, ex_date, amount, currency, adj_amount, updated_at)
#             VALUES (%s, %s, %s, %s, %s, NOW())
#             ON CONFLICT (isin, ex_date) DO UPDATE
#             SET amount = EXCLUDED.amount,
#                 adj_amount = EXCLUDED.adj_amount,
#                 updated_at = NOW()
#             """,
#             (isin, ex_date, amount, "USD", amount),
#         )

#         inserted += 1

#     return {"isin": isin, "ticker": ticker, "inserted": inserted}
