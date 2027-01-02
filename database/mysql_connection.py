"""Central pooled MySQL connection manager for iocl_energy_portal."""

from contextlib import contextmanager
import threading
import time
from mysql.connector import errors as mysql_errors, pooling

from database.mysql_config import get_mysql_config

_POOL = None
_POOL_LOCK = threading.Lock()


def _get_pool():
    global _POOL
    if _POOL is None:
        with _POOL_LOCK:
            if _POOL is None:
                cfg = get_mysql_config()
                cfg.setdefault("connection_timeout", 10)
                _POOL = pooling.MySQLConnectionPool(
                    pool_name="iocl_portal_pool",
                    pool_size=20,
                    pool_reset_session=True,
                    **cfg,
                )
    return _POOL


@contextmanager
def get_mysql_connection():
    """Yield a healthy pooled MySQL connection with bounded pool-wait & clean close."""
    pool = _get_pool()
    conn = None
    last_err = None
    for attempt in range(5):
        try:
            conn = pool.get_connection()
            break
        except mysql_errors.PoolError as exc:
            last_err = exc
            time.sleep(0.05 * (attempt + 1))
    if conn is None:
        raise last_err

    try:
        try:
            conn.ping(reconnect=True, attempts=2, delay=0.1)
        except Exception:
            pass
        yield conn
    finally:
        try:
            conn.close()
        except Exception:
            pass
