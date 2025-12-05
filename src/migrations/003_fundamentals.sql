-- Fundamentals
CREATE TABLE IF NOT EXISTS fundamentals_main (
    ticker TEXT PRIMARY KEY,
    name TEXT,
    sector TEXT,
    industry TEXT,
    currency TEXT,
    exchange TEXT,
    ipoDate DATE
);
