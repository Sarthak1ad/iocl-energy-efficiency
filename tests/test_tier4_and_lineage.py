"""Tests for Tier 4 Final Reports & Common Formula Lineage Engine."""

from datetime import date

from backend.calculations.tier4_final_reports_service import compute_all_tier4_reports
from backend.lineage.formula_lineage_service import (
    build_lineage_figure,
    detect_cycles,
    trace_backward,
    trace_forward,
)

SNAP_DATE = date(2026, 12, 7)
EMPTY_DATE = date(2020, 1, 1)


def test_tier4_all_6_reports_2026_12_07():
    res = compute_all_tier4_reports(SNAP_DATE, manual_grid_mwh=237.4)
    for key in ("Daily EII", "Cumm MBNEII", "RHQ ENCON DOR", "GR ENCON DOR", "TPS DOR", "Day Wise T'put, MBN, FL, EII"):
        assert key in res

    # Daily EII checks
    eii_sum = {r["Metric"]: r["Value"] for r in res["Daily EII"]["summary"]}
    assert eii_sum["Standard Energy (H2)"] is not None
    assert eii_sum["Actual Energy (H3)"] is not None
    assert abs(eii_sum["Actual Energy (H3)"] - (eii_sum["Thermal Energy (G39)"] + eii_sum["Electrical Energy (G40)"])) < 1e-6
    assert abs(eii_sum["Daily EII (H4 = H3*100/H2)"] - (eii_sum["Actual Energy (H3)"] * 100.0 / eii_sum["Standard Energy (H2)"])) < 1e-6

    # Cumm MBNEII checks
    cm_sum = {r["Parameter"]: r["Value"] for r in res["Cumm MBNEII"]["summary"]}
    assert abs(cm_sum["Cumm. EII"] - cm_sum["Cumm. MBN"] * 1.26) < 1e-6

    # Power balance conservation in Daily EII / RHQ / GR
    pwr = {r["Generation"]: r for r in res["Daily EII"]["power"]}
    assert abs(pwr["Total"]["Gen MW"] - pwr["Total"]["Cons MW"]) < 1e-6

    # TPS DOR boilers
    assert len(res["TPS DOR"]["boilers"]) == 7  # B3..B7, Total, Peak
    assert len(res["TPS DOR"]["power"]) == 8

    # Day Wise summary
    assert res["Day Wise T'put, MBN, FL, EII"]["rows"][0]["Date"] == "2026-12-07"


def test_tier4_missing_date_preserves_null():
    res = compute_all_tier4_reports(EMPTY_DATE, manual_grid_mwh=None)
    eii_sum = {r["Metric"]: r["Value"] for r in res["Daily EII"]["summary"]}
    assert eii_sum["Actual Energy (H3)"] is None
    assert eii_sum["Daily EII (H4 = H3*100/H2)"] is None


def test_formula_lineage_dag_backward_and_forward():
    assert detect_cycles() == []

    bwd = trace_backward("Daily E&L report!E13", SNAP_DATE)
    assert bwd["cycles_detected"] == []
    node_ids = {n["node_id"] for n in bwd["chain"]}
    assert "Daily E&L report!E13" in node_ids
    assert "PHD:GWA.01FIC2027N.PV" in node_ids
    assert len(bwd["manual_inputs"]) >= 2
    assert any(p["phd_tag"] == "GWA.01FIC2027N.PV" and p["sample_count"] > 0 for p in bwd["phd_details"])

    fwd = trace_forward("PHD:GWA.01FIC2027N.PV")
    fwd_ids = {n["node_id"] for n in fwd["downstream"]}
    assert "T'puts!H3" in fwd_ids
    assert "Daily E&L report!E13" in fwd_ids
    assert "Daily EII!H4" in fwd_ids

    fig = build_lineage_figure(bwd["chain"], bwd["edges"], "Test Graph")
    assert len(fig.data) > 0
