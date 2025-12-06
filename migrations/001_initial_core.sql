-- Core system tables
CREATE TABLE IF NOT EXISTS schema_version (
    version INT PRIMARY KEY,
    description TEXT,
    applied_at TIMESTAMP DEFAULT NOW()
);
