CREATE INDEX IF NOT EXISTS daily_prices_ticker_idx ON daily_prices(ticker);
CREATE INDEX IF NOT EXISTS intraday_prices_ticker_idx ON intraday_prices(ticker);
CREATE INDEX IF NOT EXISTS fundamentals_extended_ticker_idx ON fundamentals_extended(ticker);
CREATE INDEX IF NOT EXISTS qscore_metrics_raw_ticker_idx ON qscore_metrics_raw(ticker);
CREATE INDEX IF NOT EXISTS qscore_computed_ticker_idx ON qscore_computed(ticker);

ALTER TABLE universe_cache ADD COLUMN IF NOT EXISTS ticker text;

UPDATE universe_cache c
SET ticker = sc.ticker
FROM symbol_catalog sc
WHERE c.isin = sc.isin;
