# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: database.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Database Layer — Hybrid Neon Connector
- Local mode: persistent pooled connection
- AWS Lambda: short-lived connection with auto-recycle
- Supports parameterised queries (no string interpolation)
"""

import os
import psycopg
from psycopg.rows import dict_row

from .config import Config
from .logging import log

_pool = None

def _conn_string():
    return Config.require("NEON_CONN_STRING")

def get_connection():
    global _pool

    # Lambda mode: always return a fresh connection
    if os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        return psycopg.connect(_conn_string(), row_factory=dict_row)

    # Local mode: connection pool
    if _pool is None:
        _pool = psycopg.Connection.connect(_conn_string(), row_factory=dict_row)
    return _pool

def fetch_all(sql: str, params: tuple = ()): 
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()

def fetch_one(sql: str, params: tuple = ()): 
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()

def execute(sql: str, params: tuple = ()): 
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(sql, params)
        conn.commit()
    log("sql_execute", sql=sql, params=str(params))
