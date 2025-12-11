from src.core.database import fetch_one, fetch_all, execute

def isin_to_ticker(isin: str) -> str | None:
    row = fetch_one("SELECT ticker FROM symbol_catalog WHERE isin = %s", (isin,))
    return row["ticker"] if row else None

def ticker_to_isin(ticker: str) -> str | None:
    row = fetch_one("SELECT isin FROM symbol_catalog WHERE ticker = %s", (ticker,))
    return row["isin"] if row else None
