-- Strategy event logs

CREATE TABLE IF NOT EXISTS strategy_events (
    id SERIAL PRIMARY KEY,
    epic TEXT,
    direction TEXT,
    size DOUBLE PRECISION,
    level DOUBLE PRECISION,
    ts TIMESTAMP
);
