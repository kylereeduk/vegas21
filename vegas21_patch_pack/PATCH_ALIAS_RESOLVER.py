from src.core.database import fetch

def resolve_ticker_to_isin(ticker: str):
    row = fetch("SELECT isin FROM symbol_alias WHERE alias_value=%s LIMIT 1", (ticker,))
    return row["isin"] if row else None

def resolve_isin_to_ticker(isin: str):
    row = fetch("SELECT ticker FROM symbol_catalog WHERE isin=%s", (isin,))
    return row["ticker"] if row else None
