"""Read-only MySQL query helpers for shared IOCL master and PHD tables."""

import time
from typing import Any
from mysql.connector import errors as mysql_errors
import pandas as pd

from database.mysql_connection import get_mysql_connection

_TRANSIENT_ERRORS = (
    mysql_errors.OperationalError,
    mysql_errors.InterfaceError,
    mysql_errors.PoolError,
)


def fetch_all(sql: str, params: tuple | list | None = None) -> list[dict[str, Any]]:
    """Execute a read-only SELECT query with safe transient-error retry and return list of dicts."""
    last_err = None
    for attempt in range(3):
        try:
            with get_mysql_connection() as conn:
                cur = conn.cursor(dictionary=True)
                try:
                    cur.execute(sql, params or ())
                    return cur.fetchall()
                finally:
                    cur.close()
        except _TRANSIENT_ERRORS as exc:
            last_err = exc
            if attempt < 2:
                time.sleep(0.05 * (attempt + 1))
    raise last_err


def fetch_df(sql: str, params: tuple | list | None = None) -> pd.DataFrame:
    """Execute a read-only SELECT query and return a pandas DataFrame."""
    return pd.DataFrame(fetch_all(sql, params))


def fetch_scalar(sql: str, params: tuple | list | None = None) -> Any:
    """Execute a read-only SELECT query with safe transient-error retry and return first column."""
    last_err = None
    for attempt in range(3):
        try:
            with get_mysql_connection() as conn:
                cur = conn.cursor()
                try:
                    cur.execute(sql, params or ())
                    row = cur.fetchone()
                    return row[0] if row else None
                finally:
                    cur.close()
        except _TRANSIENT_ERRORS as exc:
            last_err = exc
            if attempt < 2:
                time.sleep(0.05 * (attempt + 1))
    raise last_err
