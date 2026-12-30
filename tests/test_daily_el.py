"""Regression tests & Excel validation for Module 01: Daily E&L Report."""

from datetime import date
from backend.calculations.daily_el_engine import compute_daily_el_report
from backend.validation.daily_el_validator import validate_against_excel


def test_daily_el_excel_aligned_2026_12_07():
    res = compute_daily_el_report(date(2026, 12, 7), apply_excel_manual_overrides=True)
    val = validate_against_excel(res)
    by_cell = {v["excel_cell"]: v for v in val}

    # Core KPIs must match Excel within <0.25% (10-min DB vs 1.5-min/1h Excel PHD sampling)
    assert by_cell["O7"]["pct_diff"] < 0.25   # Fuel Oil
    assert by_cell["O8"]["pct_diff"] < 0.25   # Fuel Gas
    assert by_cell["O10"]["pct_diff"] < 0.25  # Purge Gas (computed from MySQL PHD!)
    assert by_cell["E7"]["pct_diff"] < 0.25   # Fuel MT
    assert by_cell["E8"]["pct_diff"] < 0.25   # Fuel % on crude
    assert by_cell["E10"]["pct_diff"] < 0.25  # Fuel & Loss MT
    assert by_cell["E12"]["pct_diff"] < 0.25  # MBN
    assert by_cell["E13"]["pct_diff"] < 0.25  # EII
    assert by_cell["D29"]["pct_diff"] < 0.25  # NG as HGU Feed
    assert by_cell["D44"]["pct_diff"] < 0.25  # Steam Average
    assert by_cell["D45"]["pct_diff"] < 0.25  # Power Average


def test_daily_el_pure_phd_2026_12_07():
    res = compute_daily_el_report(date(2026, 12, 7), apply_excel_manual_overrides=False)
    kpis = res["summary_kpis"]
    assert kpis["fuel_mt"] is not None
    assert kpis["mbn"] is not None
    assert kpis["eii"] is not None


def test_daily_el_non_snapshot_preserves_null_manual_inputs():
    res = compute_daily_el_report(date(2026, 12, 5))
    assert res["summary_kpis"]["crude_tput_mt"] is None
    assert res["summary_kpis"]["eii"] is None
    assert res["summary_kpis"]["flare_loss_mtd"] is not None
    assert res["summary_kpis"]["power_avg_mw"] is not None
