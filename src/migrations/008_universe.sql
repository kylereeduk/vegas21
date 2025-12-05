-- Symbol catalog / Universe tables

CREATE TABLE IF NOT EXISTS symbol_catalog (
    ticker TEXT PRIMARY KEY,
    exchange TEXT,
    active BOOLEAN DEFAULT TRUE
);
