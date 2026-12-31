"""Calculation service wrapper reusing verified Tier 1-4 Python engines."""

from datetime import date
from typing import Any

from backend.calculations.tier3_daily_el_service import (
    TIER3_INVENTORY,
    compute_tier3_daily_el,
)
from backend.calculations.tier4_final_reports_service import compute_all_tier4_reports


def run_daily_el_calculations(report_date: date, manual_grid_mwh: float | None = 237.4) -> dict[str, Any]:
    """Execute Tier 3 Daily E&L calculations using existing verified Python engine."""
    return compute_tier3_daily_el(report_date, manual_grid_mwh=manual_grid_mwh)


def run_final_reports_calculations(report_date: date, manual_grid_mwh: float | None = 237.4) -> dict[str, Any]:
    """Execute Tier 4 final report calculations using existing verified Python engine."""
    return compute_all_tier4_reports(report_date, manual_grid_mwh=manual_grid_mwh)


def get_daily_el_section_order() -> list[tuple[str, str, str]]:
    """Return original Excel section ordering (id, range, title)."""
    return list(TIER3_INVENTORY)
