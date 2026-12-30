"""Regression tests for Tier 1: Fuel and Flare Tags module."""

from datetime import date
from backend.calculations.fuel_flare_tags_service import compute_fuel_and_flare_tags


def test_fuel_flare_tags_2026_12_07():
    res = compute_fuel_and_flare_tags(date(2026, 12, 7))
    assert res["is_excel_snapshot_date"] is True
    assert len(res["tag_rollups"]) == 24
    assert len(res["unit_matrix"]) == 7

    by_cell = {v["excel_cell"]: v for v in res["validation"]}
    # Core PHD-backed rollups match Excel within <0.5% (10-min DB vs 1h Excel sampling)
    for cell in ["F51", "H51", "J51", "L51", "N51", "P51", "R51", "Z51", "AL51", "AN51", "AX51", "I60"]:
        pct = abs(by_cell[cell]["difference"]) / abs(by_cell[cell]["excel_value"]) * 100.0
        assert pct < 0.5

    # Excel F58 manual override (4.8) vs pure PHD V51 (~7.32) must NOT be forced to match
    assert by_cell["F58"]["status"] == "EXCEL_MANUAL_OVERRIDE"
    assert abs(by_cell["F58"]["excel_value"] - 4.8) < 1e-6
    assert by_cell["F58"]["python_value"] > 7.0

    # R3 (GWA.00PC_5005A.OP) and AV (GWA.10BFI0201.PV) have real DB data
    by_col = {r["excel_col"]: r for r in res["tag_rollups"]}
    assert by_col["R3"]["avg_value"] is not None
    assert by_col["AV"]["avg_value"] is not None

    # TPS is Tier 2 (Summary!E9/D9) and must remain NULL in Tier 1
    tps_row = next(u for u in res["unit_matrix"] if u["unit"] == "TPS")
    assert tps_row["ifo_mtpd"] is None
    assert tps_row["fg_mtpd"] is None
