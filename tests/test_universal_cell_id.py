"""Tests for Universal Cell ID Registry, 3-Click Inspector, Autocomplete, and Cross-Sheet References."""

from datetime import date
import json
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
import django

django.setup()

from django.test import Client

from reports.models import PortalCellRegistry, TPutFormula
from reports.services.cell_registry_service import ensure_tput_cell_registry_seeded
from reports.services.tput_formula_engine import evaluate_tput_graph, preview_tput_formula
from reports.services.tput_service import build_tput_base_cells

REPORT_DATE = date(2026, 12, 7)


def test_every_tput_cell_has_unique_permanent_id_in_mysql():
    cnt1 = ensure_tput_cell_registry_seeded()
    cnt2 = ensure_tput_cell_registry_seeded()
    assert cnt1 == 285  # 19 rows x 15 cols including blank cells
    assert cnt2 == 285

    ids = list(PortalCellRegistry.objects.filter(sheet_id="TPUT").values_list("cell_id", flat=True))
    assert len(ids) == 285
    assert len(set(ids)) == 285  # Zero duplicates

    # Check expected permanent IDs & metadata
    c_val = PortalCellRegistry.objects.get(cell_id="TPUT_R03_VALUE")
    assert c_val.excel_coordinate == "G3" and c_val.cell_type == "PHD" and c_val.is_protected
    c_h3 = PortalCellRegistry.objects.get(cell_id="TPUT_R03_TPUT_DAY")
    assert c_h3.excel_coordinate == "H3" and c_h3.cell_type == "FORMULA" and c_h3.is_formula_allowed
    c_k3 = PortalCellRegistry.objects.get(cell_id="TPUT_R03_DESIGN_CAP")
    assert c_k3.excel_coordinate == "K3" and c_k3.cell_type == "MANUAL" and c_k3.is_editable
    c_m3 = PortalCellRegistry.objects.get(cell_id="TPUT_R03_DENSITY")
    assert c_m3.excel_coordinate == "M3" and c_m3.cell_type == "MANUAL" and c_m3.is_editable
    # Blank SRU cell O21 has no formula in Excel -> PROTECTED; L21 has manual '2' -> MANUAL
    c_sru_o = PortalCellRegistry.objects.get(cell_id="TPUT_R21_OUTPUT")
    assert c_sru_o.excel_coordinate == "O21" and c_sru_o.cell_type == "PROTECTED" and c_sru_o.is_protected
    c_sru_l = PortalCellRegistry.objects.get(cell_id="TPUT_R21_UTIL_CAP")
    assert c_sru_l.excel_coordinate == "L21" and c_sru_l.cell_type == "MANUAL" and c_sru_l.is_editable
    # '-' placeholders (M6, M11, K20) and non-formula O11/O16/O17 are PROTECTED
    for cid in ("TPUT_R06_DENSITY", "TPUT_R11_DENSITY", "TPUT_R20_DESIGN_CAP", "TPUT_R11_OUTPUT", "TPUT_R16_OUTPUT", "TPUT_R17_OUTPUT"):
        assert PortalCellRegistry.objects.get(cell_id=cid).cell_type == "PROTECTED"


def test_three_click_inspector_and_autocomplete_permissions():
    c_user = Client()
    assert c_user.login(username="operator", password="User@123")
    u_html = c_user.get("/tput/").content.decode("utf-8")
    assert "cellIdInspectorModal" not in u_html
    assert "handleAdminCellClick" not in u_html
    assert c_user.get("/tput/cells/search/?q=CDU").status_code == 403

    c_admin = Client()
    assert c_admin.login(username="admin", password="Admin@123")
    a_html = c_admin.get("/tput/").content.decode("utf-8")
    assert "cellIdInspectorModal" in a_html
    assert "handleAdminCellClick" in a_html
    assert "copyCellId" in a_html
    assert "TPUT_R03_TPUT_DAY" in a_html

    r_ac = c_admin.get("/tput/cells/search/?q=CDU")
    assert r_ac.status_code == 200
    cids = {r["cell_id"] for r in r_ac.json()["results"]}
    assert "TPUT_R03_TPUT_DAY" in cids
    assert "TPUT_R03_DENSITY" in cids


def test_cross_row_cross_sheet_references_cycle_missing_and_type_validation():
    base_cells, _, _, _ = build_tput_base_cells(REPORT_DATE)
    fm_o3 = TPutFormula.objects.get(excel_cell="O3")
    fm_h3 = TPutFormula.objects.get(excel_cell="H3")

    # 1. Cross-column / same-row via permanent ID: =[TPUT_R03_TPUT_DAY] * 2
    p1 = preview_tput_formula(
        formula_id=fm_o3.formula_id,
        proposed_expression="=[TPUT_R03_TPUT_DAY] * 2",
        base_cells=base_cells,
    )
    assert p1["valid"]
    assert abs(p1["preview_result"] - (4270.865 * 2)) < 0.01

    # 2. Cross-row via permanent ID: =[TPUT_R08_TPUT_DAY] + 10
    p2 = preview_tput_formula(
        formula_id=fm_o3.formula_id,
        proposed_expression="=[TPUT_R08_TPUT_DAY] + 10",
        base_cells=base_cells,
    )
    assert p2["valid"]
    assert p2["preview_result"] > 10

    # 3. Cross-sheet reference with controlled fixture
    fixtures = {"SUMMARY_T01_BOILER_STEAM": 45.5, "BAD_TEXT_CELL": "INVALID_TEXT"}
    p3 = preview_tput_formula(
        formula_id=fm_o3.formula_id,
        proposed_expression="=[SUMMARY_T01_BOILER_STEAM] * 10",
        base_cells=base_cells,
        external_cell_values=fixtures,
    )
    assert p3["valid"]
    assert p3["preview_result"] == 455.0

    # 4. Missing reference rejected
    p_miss = preview_tput_formula(
        formula_id=fm_o3.formula_id,
        proposed_expression="=[NON_EXISTENT_CELL_ID] * 2",
        base_cells=base_cells,
        external_cell_values=fixtures,
    )
    assert not p_miss["valid"]
    assert "Missing reference" in " ".join(p_miss["errors"])

    # 5. Non-numeric type error rejected
    p_type = preview_tput_formula(
        formula_id=fm_o3.formula_id,
        proposed_expression="=[BAD_TEXT_CELL] * 2",
        base_cells=base_cells,
        external_cell_values=fixtures,
    )
    assert not p_type["valid"]
    assert "Type error" in " ".join(p_type["errors"])

    # 6. Circular dependency via [CELL_ID] rejected (H3 -> L3 -> H3)
    p_cyc = preview_tput_formula(
        formula_id=fm_h3.formula_id,
        proposed_expression="=[TPUT_R03_UTIL_CAP] * 2",
        base_cells=base_cells,
    )
    assert not p_cyc["valid"]
    assert "Circular dependency" in " ".join(p_cyc["errors"])
