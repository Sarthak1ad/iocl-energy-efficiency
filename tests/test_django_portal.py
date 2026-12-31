"""Django portal tests: Auth, USER/ADMIN roles, 2026-12-07 report scope, no Excel comparison."""

from datetime import date
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
import django

django.setup()

from django.contrib.auth.models import User
from django.test import Client

from accounts.models import UserProfile
from reports.models import ReportingConfig, ReportSubmission


def _ensure_users():
    u_user, _ = User.objects.get_or_create(username="test_operator")
    u_user.set_password("TestPass@123")
    u_user.is_staff = False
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


def test_login_permissions_and_report_workflow():
    u_user, u_admin = _ensure_users()
    client = Client()

    # Unauthenticated redirects to login
    resp = client.get("/")
    assert resp.status_code == 302
    assert "/accounts/login/" in resp.url

    # USER login
    assert client.login(username="test_operator", password="TestPass@123")
    # USER cannot access admin dashboard or user management
    assert client.get("/reports/admin/").status_code == 302
    assert client.get("/accounts/users/").status_code == 302

    # USER loads 7 December 2026 report
    r_rep = client.get("/?date=2026-12-07")
    assert r_rep.status_code == 200
    html = r_rep.content.decode("utf-8")
    assert "7 December 2026" in html
    assert "Daily E&amp;L Report" in html
    # Confirm NO Excel vs Original/Python comparison appears in UI
    assert "Excel Actual" not in html
    assert "Excel vs Python" not in html
    assert "Validation" not in html

    # USER submits report
    r_sub = client.post(
        "/?date=2026-12-07",
        {"manual_grid_mwh": "237.4", "notes": "Shift A verified", "action": "submit"},
    )
    assert r_sub.status_code == 302
    sub = ReportSubmission.objects.get(report_date=date(2026, 12, 7), submitted_by=u_user)
    assert sub.status == ReportSubmission.STATUS_SUBMITTED

    # ADMIN login and approval
    client.logout()
    assert client.login(username="test_admin", password="AdminPass@123")
    assert client.get("/reports/admin/").status_code == 200
    assert client.get("/accounts/users/").status_code == 200

    r_app = client.post(
        f"/reports/admin/review/{sub.id}/",
        {"decision": "APPROVED", "review_comment": "Approved by Admin"},
    )
    assert r_app.status_code == 302
    sub.refresh_from_db()
    assert sub.status == ReportSubmission.STATUS_APPROVED
    assert sub.reviewed_by == u_admin
