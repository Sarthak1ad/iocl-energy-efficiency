"""Tests for T'Put Cell Inspector, single/double-click interactions, and safe mode transitions."""

import json
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
django.setup()

from datetime import date
from django.contrib.auth.models import User
from django.test import Client

from reports.models import (
    CellTagMapping,
    DynamicCellValue,
    GovernanceAuditLog,
    PortalCellRegistry,
    TPutFormula,
)
from reports.services.cell_registry_service import sync_tput_cell_registry_types
from reports.services.dynamic_tput_service import switch_cell_mode

REPORT_DATE = date(2026, 12, 7)


def test_click_interactions_and_inspector_markup():
    c_admin = Client()
    assert c_admin.login(username="admin", password="Admin@123")
    html = c_admin.get("/tput/").content.decode("utf-8")

    # Single click & double click separated without 3-click conflict
    assert "handleAdminCellClick(this, event)" in html
    assert "handleAdminCellDblClick(this, event)" in html
    assert "openTputFormulaModal(td)" in html
    assert "openCellIdInspector(td)" in html
    assert "ev.detail >= 2" in html
    assert "Double-click any cell to open Cell Inspector" in html
    assert "Source Info:" in html
    assert "Available Transitions:" in html

    # Operator remains read-only without any click/inspector/formula scripts
    c_user = Client()
    assert c_user.login(username="operator", password="User@123")
    u_html = c_user.get("/tput/").content.decode("utf-8")
    assert "handleAdminCellClick" not in u_html
    assert "handleAdminCellDblClick" not in u_html
    assert "cellIdInspectorModal" not in u_html


def test_mode_transitions_validation_and_history_preservation():
    c_admin = Client()
    assert c_admin.login(username="admin", password="Admin@123")
    c_user = Client()
    assert c_user.login(username="operator", password="User@123")
    admin_u = User.objects.get(username="admin")

    # 1. Non-admin cannot switch mode via API or service
    r_unauth = c_user.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": "TPUT_R03_DENSITY", "new_mode": "FORMULA"}),
        content_type="application/json",
    )
    assert r_unauth.status_code == 403

    # 2. Invalid: MANUAL -> SOURCE without active tag mapping must be rejected
    r_no_tag = c_admin.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": "TPUT_R03_DENSITY", "new_mode": "SOURCE"}),
        content_type="application/json",
    )
    assert r_no_tag.status_code == 400
    assert "tag mapping" in r_no_tag.json()["error"].lower()

<<<<<<< HEAD
    # 3. Flexible Excel-like mode switch: former master-data cell (UNIT_CAP_BASIS) can switch PROTECTED -> MANUAL -> PROTECTED
    cid_basis = "TPUT_R03_UNIT_CAP_BASIS"
    dv_basis = DynamicCellValue.objects.get(cell__cell_id=cid_basis, report_date=REPORT_DATE)
    orig_basis_text = dv_basis.text_value

    r_master = c_admin.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": cid_basis, "new_mode": "MANUAL", "confirmed": True, "change_reason": "Unlock basis"}),
        content_type="application/json",
    )
    assert r_master.status_code == 200 and r_master.json()["ok"]
    assert c_admin.post("/tput/save/", {f"cell__{cid_basis}": "Feed-Edited"}).status_code == 302
    dv_basis.refresh_from_db()
    assert dv_basis.text_value == "Feed-Edited"

    # Restore original value and mode cleanly
    assert c_admin.post("/tput/save/", {f"cell__{cid_basis}": orig_basis_text}).status_code == 302
    r_relock = c_admin.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": cid_basis, "new_mode": "PROTECTED", "confirmed": True, "change_reason": "Restore lock"}),
        content_type="application/json",
    )
    assert r_relock.status_code == 200 and r_relock.json()["ok"]

    # Formula cells remain locked against manual value overrides
    cid_formula = "TPUT_R03_TPUT_DAY"
    c_admin.post("/tput/save/", {f"cell__{cid_formula}": "999999"})
    dv_f = DynamicCellValue.objects.get(cell__cell_id=cid_formula, report_date=REPORT_DATE)
    assert dv_f.cell_mode == "FORMULA" and dv_f.text_value != "999999"
=======
    # 3. PROTECTED -> MANUAL on TPUT_R20_TAG requires confirmation; succeeds with confirmed=True, then restores PROTECTED
    r_tag_unconf = c_admin.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": "TPUT_R20_TAG", "new_mode": "MANUAL", "confirmed": False}),
        content_type="application/json",
    )
    assert r_tag_unconf.status_code == 400
    r_tag_ok = c_admin.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": "TPUT_R20_TAG", "new_mode": "MANUAL", "confirmed": True, "change_reason": "Unlock tag cell"}),
        content_type="application/json",
    )
    assert r_tag_ok.status_code == 200 and r_tag_ok.json()["ok"]
    r_tag_relock = c_admin.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": "TPUT_R20_TAG", "new_mode": "PROTECTED", "confirmed": True, "change_reason": "Relock tag cell"}),
        content_type="application/json",
    )
    assert r_tag_relock.status_code == 200 and r_tag_relock.json()["ok"]
>>>>>>> upstream/main

    # 4. Invalid: -> PROTECTED without confirmation must be rejected
    r_unconf = c_admin.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": "TPUT_R03_DENSITY", "new_mode": "PROTECTED", "confirmed": False}),
        content_type="application/json",
    )
    assert r_unconf.status_code == 400
    assert "confirmation" in r_unconf.json()["error"].lower()

    # 5. Valid: MANUAL -> PROTECTED (confirmed) -> MANUAL (confirmed), preserving value + audit
    cid_man = "TPUT_R03_DENSITY"
    dv_man = DynamicCellValue.objects.get(cell__cell_id=cid_man, report_date=REPORT_DATE)
    orig_man_val = dv_man.numeric_value

    r_to_prot = c_admin.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": cid_man, "new_mode": "PROTECTED", "confirmed": True, "change_reason": "Lock test"}),
        content_type="application/json",
    )
    assert r_to_prot.status_code == 200 and r_to_prot.json()["ok"]

    # While PROTECTED, manual save cannot overwrite it
    r_from_prot = c_admin.post(
        "/tput/cell/mode/",
        data=json.dumps({"cell_id": cid_man, "new_mode": "MANUAL", "confirmed": True, "change_reason": "Unlock test"}),
        content_type="application/json",
    )
    assert r_from_prot.status_code == 200 and r_from_prot.json()["ok"]
    dv_man.refresh_from_db()
    assert dv_man.numeric_value == orig_man_val

    # Verify structured audit log recorded mode, value, reason, actor
    last_log = GovernanceAuditLog.objects.filter(cell_id=cid_man, event_type="MODE_SWITCH").order_by("-audit_id").first()
    assert last_log is not None and last_log.actor_id == admin_u.id
    old_j = json.loads(last_log.old_value)
    new_j = json.loads(last_log.new_value)
    assert old_j["mode"] == "PROTECTED" and new_j["mode"] == "MANUAL" and new_j["reason"] == "Unlock test"

    # 6. Valid: SOURCE -> MANUAL -> FORMULA -> SOURCE preserving PHD tag mapping & formula
    cid_src = "TPUT_R03_VALUE"
    orig_tags_cnt = CellTagMapping.objects.filter(cell__cell_id=cid_src, is_active=True).count()
    assert orig_tags_cnt >= 1

    assert switch_cell_mode(report_date=REPORT_DATE, cell_id=cid_src, new_mode="MANUAL", user=admin_u)["ok"]
    assert CellTagMapping.objects.filter(cell__cell_id=cid_src, is_active=True).count() == orig_tags_cnt

    res_f = switch_cell_mode(report_date=REPORT_DATE, cell_id=cid_src, new_mode="FORMULA", user=admin_u)
    assert res_f["ok"] and res_f["open_formula_editor"] is True
    assert TPutFormula.objects.filter(formula_id=f"FRM_{cid_src}").exists()

    assert switch_cell_mode(report_date=REPORT_DATE, cell_id=cid_src, new_mode="SOURCE", user=admin_u)["ok"]
    assert CellTagMapping.objects.filter(cell__cell_id=cid_src, is_active=True).count() == orig_tags_cnt

    # Cleanup synthetic formula & restore exact registry flags
    TPutFormula.objects.filter(formula_id=f"FRM_{cid_src}").delete()
    sync_tput_cell_registry_types()


def test_source_mode_configuration_search_preview_save_and_permissions():
    c_admin = Client()
    assert c_admin.login(username="admin", password="Admin@123")
    c_user = Client()
    assert c_user.login(username="operator", password="User@123")
    admin_u = User.objects.get(username="admin")

    # 1. Frontend Inspector includes SOURCE configuration panel & controls
    html = c_admin.get("/tput/").content.decode("utf-8")
    assert "cidSourceConfigPanel" in html
    assert "onInspectorModeChange" in html
    assert "MySQL Database (Coming Soon)" in html
    assert "No source configured. Configure a source to retrieve values." in html
    assert "Test Source Connection / Preview Reading" in html
    assert "Save Source Configuration" in html

    # 2. Unauthorized user blocked from tag search, preview, and save
    assert c_user.get("/tput/tags/search/?q=2027").status_code == 403
    assert c_user.post("/tput/cell/source/preview/", data="{}", content_type="application/json").status_code == 403
    assert c_user.post("/tput/cell/source/save/", data="{}", content_type="application/json").status_code == 403

    # 3. Active tag search returns tag_master results
    r_search = c_admin.get("/tput/tags/search/?q=2027")
    assert r_search.status_code == 200
    results = r_search.json()["results"]
    assert len(results) >= 1
    t1 = results[0]

    r_search2 = c_admin.get("/tput/tags/search/?q=FIC")
    assert r_search2.status_code == 200
    results2 = [x for x in r_search2.json()["results"] if x["tag_id"] != t1["tag_id"]]
    assert len(results2) >= 1
    t2 = results2[0]

    # 4. Reject non-PHD adapter & duplicate tags in preview
    r_bad_sys = c_admin.post(
        "/tput/cell/source/preview/",
        data=json.dumps({"cell_id": "TPUT_R03_DENSITY", "source_system": "MYSQL", "tag_ids": [t1["tag_id"]], "aggregation": "AVG"}),
        content_type="application/json",
    )
    assert r_bad_sys.status_code == 400
    assert "coming soon" in " ".join(r_bad_sys.json()["errors"]).lower()

    r_dup = c_admin.post(
        "/tput/cell/source/preview/",
        data=json.dumps({"cell_id": "TPUT_R03_DENSITY", "source_system": "PHD", "tag_ids": [t1["tag_id"], t1["tag_id"]], "aggregation": "SUM"}),
        content_type="application/json",
    )
    assert r_dup.status_code == 400
    assert "duplicate" in " ".join(r_dup.json()["errors"]).lower()

    # 5. Valid multi-tag preview & save on TPUT_R03_DENSITY, then restore MANUAL
    r_prev = c_admin.post(
        "/tput/cell/source/preview/",
        data=json.dumps({"cell_id": "TPUT_R03_DENSITY", "source_system": "PHD", "tag_ids": [t1["tag_id"], t2["tag_id"]], "aggregation": "SUM"}),
        content_type="application/json",
    )
    assert r_prev.status_code == 200
    pj = r_prev.json()
    assert pj["valid"] and pj["aggregation"] == "SUM"
    assert len(pj["tag_details"]) == 2

    r_save = c_admin.post(
        "/tput/cell/source/save/",
        data=json.dumps({
            "cell_id": "TPUT_R03_DENSITY",
            "source_system": "PHD",
            "tag_ids": [t1["tag_id"], t2["tag_id"]],
            "aggregation": "SUM",
            "change_reason": "Test multi-tag source",
        }),
        content_type="application/json",
    )
    assert r_save.status_code == 200 and r_save.json()["ok"]
    assert CellTagMapping.objects.filter(cell__cell_id="TPUT_R03_DENSITY", is_active=True).count() == 2
    assert GovernanceAuditLog.objects.filter(cell_id="TPUT_R03_DENSITY", event_type="SOURCE_CONFIG").exists()

    # Verify saved SOURCE config loads in /tput/ meta
    a_html = c_admin.get("/tput/").content.decode("utf-8")
    assert t1["tag_name"] in a_html and t2["tag_name"] in a_html

    # Restore TPUT_R03_DENSITY back to MANUAL & deactivate test mappings
    assert switch_cell_mode(report_date=REPORT_DATE, cell_id="TPUT_R03_DENSITY", new_mode="MANUAL", user=admin_u)["ok"]
    CellTagMapping.objects.filter(cell__cell_id="TPUT_R03_DENSITY").update(is_active=False)
    sync_tput_cell_registry_types()
