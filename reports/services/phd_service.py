"""PHD data retrieval service wrapper for Django views."""

from datetime import date
from typing import Iterable

from backend.services.phd_data_service import (
    get_available_phd_date_bounds,
    get_tag_window_stats,
)


def fetch_phd_date_bounds() -> tuple[date | None, date | None]:
    """Return earliest and latest dates present in MySQL tag_readings."""
    return get_available_phd_date_bounds()


def fetch_tag_stats(report_date: date, tag_names: Iterable[str]) -> dict:
    """Return 07:00-07:00 window statistics from MySQL tag_readings."""
    return get_tag_window_stats(report_date, tag_names)
