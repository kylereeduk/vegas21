-- Portfolio enriched table

CREATE TABLE IF NOT EXISTS portfolio_positions_enriched (
    dealId TEXT PRIMARY KEY,
    epic TEXT,
    direction TEXT,
    size DOUBLE PRECISION,
    level DOUBLE PRECISION,
    exposure DOUBLE PRECISION,
    ts TIMESTAMP
);
