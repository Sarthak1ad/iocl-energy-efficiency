"""Tests for database-driven AST-based T'Put Calculation Engine."""

from datetime import date
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
import django

django.setup()

from django.contrib.auth.models import User
import pytest

from backend.calculations.tput_calculation_service import (
    FormulaValidationError,
    compute_tput_sheet,
    preview_formula_change,
    rollback_formula_version,
    save_formula_change,
)
from reports.models import TPutFormulaAuditHistory, TPutManualValue

SNAP_DATE = date(2026, 12, 7)


def _get_admin():
    u, _ = User.objects.get_or_create(username="test_tput_admin")
    u.is_staff = True
    u.save()
    return u


def test_tput_compute_2026_12_07_and_null_preservation():
    res = compute_tput_sheet(SNAP_DATE)
    rows = res["main_rows"]
    assert len(rows) == 19
    assert len(res["scratch_cells"]) == 2

    # CDU (R03) from MySQL tag_readings (177.9527 * 24 = 4270.865)
    cdu = rows[0]
    assert cdu["A_PROCESSES"] == "CDU"
    assert cdu["G_VALUE"]["value"] is not None
    assert abs(cdu["H_TPUT_DAY"]["value"] - cdu["G_VALUE"]["value"] * 24.0) < 1e-6
    assert abs(cdu["L_UTILIZED_CAP"]["value"] - cdu["H_TPUT_DAY"]["value"] / 0.159) < 1e-6
    assert abs(cdu["O_TPUT_MTPD"]["value"] - cdu["H_TPUT_DAY"]["value"] * cdu["M_DENSITY"]["value"] / 1000.0) < 1e-6

    # Missing PHD tags preserve NULL (COK R04 has missing GWA.03FI014N.PV/054.PV)
    cok = rows[1]
    assert cok["A_PROCESSES"] == "COK"
    assert cok["G_VALUE"]["value"] is None
    assert cok["H_TPUT_DAY"]["value"] is None
    assert cok["L_UTILIZED_CAP"]["value"] is None

    # FCC R05 override 545
    fcc = rows[2]
    assert fcc["H_TPUT_DAY"]["value"] == 545.0

    # Scratch cells kept separate
    g25 = res["scratch_cells"][0]
    assert g25["coord"] == "G25"
    assert abs(g25["value"] - (1300.0 / 0.95)) < 1e-6


def test_tput_safe_ast_rejects_arbitrary_code_and_cycles():
    # Reject arbitrary code
    with pytest.raises(FormulaValidationError):
        preview_formula_change("TPUT_R03_H", "__import__('os').system('echo hi')", SNAP_DATE)

    # Reject unknown field_id
    with pytest.raises(FormulaValidationError):
        preview_formula_change("TPUT_R03_H", "NON_EXISTENT_FIELD * 2", SNAP_DATE)

    # Reject circular dependency (R03_H -> R03_L -> R03_H)
    with pytest.raises(FormulaValidationError):
        preview_formula_change("TPUT_R03_H", "TPUT_R03_L * 0.159", SNAP_DATE)


def test_tput_preview_save_recalc_audit_and_rollback():
    admin = _get_admin()
    prev = preview_formula_change("TPUT_R03_H", "TPUT_R03_G * 25", SNAP_DATE)
    assert prev["valid"] is True
    assert abs(prev["preview_value"] - (prev["referenced_fields"][0]["value"] * 25.0)) < 1e-6
    assert any(d["field_id"] == "TPUT_R03_L" for d in prev["downstream_changes"])

    # Save new formula version
    fm2 = save_formula_change("TPUT_R03_H", "TPUT_R03_G * 25", admin, change_reason="Unit test multiplier", report_date=SNAP_DATE)
    assert fm2.formula_version >= 2
    assert TPutFormulaAuditHistory.objects.filter(formula=fm2, new_formula="TPUT_R03_G * 25").exists()

    # Rollback to v1
    fm3 = rollback_formula_version("TPUT_R03_H", 1, admin, change_reason="Restore v1", report_date=SNAP_DATE)
    assert fm3.formula_expression == "TPUT_R03_G * 24"
    assert fm3.is_active is True

    # Manual value edit triggers downstream recalculation
    mv = TPutManualValue.objects.get(field_id="TPUT_R03_M", reporting_date=SNAP_DATE)
    orig_dens = mv.value
    try:
        mv.value = 860.0
        mv.save()
        res2 = compute_tput_sheet(SNAP_DATE)
        cdu2 = res2["main_rows"][0]
        assert abs(cdu2["O_TPUT_MTPD"]["value"] - cdu2["H_TPUT_DAY"]["value"] * 860.0 / 1000.0) < 1e-6
    finally:
        mv.value = orig_dens
        mv.save()


def test_tput_views_user_read_only_and_admin_inline_formula_ui():
    from django.test import Client
    from accounts.models import UserProfile

    u_user, _ = User.objects.get_or_create(username="test_tput_user")
    u_user.set_password("UserPass@123")
    u_user.is_staff = False
    u_user.save()
    UserProfile.objects.update_or_create(user=u_user, defaults={"role": UserProfile.ROLE_USER})

    u_admin = _get_admin()
    u_admin.set_password("AdminPass@123")
    u_admin.save()
    UserProfile.objects.update_or_create(user=u_admin, defaults={"role": UserProfile.ROLE_ADMIN})

    c = Client()
    assert c.login(username="test_tput_user", password="UserPass@123")
    r_u = c.get("/tput/?date=2026-12-07")
    assert r_u.status_code == 200
    html_u = r_u.content.decode("utf-8")
    assert "Strict Read-Only" in html_u
    assert "openFormulaEditor" not in html_u
    assert "tput_val_" not in html_u

    # User blocked from POSTing values or formula changes
    assert c.post("/tput/save-values/", {"date": "2026-12-07", "tput_val_TPUT_R03_M": "860"}).status_code == 403
    assert c.post("/tput/formula/preview/", {"field_id": "TPUT_R03_H", "formula_expression": "TPUT_R03_G * 24"}).status_code == 403
    assert c.post("/tput/formula/save/", {"field_id": "TPUT_R03_H", "formula_expression": "TPUT_R03_G * 24"}).status_code == 403

    # Admin can view inline inputs & formula editor, preview, save, and rollback
    c.logout()
    assert c.login(username="test_tput_admin", password="AdminPass@123")
    r_a = c.get("/tput/?date=2026-12-07")
    assert r_a.status_code == 200
    html_a = r_a.content.decode("utf-8")
    assert "openFormulaEditor" in html_a
    assert "tput_val_TPUT_R03_M" in html_a

    r_prev = c.post("/tput/formula/preview/", {"date": "2026-12-07", "field_id": "TPUT_R03_H", "formula_expression": "TPUT_R03_G * 24"})
    assert r_prev.status_code == 200
    assert r_prev.json()["valid"] is True
