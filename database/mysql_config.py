"""Central MySQL configuration loader from environment variables (no hardcoded secrets)."""

import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_mysql_config() -> dict:
    """Return MySQL connection parameters from .env / environment variables."""
    load_dotenv(PROJECT_ROOT / ".env", override=True)
    password = os.getenv("MYSQL_PASSWORD") or os.getenv("MYSQL_PWD") or ""
    ssl_disabled = os.getenv("MYSQL_SSL_DISABLED", "True").lower() in ("1", "true", "yes")
    return {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": password,
        "database": os.getenv("MYSQL_DATABASE", "iocl_energy_portal"),
        "ssl_disabled": ssl_disabled,
    }
