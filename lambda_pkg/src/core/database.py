# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.1 | File: database.py | Version: 2.1

import os
import psycopg
from psycopg.rows import dict_row

from .config import Config
from .logging import log

_pool = None

def _conn_string():
    return Config.require("DATABASE_URL")

def get_connection():
    global _pool
    if os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        return psycopg.connect(_conn_string(), row_factory=dict_row)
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
