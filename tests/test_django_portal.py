"""Django portal tests: Strict User (read-only) vs Admin (inline editable) across Tiers 1-4."""

from datetime import date
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
import django

django.setup()

from django.contrib.auth.models import User
from django.test import Client

from accounts.models import UserProfile
from reports.models import AdminCellOverride, CellEditAuditLog, ReportingConfig


def _ensure_users():
    u_user, _ = User.objects.get_or_create(username="test_operator")
    u_user.set_password("TestPass@123")
    u_user.is_staff = False
    u_user.is_superuser = False
    u_user.save()
    UserProfile.objects.update_or_create(user=u_user, defaults={"role": UserProfile.ROLE_USER})

    u_admin, _ = User.objects.get_or_create(username="test_admin")
    u_admin.set_password("AdminPass@123")
    u_admin.is_staff = True
    u_admin.save()
    UserProfile.objects.update_or_create(user=u_admin, defaults={"role": UserProfile.ROLE_ADMIN})

    ReportingConfig.objects.get_or_create(
        report_date=date(2026, 12, 7),
        defaults={"is_active": True, "description": "7 December 2026"},
    )
    return u_user, u_admin


def test_user_strict_read_only_and_admin_inline_edit():
    _ensure_users()
    client = Client()

    # Unauthenticated redirects to login
    resp = client.get("/")
    assert resp.status_code == 302
    assert "/accounts/login/" in resp.url

    # --- USER ROLE ---
    assert client.login(username="test_operator", password="TestPass@123")
    home_u = client.get("/").content.decode("utf-8")
    assert "Daily Reporting" in home_u
    assert "User Management" not in home_u
    assert "Change History" not in home_u

    # User blocked from Admin pages
    assert client.get("/admin-panel/config/").status_code == 302
    assert client.get("/admin-panel/history/").status_code == 302
    assert client.get("/accounts/users/").status_code == 302

    # User blocked from POSTing inline edits (403 Forbidden)
    r_forbid = client.post("/tier/3/", {"date": "2026-12-07", "table_id": "D3-09", "cell_D3-09:GRID_MWH": "240"})
    assert r_forbid.status_code == 403

    # User can view all 4 Tiers in strict read-only mode without Excel comparison columns
    for tier_n in (1, 2, 3, 4):
        r_t = client.get(f"/tier/{tier_n}/?date=2026-12-07")
        assert r_t.status_code == 200
        html = r_t.content.decode("utf-8")
        assert "7 December 2026" in html
        assert 'type="number"' not in html
        assert "Excel Actual" not in html
        assert "Excel vs Python" not in html

    # --- ADMIN ROLE ---
    client.logout()
    assert client.login(username="test_admin", password="AdminPass@123")
    home_a = client.get("/").content.decode("utf-8")
    assert "Admin Dashboard" in home_a
    assert "User Management" in home_a
    assert "Change History" in home_a

    assert client.get("/admin-panel/config/").status_code == 200
    assert client.get("/admin-panel/history/").status_code == 200
    assert client.get("/accounts/users/").status_code == 200

    # Admin sees same Tier 3 tables with inline editable inputs
    r_t3_a = client.get("/tier/3/?date=2026-12-07")
    assert r_t3_a.status_code == 200
    assert 'name="cell_D3-09:GRID_MWH"' in r_t3_a.content.decode("utf-8")

    # Admin saves inline edit and audit log records it
    r_save = client.post(
        "/tier/3/",
        {"date": "2026-12-07", "table_id": "D3-09", "cell_D3-09:GRID_MWH": "240.0"},
    )
    assert r_save.status_code == 302
    ov = AdminCellOverride.objects.get(report_date=date(2026, 12, 7), cell_key="D3-09:GRID_MWH")
    assert abs(ov.value - 240.0) < 1e-6
    assert CellEditAuditLog.objects.filter(cell_key="D3-09:GRID_MWH", new_value=240.0).exists()

    # Clean up test override so 237.4 remains default for manual demo
    ov.delete()
