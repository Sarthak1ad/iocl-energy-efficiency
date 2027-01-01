"""Central pooled MySQL connection manager for iocl_energy_portal."""

from contextlib import contextmanager
from mysql.connector import pooling

from database.mysql_config import get_mysql_config

_POOL = None


def _get_pool():
    global _POOL
    if _POOL is None:
        cfg = get_mysql_config()
        _POOL = pooling.MySQLConnectionPool(
            pool_name="iocl_portal_pool",
            pool_size=5,
            **cfg,
        )
    return _POOL


@contextmanager
def get_mysql_connection():
    """Yield a pooled MySQL connection and ensure clean close."""
    conn = _get_pool().get_connection()
    try:
        yield conn
    finally:
        conn.close()
