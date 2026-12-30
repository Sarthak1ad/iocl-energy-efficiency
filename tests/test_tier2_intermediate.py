"""Tests for Tier 2 Intermediate Calculations (all 8 sheets, all 25 tables T01-T25)."""

from datetime import date

from backend.calculations.tier2_furnace_fuel_flare import _furnace_eff_main, _furnace_eff_rhq
from backend.calculations.tier2_intermediate_service import (
    TIER2_INVENTORY,
    TIER2_SHEETS,
    compute_all_tier2,
    compute_tier2_sheet,
)

SNAP_DATE = date(2026, 12, 7)
EMPTY_DATE = date(2020, 1, 1)


def test_tier2_inventory_completeness():
    assert len(TIER2_SHEETS) == 8
    assert len(TIER2_INVENTORY) == 25
    expected_ids = [f"T{i:02d}" for i in range(1, 26)]
    assert [row[0] for row in TIER2_INVENTORY] == expected_ids


def test_furnace_formula_unit_checks():
    eff, ex_air, a, b, c, eff_net = _furnace_eff_main(4.139166666666667, 150.86249999999998)
    assert eff is not None and abs(eff - 96.71412148065107) < 1e-6
    assert ex_air is not None and abs(ex_air - 24.549004102209267) < 1e-6
    assert eff_net is not None and abs(eff_net - 92.71412148065107) < 1e-6

    m, n, o, p, q, s = _furnace_eff_rhq(4.139166666666667, 150.86249999999998, 30.0, 5.0)
    assert q is not None and abs(q - 93.62084074507135) < 1e-6
    assert s is not None and abs(s - 88.62084074507135) < 1e-6

    # NULL handling
    assert _furnace_eff_main(None, 150.0) == (None, None, None, None, None, None)
    assert _furnace_eff_rhq(4.0, None, 30.0, 5.0) == (None, None, None, None, None, None)


def test_compute_all_tier2_2026_12_07():
    res = compute_all_tier2(SNAP_DATE)
    tables = res["tables"]
    assert len(tables) == 25
    for tid in [f"T{i:02d}" for i in range(1, 26)]:
        assert tid in tables

    # T01 & T07 Boilers
    t01_rows = tables["T01"]["rows"]
    assert len(t01_rows) == 7  # B3, B4, B5, B6, B7, Total, Peak
    t07_rows = tables["T07"]["rows"]
    assert len(t07_rows) == 6  # B3..B7 + Total

    # T03 & T04 remain separate scratch blocks
    assert tables["T03"]["range"] == "D29:F33"
    assert len(tables["T03"]["rows"]) == 5
    assert tables["T04"]["range"] == "I12:S26"
    assert len(tables["T04"]["rows"]) == 20

    # T06 Daily Steam Balance conservation
    t06_tot = tables["T06"]["rows"][-1]
    assert t06_tot["Unit"] == "Total"
    assert abs(t06_tot["Gen HPS"] - t06_tot["Con HPS"]) < 1e-6
    assert abs(t06_tot["Gen MPS"] - t06_tot["Con MPS"]) < 1e-6
    assert abs(t06_tot["Gen LPS"] - t06_tot["Con LPS"]) < 1e-6

    # T12 & T13 Fuel Analysis + C48:C55 label-only stubs
    assert len(tables["T12"]["rows"]) == 20
    assert len(tables["T13"]["rows"]) == 20
    stubs = tables["T13"]["label_stubs"]
    assert len(stubs) == 8
    assert all(s["Value"] is None and s["Status"] == "LABEL_ONLY_STUB" for s in stubs)

    # T14-T17 Flare
    t15 = {r["Parameter"]: r["Value"] for r in tables["T15"]["rows"]}
    assert abs(t15["H2 in Flare Gas"] + t15["FG in Flare Gas"] - 100.0) < 1e-6

    # T18-T21 Hydrogen balance
    t21 = {r["Excel Cell"]: r["Value (Kg/hr or Kg/d)"] for r in tables["T21"]["rows"]}
    assert abs(t21["K47"] - (t21["K45"] - t21["K46"])) < 1e-6
    assert abs(t21["K50"] - t21["K49"] * 24.0) < 1e-6

    # T22-T25 CRS Recovery
    t24_tot = tables["T24"]["rows"][-1]["Curr Day"]
    t25_by_row = {r["Row"]: r for r in tables["T25"]["rows"]}
    assert abs(t25_by_row[53]["Curr Day"] - (t24_tot - t25_by_row[52]["Curr Day"])) < 1e-6


def test_compute_tier2_sheet_missing_date_preserves_null():
    hb = compute_tier2_sheet("Hydrogen balance", EMPTY_DATE)
    t18_summary = hb["tables"][0]["summary_rows"]
    # PHD rows should have Python Avg == None when no DB data exists
    phd_rows = [r for r in t18_summary if r["Samples"] is not None]
    assert len(phd_rows) == 14
    assert all(r["Python Avg"] is None for r in phd_rows)
