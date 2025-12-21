# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.2 | File: migration_manager.py | Author: Kyle × Guru | Version: 2.2

from pathlib import Path
import psycopg
from src.core.config import Config
from src.core.logging import log

DATABASE_URL = Config.require("DATABASE_URL")
MIGRATIONS_DIR = Path("migrations")


def get_applied_versions(conn):
    """Ensure schema_version exists and read applied versions."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS schema_version (
            version INT PRIMARY KEY,
            description TEXT,
            applied_at TIMESTAMP DEFAULT NOW()
        );
    """)
    rows = conn.execute(
        "SELECT version FROM schema_version ORDER BY version"
    ).fetchall()
    return {r[0] for r in rows}


def apply_migration(conn, version, name, sql):
    """Execute one migration."""
    print(f"[APPLY] {version} – {name}")
    conn.execute(sql)
    conn.execute(
        "INSERT INTO schema_version (version, description) VALUES (%s, %s);",
        (version, name)
    )


def run_migrations():
    """Scan /migrations and apply any unapplied SQL files."""
    print("[SCAN] Searching for SQL migrations...")
    files = sorted([f for f in MIGRATIONS_DIR.iterdir() if f.suffix == ".sql"])
    if not files:
        print("[NONE] No migrations found.")
        return {"applied": 0}

    with psycopg.connect(DATABASE_URL) as conn:
        applied = get_applied_versions(conn)

        count = 0
        for f in files:
            version = int(f.name.split("_")[0])
            name = f.name

            if version in applied:
                continue

            sql = f.read_text()
            apply_migration(conn, version, name, sql)
            conn.commit()
            count += 1
            log("migration_applied", version=version, file=name)

    print(f"[COMPLETE] Applied {count} migrations.")
    return {"applied": count}
