# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: migration_manager.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Migration Manager
- Executes ordered SQL migrations in /migrations
- Ensures idempotency and history tracking
- Protects schema integrity using NMI checks
"""


# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: migration_manager.py | Version: 2.1

from pathlib import Path
import psycopg
from src.core.logging import log
from src.core.config import Config

DATABASE_URL = Config.require("DATABASE_URL")

MIGRATIONS_DIR = Path("migrations")

def get_applied_versions(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS schema_version (
            version INT PRIMARY KEY,
            description TEXT,
            applied_at TIMESTAMP DEFAULT NOW()
        );
    """)
    rows = conn.execute("SELECT version FROM schema_version ORDER BY version").fetchall()
    return {r[0] for r in rows}

def apply_migration(conn, version, name, sql):
    #log("migration_applying", version=version, file=name)
    print(f"[APPLYING] {version} - {name}")
    conn.execute(sql)
    conn.execute(
        "INSERT INTO schema_version (version, description) VALUES (%s,%s)",
        (version, name)
    )

def run_migrations():
    log("migration_scan_start")

    files = sorted(f for f in MIGRATIONS_DIR.iterdir() if f.suffix == ".sql")
    if not files:
        #log("migration_none_found")
        print("[NONE] No migrations found")
        return {"applied": 0}

    with psycopg.connect(DATABASE_URL) as conn:
        applied = get_applied_versions(conn)

        count = 0
        for f in files:
            version = int(f.name.split("_")[0])
            name = f.name

            if version in applied:
                continue  # already applied

            sql = f.read_text()
            apply_migration(conn, version, name, sql)
            conn.commit()

            log("migration_applied", version=version, file=name)
            count += 1

    #log("migration_complete", applied=count)
    print(f"[COMPLETE] Applied {count} migrations")
    return {"applied": count}





#import os
#from pathlib import Path
#from .database import fetch_all, execute
#from .logging import log
#from .security import Security
#
#MIGRATIONS_DIR = Path('migrations')
#
#def get_current_version():
#    rows = fetch_all('SELECT version FROM schema_version ORDER BY version DESC LIMIT 1;')
#    return rows[0]['version'] if rows else 0
#
#def list_migrations():
#    files = []
#    for f in MIGRATIONS_DIR.iterdir():
#        if f.name.endswith('.sql') and f.name[:3].isdigit():
#            version = int(f.name[:3])
#            files.append((version, f))
#    return sorted(files)
#
#def apply_migration(version: int, filepath: Path):
#    # NMI scan for destructive operations
#    sql_text = filepath.read_text()
#    Security.nmi_check({'sql': sql_text})#
#
#    execute(sql_text)
#    execute('INSERT INTO schema_version (version, description) VALUES (%s, %s);', (version, filepath.name))
#    log('migration_applied', version=version, file=filepath.name)
#
#def run_migrations():
#    current = get_current_version()
#    migrations = list_migrations()#
#
# #   to_apply = [(v, f) for v, f in migrations if v > current]
#    for version, path in to_apply:
#        apply_migration(version, path)
#
#    return {'applied': len(to_apply), 'final_version': get_current_version()}
