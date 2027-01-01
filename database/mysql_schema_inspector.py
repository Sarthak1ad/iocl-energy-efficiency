"""Live MySQL schema and table inspector for iocl_energy_portal."""

from typing import Any

from database.mysql_read_service import fetch_all, fetch_scalar

SHARED_IOCL_TABLES = [
    "unit_master",
    "equipment_master",
    "parameter_master",
    "kpi_master",
    "tag_master",
    "tag_readings",
    "operational_readings",
    "energy_consumption",
    "kpi_results",
    "kpi_targets",
]


def inspect_mysql_tables() -> list[dict[str, Any]]:
    """Return all tables in iocl_energy_portal with row counts and ownership classification."""
    rows = fetch_all("SHOW TABLES")
    out: list[dict[str, Any]] = []
    for r in rows:
        tname = next(iter(r.values()))
        cnt = int(fetch_scalar(f"SELECT COUNT(*) FROM `{tname}`") or 0)
        ownership = "Shared IOCL Source" if tname in SHARED_IOCL_TABLES else "Django Portal"
        out.append({"table_name": tname, "row_count": cnt, "ownership": ownership})
    return out
