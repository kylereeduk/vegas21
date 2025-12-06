-- Alerts table

CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
    level TEXT,
    message TEXT,
    meta TEXT,
    ts TIMESTAMP
);
