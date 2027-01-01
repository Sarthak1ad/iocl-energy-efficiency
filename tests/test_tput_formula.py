"""Phase 2 tests for T'puts MySQL Formula Engine, Formula Editor APIs, and Excel validation."""

from datetime import date
import json
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
import django

django.setup()

from django.test import Client
import openpyxl

from reports.models import TPutFormula, TPutFormulaAudit
from reports.services.tput_formula_engine import ensure_tput_formulas_seeded, evaluate_tput_graph
from reports.services.tput_service import WORKBOOK_PATH, build_tput_base_cells

REPORT_DATE = date(2026, 12, 7)


def test_tput_formula_seeding_and_excel_comparison():
    cnt = ensure_tput_formulas_seeded()
    assert cnt == 51  # 51 formula cells in T'puts!H3:O21 (H, L, O)

    base_cells, _, _, _ = build_tput_base_cells(REPORT_DATE)
    res = evaluate_tput_graph(base_cells)

    wb = openpyxl.load_workbook(WORKBOOK_PATH, data_only=True, read_only=True)
    ws = wb["T'puts"]
    # Compare CDU (H3, L3, O3) and DHYT (H8, L8, O8) where PHD tags exist in MySQL
    for coord in ("H3", "L3", "O3", "H8", "L8", "O8"):
        ex_v = float(ws[coord].value)
        py_v = float(res["values"][coord])
        pct = abs(py_v - ex_v) / abs(ex_v) * 100.0
        assert pct <= 0.5, f"{coord}: Excel={ex_v}, Python={py_v}"

    # Rows with missing tag_master tags must remain None (never coerced to 0)
    for coord in ("H4", "L4", "O4", "H5", "L5", "O5"):
        assert res["values"][coord] is None
        assert coord in res["missing_inputs"]
    wb.close()


def test_user_blocked_from_formula_apis():
    c = Client()
    assert c.login(username="operator", password="User@123")
    html = c.get("/tput/").content.decode("utf-8")
    assert "tputFormulaModal" not in html
    assert c.post("/tput/formula/preview/", data="{}", content_type="application/json").status_code == 403
    assert c.post("/tput/formula/save/", data="{}", content_type="application/json").status_code == 403


def test_admin_formula_verify_preview_cycle_divzero_and_save():
    ensure_tput_formulas_seeded()
    c = Client()
    assert c.login(username="admin", password="Admin@123")

    fm = TPutFormula.objects.get(excel_cell="H3")
    orig_expr = fm.formula_expression
    orig_ver = fm.formula_version

    # 1. Invalid syntax rejected
    r_syn = c.post(
        "/tput/formula/preview/",
        data=json.dumps({"formula_id": fm.formula_id, "formula_expression": "=G3**"}),
        content_type="application/json",
    )
    assert r_syn.status_code == 400

    # 2. Circular dependency rejected (H3 -> L3 -> H3)
    r_cyc = c.post(
        "/tput/formula/preview/",
        data=json.dumps({"formula_id": fm.formula_id, "formula_expression": "=L3*2"}),
        content_type="application/json",
    )
    assert r_cyc.status_code == 400
    assert "Circular dependency" in " ".join(r_cyc.json()["errors"])

    # 3. Division by zero rejected
    r_div = c.post(
        "/tput/formula/preview/",
        data=json.dumps({"formula_id": fm.formula_id, "formula_expression": "=G3/0"}),
        content_type="application/json",
    )
    assert r_div.status_code == 400
    assert "Division by zero" in " ".join(r_div.json()["errors"])

    # 4. Valid preview shows downstream impact on L3 and O3
    r_ok = c.post(
        "/tput/formula/preview/",
        data=json.dumps({"formula_id": fm.formula_id, "formula_expression": "=G3*25"}),
        content_type="application/json",
    )
    assert r_ok.status_code == 200
    pdata = r_ok.json()
    assert pdata["valid"]
    assert pdata["preview_result"] > pdata["previous_result"]
    affected_cells = {a["cell"] for a in pdata["affected_downstream"]}
    assert "L3" in affected_cells and "O3" in affected_cells

    # 5. Confirm & Save increments version, logs audit, and updates /tput/
    r_save = c.post(
        "/tput/formula/save/",
        data=json.dumps({
            "formula_id": fm.formula_id,
            "formula_expression": "=G3*25",
            "change_reason": "Phase 2 formula test",
        }),
        content_type="application/json",
    )
    assert r_save.status_code == 200
    assert r_save.json()["saved"]
    fm.refresh_from_db()
    assert fm.formula_version == orig_ver + 1
    assert TPutFormulaAudit.objects.filter(formula=fm, new_version=orig_ver + 1).exists()

    # Restore original formula cleanly
    from reports.services.tput_formula_engine import _get_cached_tput_formulas
    TPutFormulaAudit.objects.filter(formula=fm).delete()
    fm.formula_expression = orig_expr
    fm.formula_version = orig_ver
    fm.save()
    _get_cached_tput_formulas.cache_clear()
