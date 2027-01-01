"""Phase 1 controlled tests for T'puts (Data, PHD window, User read-only, Admin K/M persistence)."""

from datetime import date
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
import django

django.setup()

from django.test import Client

from reports.models import TPutManualEdit
from reports.services.tput_service import get_tput_table_data

REPORT_DATE = date(2026, 12, 7)


def test_tput_workbook_structure_and_phd_window():
    data = get_tput_table_data(REPORT_DATE)
    assert len(data["headers"]) == 15
    assert len(data["rows"]) == 19
    assert data["window_label"] == "2026-12-06 07:00:00 to 2026-12-07 07:00:00"

    # Row 3 (CDU) must have live MySQL PHD reading for GWA.01FIC2027N.PV
    r03 = data["rows"][0]
    assert r03["process_name"] == "CDU"
    g3 = next(c for c in r03["cells"] if c["col_letter"] == "G")
    assert g3["display"] == "177.9527"

    # Formula columns H, L, O now evaluate from MySQL TPutFormula (CDU H3 ~ 4,270.87)
    h3 = next(c for c in r03["cells"] if c["col_letter"] == "H")
    assert h3["is_formula"]
    assert h3["display"] != ""
    for col_l in ("L", "O"):
        c_obj = next(c for c in r03["cells"] if c["col_letter"] == col_l)
        assert c_obj["is_formula"]
        assert c_obj["display"] != ""

    # Anomalies reported honestly (R17 M17='67.3.2', R21 SRU no tag)
    joined = " | ".join(data["anomalies"])
    assert "67.3.2" in joined
    assert "SRU" in joined


def test_user_readonly_access():
    c = Client()
    assert c.login(username="operator", password="User@123")
    r = c.get("/tput/")
    assert r.status_code == 200
    html = r.content.decode("utf-8")
    assert "CDU" in html
    assert "177.9527" in html
    assert "tput-inline-input" not in html
    assert c.post("/tput/save/", {"cell__R03_M": "900"}).status_code == 403


def test_admin_edit_persistence_and_protected_fields():
    c = Client()
    assert c.login(username="admin", password="Admin@123")

    r = c.get("/tput/")
    assert r.status_code == 200
    html = r.content.decode("utf-8")
    assert "cell__R03_K" in html
    assert "cell__R03_M" in html
    # Protected columns must NOT have inputs
    assert "cell__R03_G" not in html
    assert "cell__R03_E" not in html
    assert "cell__R03_I" not in html

    # Save Density (M) + attempt spoof on PHD Value (G), Tag (E), UOM (I)
    r_post = c.post(
        "/tput/save/",
        {
            "cell__R03_M": "858.5",
            "cell__R03_G": "99999",
            "cell__R03_E": "FAKE.TAG",
            "cell__R03_I": "FAKE_UOM",
        },
    )
    assert r_post.status_code == 302
    assert TPutManualEdit.objects.filter(report_date=REPORT_DATE, row_index=3, column_letter="M", value_text="858.5").exists()
    assert not TPutManualEdit.objects.filter(column_letter__in=["G", "E", "I"]).exists()

    # Verify persistence after page refresh
    r_refresh = c.get("/tput/")
    assert "858.5" in r_refresh.content.decode("utf-8")

    # Clean up test edit
    TPutManualEdit.objects.filter(report_date=REPORT_DATE, row_index=3, column_letter="M").delete()
