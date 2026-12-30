"""Read-only MySQL connection helper for iocl_energy_portal."""

from contextlib import contextmanager
import mysql.connector
from mysql.connector import pooling
import pandas as pd

from config.db_config import get_db_config

_POOL = None


def _get_pool():
    global _POOL
    if _POOL is None:
        cfg = get_db_config()
        _POOL = pooling.MySQLConnectionPool(
            pool_name="iocl_portal_pool",
            pool_size=5,
            **cfg,
        )
    return _POOL


@contextmanager
def get_connection():
    """Yield a pooled MySQL connection and ensure clean close."""
    conn = _get_pool().get_connection()
    try:
        yield conn
    finally:
        conn.close()


def query_df(sql: str, params: tuple | list | None = None) -> pd.DataFrame:
    """Execute a read-only SELECT query and return a pandas DataFrame."""
    with get_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        rows = cur.fetchall()
        cur.close()
    return pd.DataFrame(rows)
