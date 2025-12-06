-- Q-score metrics

CREATE TABLE IF NOT EXISTS qscore_metrics_raw (
    ticker TEXT,
    date TIMESTAMP,
    profitability DOUBLE PRECISION,
    leverage DOUBLE PRECISION,
    efficiency DOUBLE PRECISION,
    growth DOUBLE PRECISION,
    stability DOUBLE PRECISION,
    valuation DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS qscore_computed (
    ticker TEXT,
    date TIMESTAMP,
    qscore DOUBLE PRECISION
);
