"""Tests for Tier 3 Daily E&L Report (all 20 sections D3-01 to D3-20)."""

from datetime import date

from backend.calculations.tier3_daily_el_service import (
    TIER3_INVENTORY,
    compute_tier3_daily_el,
)

SNAP_DATE = date(2026, 12, 7)
EMPTY_DATE = date(2020, 1, 1)


def test_tier3_inventory_and_sections_2026_12_07():
    assert len(TIER3_INVENTORY) == 20
    res = compute_tier3_daily_el(SNAP_DATE, manual_grid_mwh=237.4)
    sections = res["sections"]
    assert len(sections) == 20
    for sec_id, _, _ in TIER3_INVENTORY:
        assert sec_id in sections
        assert len(sections[sec_id]["rows"]) > 0

    # Energy Parameters (D3-02) consistency checks
    d3_02 = {r["Parameter"]: r for r in sections["D3-02"]["rows"]}
    crude = d3_02["Crude T'put"]["Actual"]
    fuel = d3_02["Fuel"]["Actual"]
    fuel_pct = d3_02["Fuel (% on crude)"]["Actual"]
    loss_pct = d3_02["Loss (% on crude)"]["Actual"]
    fl_mt = d3_02["Fuel & loss"]["Actual"]
    fl_pct = d3_02["Fuel & loss (% on crude)"]["Actual"]
    mbn = d3_02["MBN"]["Actual"]
    eii = d3_02["EII"]["Actual"]

    assert crude is not None and fuel is not None and fl_mt is not None
    assert abs(fuel_pct - (fuel * 100.0 / crude)) < 1e-6
    assert abs(fl_pct - (fuel_pct + loss_pct)) < 1e-6
    assert abs(eii - (mbn * 1.26)) < 1e-6

    # Fuel Break-up (D3-08) sums back to Fuel (E7)
    d3_08_sum = sum(r["Value"] for r in sections["D3-08"]["rows"])
    assert abs(d3_08_sum - fuel) < 1e-6

    # Steam Balance (D3-11) conservation: Gen == Con on HPS/MPS/LPS
    d3_11_tot = sections["D3-11"]["rows"][-1]
    assert d3_11_tot["Unit"] == "Total"
    assert abs(d3_11_tot["Gen HPS"] - d3_11_tot["Con HPS"]) < 1e-6
    assert abs(d3_11_tot["Gen MPS"] - d3_11_tot["Con MPS"]) < 1e-6
    assert abs(d3_11_tot["Gen LPS"] - d3_11_tot["Con LPS"]) < 1e-6

    # Instrument Air Balance (D3-19) conservation
    d3_19 = {r["Unit"]: r["Value"] for r in sections["D3-19"]["rows"]}
    assert abs(d3_19["Total"] - (d3_19["Sub-total"] + d3_19["Offsites/Imbalance"])) < 1e-6


def test_tier3_missing_date_preserves_null():
    res = compute_tier3_daily_el(EMPTY_DATE)
    d3_02 = {r["Parameter"]: r for r in res["sections"]["D3-02"]["rows"]}
    assert d3_02["Crude T'put"]["Actual"] is None
    assert d3_02["MBN"]["Actual"] is None
    assert d3_02["EII"]["Actual"] is None
