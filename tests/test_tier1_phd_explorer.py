"""Tests for unified Tier 1 PHD Tag Data Explorer (all 11 source sheets)."""

from datetime import date
from backend.calculations.tier1_phd_explorer_service import TIER1_SHEETS, compute_tier1_sheet


def test_all_11_tier1_sheets_2026_12_07():
    assert len(TIER1_SHEETS) == 11
    for sheet in TIER1_SHEETS:
        res = compute_tier1_sheet(sheet, date(2026, 12, 7))
        assert res["sheet_name"] == sheet
        assert res["is_excel_snapshot_date"] is True
        if sheet == "Fuel and Flare tags ":
            assert res["mode"] == "FUEL_FLARE"
            assert len(res["tag_rollups"]) == 24
        else:
            assert res["mode"] == "GENERIC_TIER1"
            assert len(res["rows"]) > 0
            assert len(res["validation"]) > 0


def test_missing_tags_preserve_null_in_tier1_sheets():
    # HDT 49 F-01 Draft (GWA.49PI_3712A.PV) has 0 readings in DB -> NULL preserved
    res = compute_tier1_sheet("FURNACE DRAFT", date(2026, 12, 7))
    hdt = next(r for r in res["rows"] if r["excel_cell"] == "H33")
    assert hdt["calculated_value"] is None
    assert hdt["status"] == "NO_DATA_IN_DB"
