"""Read-only MySQL query helpers for shared IOCL master and PHD tables."""

from typing import Any
import pandas as pd

from database.mysql_connection import get_mysql_connection


def fetch_all(sql: str, params: tuple | list | None = None) -> list[dict[str, Any]]:
    """Execute a read-only SELECT query and return list of dicts."""
    with get_mysql_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        rows = cur.fetchall()
        cur.close()
    return rows


def fetch_df(sql: str, params: tuple | list | None = None) -> pd.DataFrame:
    """Execute a read-only SELECT query and return a pandas DataFrame."""
    return pd.DataFrame(fetch_all(sql, params))


def fetch_scalar(sql: str, params: tuple | list | None = None) -> Any:
    """Execute a read-only SELECT query and return the first column of the first row."""
    with get_mysql_connection() as conn:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        row = cur.fetchone()
        cur.close()
    return row[0] if row else None
