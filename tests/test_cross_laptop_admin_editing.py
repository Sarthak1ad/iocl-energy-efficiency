"""Cross-laptop & separate-Admin-account end-to-end editing tests (with CSRF enforced)."""

import json
import os
import re
from pathlib import Path

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
django.setup()

from datetime import date
from django.contrib.auth.models import User
from django.test import Client

from accounts.models import UserProfile
from reports.models import (
    CellTagMapping,
    DynamicCellValue,
    PortalCellRegistry,
    TableColumn,
    TableRow,
    TPutFormula,
)
from reports.services import tput_service
from reports.services.cell_registry_service import sync_tput_cell_registry_types
from reports.services.dynamic_tput_service import switch_cell_mode
from reports.services.tput_formula_engine import ensure_tput_formulas_seeded

REPORT_DATE = date(2026, 12, 7)


def test_workbook_cache_fallback_without_xlsm():
    """On another laptop without gitignored .xlsm, _load_tput_workbook_spec must use tput_workbook_cache.json."""
    orig_path = tput_service.WORKBOOK_PATH
    try:
        tput_service.WORKBOOK_PATH = Path("D:/nonexistent_workbook_on_other_laptop.xlsm")
        tput_service._load_tput_workbook_spec.cache_clear()
        spec = tput_service._load_tput_workbook_spec()
        assert len(spec["headers"]) == 15
        assert len(spec["rows"]) == 19
        assert ensure_tput_formulas_seeded() == 51
    finally:
        tput_service.WORKBOOK_PATH = orig_path
        tput_service._load_tput_workbook_spec.cache_clear()


def test_separate_admin_account_cross_host_csrf_editing_and_user_readonly():
    """Verify a separate non-superuser ADMIN account on another host/IP can edit everything with CSRF enforced."""
    uname = "laptop2_admin"
    u, _ = User.objects.get_or_create(username=uname, defaults={"is_staff": True, "is_superuser": False})
    u.set_password("Laptop2@123")
    u.is_staff = True
    u.is_active = True
    u.save()
    UserProfile.objects.update_or_create(user=u, defaults={"role": UserProfile.ROLE_ADMIN})

    c = Client(enforce_csrf_checks=True, HTTP_HOST="192.168.1.77:8000")
    assert c.login(username=uname, password="Laptop2@123")

    r_get = c.get("/tput/")
    assert r_get.status_code == 200
    html = r_get.content.decode("utf-8")
    assert "ADMIN" in html
    m_csrf = re.search(r'const TPUT_CSRF = "([^"]+)";', html)
    assert m_csrf is not None
    tok = m_csrf.group(1)
    origin = "http://192.168.1.77:8000"

    # 1. Manual edit & save
    dv = DynamicCellValue.objects.get(cell__cell_id="TPUT_R03_DENSITY", report_date=REPORT_DATE)
    orig_val = dv.numeric_value
    r_save = c.post(
        "/tput/save/",
        data={
            "csrfmiddlewaretoken": tok,
            "cell__TPUT_R03_DENSITY": "858.25",
            "ver__TPUT_R03_DENSITY": str(dv.version),
        },
        HTTP_ORIGIN=origin,
    )
    assert r_save.status_code in (200, 302)
    dv.refresh_from_db()
    assert abs(dv.numeric_value - 858.25) < 0.001

    # Restore original value
    c.post(
        "/tput/save/",
        data={
            "csrfmiddlewaretoken": tok,
            "cell__TPUT_R03_DENSITY": str(orig_val),
            "ver__TPUT_R03_DENSITY": str(dv.version),
        },
        HTTP_ORIGIN=origin,
    )

    # 2. Formula preview & save
    fm_o3 = TPutFormula.objects.get(excel_cell="O3")
    orig_expr = fm_o3.formula_expression
    r_fp = c.post(
        "/tput/formula/preview/",
        data=json.dumps({"formula_id": fm_o3.formula_id, "formula_expression": "=H3*1"}),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=tok,
        HTTP_ORIGIN=origin,
    )
    assert r_fp.status_code == 200 and r_fp.json()["valid"]

    r_fs = c.post(
        "/tput/formula/save/",
        data=json.dumps({"formula_id": fm_o3.formula_id, "formula_expression": "=H3*1", "change_reason": "Cross-laptop test"}),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=tok,
        HTTP_ORIGIN=origin,
    )
    assert r_fs.status_code == 200 and r_fs.json()["saved"]

    # Restore original formula
    c.post(
        "/tput/formula/save/",
        data=json.dumps({"formula_id": fm_o3.formula_id, "formula_expression": orig_expr, "change_reason": "Restore"}),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=tok,
        HTTP_ORIGIN=origin,
    )

    # 3. Mode switch MANUAL -> FORMULA -> MANUAL
    r_m1 = c.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": "TPUT_R03_DENSITY", "new_mode": "FORMULA"}),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=tok,
        HTTP_ORIGIN=origin,
    )
    assert r_m1.status_code == 200 and r_m1.json()["ok"]
    r_m2 = c.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": "TPUT_R03_DENSITY", "new_mode": "MANUAL"}),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=tok,
        HTTP_ORIGIN=origin,
    )
    assert r_m2.status_code == 200 and r_m2.json()["ok"]
    TPutFormula.objects.filter(formula_id="FRM_TPUT_R03_DENSITY").delete()

    # 4. Tag search + Source preview + Save + Restore
    t_res = c.get("/tput/tags/search/?q=2027").json()["results"]
    assert len(t_res) >= 1
    tid = t_res[0]["tag_id"]
    r_sp = c.post(
        "/tput/cell/source/preview/",
        data=json.dumps({"cell_id": "TPUT_R03_DENSITY", "source_system": "PHD", "tag_ids": [tid], "aggregation": "AVG"}),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=tok,
        HTTP_ORIGIN=origin,
    )
    assert r_sp.status_code == 200 and r_sp.json()["valid"]

    r_ss = c.post(
        "/tput/cell/source/save/",
        data=json.dumps({"cell_id": "TPUT_R03_DENSITY", "source_system": "PHD", "tag_ids": [tid], "aggregation": "AVG", "change_reason": "Laptop2 src"}),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=tok,
        HTTP_ORIGIN=origin,
    )
    assert r_ss.status_code == 200 and r_ss.json()["ok"]
    assert switch_cell_mode(report_date=REPORT_DATE, cell_id="TPUT_R03_DENSITY", new_mode="MANUAL", user=u)["ok"]
    CellTagMapping.objects.filter(cell__cell_id="TPUT_R03_DENSITY").update(is_active=False)

    # 5. Add Row & cleanup
    r_ar = c.post("/tput/row/add/", data={"csrfmiddlewaretoken": tok, "row_name": "LAPTOP2_TEST_UNIT"}, HTTP_ORIGIN=origin)
    assert r_ar.status_code in (200, 302)
    row_obj = TableRow.objects.filter(row_name="LAPTOP2_TEST_UNIT").first()
    assert row_obj is not None
    PortalCellRegistry.objects.filter(row_id=row_obj.row_code).delete()
    row_obj.delete()

    # 6. Normal user remains strictly read-only on the same cross-host client
    c_u = Client(enforce_csrf_checks=True, HTTP_HOST="192.168.1.77:8000")
    assert c_u.login(username="operator", password="User@123")
    gu = c_u.get("/tput/")
    assert gu.status_code == 200
    assert "ADMIN" not in gu.content.decode("utf-8")
    assert c_u.post("/tput/cell/mode/", data="{}", content_type="application/json", HTTP_X_CSRFTOKEN=tok, HTTP_ORIGIN=origin).status_code == 403

    sync_tput_cell_registry_types()
