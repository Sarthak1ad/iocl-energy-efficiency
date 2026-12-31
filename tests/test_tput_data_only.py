"""Tests for Phase 1-6: Separate FormulaMaster table + T'Put Data Display Only."""

from datetime import date
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
import django

django.setup()

from django.contrib.auth.models import User
from django.db import connection
from django.test import Client

from accounts.models import UserProfile
from reports.models import FormulaMaster, TPutManualValue
from reports.services.tput_data_service import get_tput_data_only

SNAP_DATE = date(2026, 12, 7)


def test_separate_formula_master_table_exists():
    assert FormulaMaster._meta.db_table == "reports_formula_master"
    with connection.cursor() as cur:
        cols = [col.name for col in connection.introspection.get_table_description(cur, "reports_formula_master")]
    for expected in ("formula_id", "sheet_id", "field_id", "formula_expression", "formula_version", "is_active", "created_at", "updated_at"):
        assert expected in cols


def test_tput_data_only_retrieval_and_pending_formulas():
    data = get_tput_data_only(SNAP_DATE)
    rows = data["main_rows"]
    assert len(rows) == 19
    assert len(data["scratch_cells"]) == 2

    # CDU (R03): PHD value fetched, Design/Density fetched, H/L/O pending
    cdu = rows[0]
    assert cdu["A_PROCESSES"] == "CDU"
    assert cdu["G_VALUE"]["value"] is not None
    assert cdu["K_DESIGN_CAP"]["value"] == 26575.0
    assert cdu["M_DENSITY"]["value"] == 856.9
    assert cdu["H_TPUT_DAY"]["pending_formula"] is True
    assert cdu["L_UTILIZED_CAP"]["pending_formula"] is True
    assert cdu["O_TPUT_MTPD"]["pending_formula"] is True

    # COK (R04): missing PHD tags stay None (NULL)
    cok = rows[1]
    assert cok["A_PROCESSES"] == "COK"
    assert cok["G_VALUE"]["value"] is None

    # SRU (R21): manual L21 = 2.0
    sru = rows[18]
    assert sru["A_PROCESSES"] == "SRU"
    assert sru["L_UTILIZED_CAP"]["value"] == 2.0
    assert sru["L_UTILIZED_CAP"]["is_editable"] is True


def test_tput_user_readonly_and_admin_manual_edit_no_formula_ui():
    u_user, _ = User.objects.get_or_create(username="test_tput_ro_user")
    u_user.set_password("UserPass@123")
    u_user.is_staff = False
    u_user.save()
    UserProfile.objects.update_or_create(user=u_user, defaults={"role": UserProfile.ROLE_USER})

    u_admin, _ = User.objects.get_or_create(username="test_tput_ed_admin")
    u_admin.set_password("AdminPass@123")
    u_admin.is_staff = True
    u_admin.save()
    UserProfile.objects.update_or_create(user=u_admin, defaults={"role": UserProfile.ROLE_ADMIN})

    c = Client()
    assert c.login(username="test_tput_ro_user", password="UserPass@123")
    r_u = c.get("/tput/?date=2026-12-07")
    assert r_u.status_code == 200
    html_u = r_u.content.decode("utf-8")
    assert "Pending Formula Implementation" in html_u
    assert "tput_val_" not in html_u
    assert "openFormulaEditor" not in html_u
    assert c.post("/tput/save-values/", {"date": "2026-12-07", "tput_val_TPUT_R03_M": "860"}).status_code == 403

    c.logout()
    assert c.login(username="test_tput_ed_admin", password="AdminPass@123")
    r_a = c.get("/tput/?date=2026-12-07")
    assert r_a.status_code == 200
    html_a = r_a.content.decode("utf-8")
    assert "tput_val_TPUT_R03_M" in html_a
    assert "openFormulaEditor" not in html_a

    # Edit M_DENSITY for CDU and restore
    mv = TPutManualValue.objects.get(field_id="TPUT_R03_M", reporting_date=SNAP_DATE)
    orig = mv.value
    try:
        r_save = c.post("/tput/save-values/", {"date": "2026-12-07", "tput_val_TPUT_R03_M": "860.5"})
        assert r_save.status_code == 302
        mv.refresh_from_db()
        assert abs(mv.value - 860.5) < 1e-6
    finally:
        mv.value = orig
        mv.save()
