"""Database and workbook configuration loader (no hardcoded credentials)."""

import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_db_config() -> dict:
    """Return MySQL connection parameters from environment variables."""
    load_dotenv(PROJECT_ROOT / ".env", override=True)
    password = os.getenv("MYSQL_PASSWORD") or os.getenv("MYSQL_PWD") or ""
    return {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": password,
        "database": os.getenv("MYSQL_DATABASE", "iocl_energy_portal"),
    }


def get_workbook_path() -> Path:
    """Return path to the read-only IOCL Master 2026 Excel workbook."""
    default_path = PROJECT_ROOT / "Energy and Loss report Master 2026.xlsm"
    return Path(os.getenv("IOCL_WORKBOOK_PATH", str(default_path)))
