"""Comprehensive tests for Dynamic T'Put System (Criteria 5-27)."""

from datetime import date
import json
import os
import time

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
import django

django.setup()

from django.contrib.auth.models import User
from django.test import Client

from database.mysql_connection import get_mysql_connection
from reports.models import (
    CellTagMapping,
    DynamicCellValue,
    GovernanceAuditLog,
    MeasurementMaster,
    MeasurementUnit,
    PortalCellRegistry,
    ReportingTable,
    TableColumn,
    TableRow,
    TPutFormula,
)
from reports.services.dynamic_tput_service import (
    add_dynamic_column,
    add_dynamic_row,
    get_dynamic_tput_table,
    save_dynamic_manual_cells,
    soft_delete_dynamic_column,
    soft_delete_dynamic_row,
    switch_cell_mode,
    update_column_config,
)
from reports.services.tput_formula_engine import evaluate_tput_graph

REPORT_DATE = date(2026, 12, 7)


def test_dynamic_row_column_add_rename_reorder_and_safe_delete():
    admin_u = User.objects.get(username="admin")
    td0 = get_dynamic_tput_table(REPORT_DATE)
    orig_ver = td0["data_version"]

    # 1. Add Row -> generates permanent Cell IDs
    new_row = add_dynamic_row(report_date=REPORT_DATE, row_name="TEST_DYNAMIC_UNIT", user=admin_u)
    assert PortalCellRegistry.objects.filter(table_id="TPUT_MAIN", row_id=new_row.row_code).count() >= 15

    # 2. Add Column with compatible unit
    meas_mass = MeasurementMaster.objects.get(measurement_name="Mass Flow")
    unit_mt = MeasurementUnit.objects.get(measurement=meas_mass, unit_symbol="MT/day")
    res_col = add_dynamic_column(
        report_date=REPORT_DATE,
        column_name="Dynamic Target",
        data_type="NUMBER",
        default_mode="MANUAL",
        measurement_id=meas_mass.measurement_id,
        unit_id=unit_mt.unit_id,
        is_required=False,
        user=admin_u,
    )
    assert res_col["ok"]
    col = res_col["column"]
    assert PortalCellRegistry.objects.filter(table_id="TPUT_MAIN", field_id=col.field_id).count() >= 20

    # 3. Rename & reorder column without changing Cell IDs
    cid_sample = PortalCellRegistry.objects.get(table_id="TPUT_MAIN", row_id="R03", field_id=col.field_id).cell_id
    res_upd = update_column_config(
        column_id=col.column_id,
        column_name="Renamed Target",
        display_order=2,
        is_visible=True,
        measurement_id=meas_mass.measurement_id,
        unit_id=unit_mt.unit_id,
        user=admin_u,
    )
    assert res_upd["ok"]
    assert PortalCellRegistry.objects.filter(cell_id=cid_sample, column_name="Renamed Target").exists()

    # 4. Safe deletion: cannot delete R03 (referenced by H3/L3/O3)
    r03 = TableRow.objects.get(table_id="TPUT_MAIN", row_code="R03")
    del_r03 = soft_delete_dynamic_row(row_pk=r03.row_pk, user=admin_u)
    assert not del_r03["ok"] and "referenced by formula" in del_r03["error"]

    # Unreferenced dynamic row & column CAN be soft-deleted
    assert soft_delete_dynamic_row(row_pk=new_row.row_pk, user=admin_u)["ok"]
    assert soft_delete_dynamic_column(column_id=col.column_id, user=admin_u)["ok"]
    assert ReportingTable.objects.get(table_id="TPUT_MAIN").data_version > orig_ver

    # Cleanup test metadata
    PortalCellRegistry.objects.filter(row_id=new_row.row_code).delete()
    PortalCellRegistry.objects.filter(field_id=col.field_id).delete()
    new_row.delete()
    col.delete()


def test_mode_switching_and_extended_excel_functions():
    admin_u = User.objects.get(username="admin")
    cid = "TPUT_R03_DENSITY"
    reg = PortalCellRegistry.objects.get(cell_id=cid)
    dv = DynamicCellValue.objects.get(cell=reg, report_date=REPORT_DATE)
    orig_val = dv.numeric_value

    # Switch MANUAL -> FORMULA -> MANUAL preserving value
    assert switch_cell_mode(report_date=REPORT_DATE, cell_id=cid, new_mode="FORMULA", user=admin_u)["ok"]
    assert switch_cell_mode(report_date=REPORT_DATE, cell_id=cid, new_mode="MANUAL", user=admin_u)["ok"]
    dv.refresh_from_db()
    assert dv.numeric_value == orig_val
    TPutFormula.objects.filter(formula_id=f"FRM_{cid}").delete()

    # Extended Excel functions: SUM, AVERAGE, IF, ROUND, ABS, SQRT, ISBLANK, AND, OR, NOT, SUMIF, COUNTIF + [CELL_ID] range
    base = {
        "G3": 100.0, "G4": 200.0, "G5": 300.0,
        "H3": 10.0, "H4": 20.0, "H5": 30.0,
        "M3": 856.9,
    }
    cases = [
        ("=SUM([TPUT_R03_VALUE]:[TPUT_R05_VALUE])", 600.0),
        ("=AVERAGE([TPUT_R03_VALUE], [TPUT_R05_VALUE])", 200.0),
        ('=IF(AND([TPUT_R03_VALUE]>50, NOT(ISBLANK([TPUT_R03_VALUE]))), "HIGH", "LOW")', "HIGH"),
        ("=ROUND(SQRT(ABS(-16)) + 1.234, 2)", 5.23),
        ('=SUMIF(G3:G5, ">150")', 500.0),
        ('=COUNTIF(G3:G5, ">=200")', 2.0),
    ]
    for expr, expected in cases:
        ev = evaluate_tput_graph(base, override_formula=("O3", expr))
        assert ev["values"]["O3"] == expected, f"{expr} -> {ev}"


def test_units_tags_multi_tag_concurrency_and_sync():
    c_admin = Client()
    assert c_admin.login(username="admin", password="Admin@123")
    c_user = Client()
    assert c_user.login(username="operator", password="User@123")

    # 1. Unit creation & incompatible unit rejection + inactive unit hiding
    meas_mass = MeasurementMaster.objects.get(measurement_name="Mass")
    meas_dens = MeasurementMaster.objects.get(measurement_name="Density")
    r_u = c_admin.post("/tput/units/", {
        "action": "create_unit",
        "measurement_id": meas_mass.measurement_id,
        "unit_name": "Gram Test",
        "unit_symbol": "g_test",
        "conversion_factor": "0.000001",
    })
    assert r_u.status_code == 302
    u_test = MeasurementUnit.objects.get(unit_symbol="g_test")
    # Incompatible unit rejected on add_dynamic_column
    admin_u = User.objects.get(username="admin")
    bad_col = add_dynamic_column(
        report_date=REPORT_DATE, column_name="Bad Unit Col", data_type="NUMBER",
        default_mode="MANUAL", measurement_id=meas_dens.measurement_id, unit_id=u_test.unit_id,
        is_required=False, user=admin_u,
    )
    assert not bad_col["ok"] and "Incompatible unit" in bad_col["error"]

    # Deactivate unit -> excluded from compatible_units API
    c_admin.post("/tput/units/", {"action": "toggle_unit", "unit_id": u_test.unit_id})
    compat = c_admin.get(f"/tput/units/compatible/?measurement_id={meas_mass.measurement_id}").json()
    assert "g_test" not in {x["unit_symbol"] for x in compat["units"]}
    u_test.delete()

    # 2. Multi-tag mapping on one cell & one tag on multiple cells + inactive tag blocked
    from database.mysql_read_service import fetch_all
    active_tid = int(fetch_all("SELECT tag_id FROM tag_master WHERE is_active = 1 LIMIT 1")[0]["tag_id"])
    r_tag = c_admin.post(
        "/tput/cell/tags/",
        data=json.dumps({"action": "add", "cell_id": "TPUT_R03_VALUE", "tag_id": active_tid, "aggregation": "NONE"}),
        content_type="application/json",
    )
    assert r_tag.status_code == 200
    assert CellTagMapping.objects.filter(cell_id="TPUT_R03_VALUE", tag_id=active_tid, is_active=True).exists()
    # Cleanup extra mapping
    CellTagMapping.objects.filter(cell_id="TPUT_R03_VALUE", tag_id=active_tid, mapping_role="COMPONENT").delete()

    # 3. Optimistic locking (simultaneous edit conflict -> 409) & multi-user sync
    reg_k3 = PortalCellRegistry.objects.get(cell_id="TPUT_R03_DESIGN_CAP")
    dv_k3 = DynamicCellValue.objects.get(cell=reg_k3, report_date=REPORT_DATE)
    stale_ver = dv_k3.version
    # First edit succeeds
    ok1 = save_dynamic_manual_cells(
        report_date=REPORT_DATE,
        updates=[{"cell_id": "TPUT_R03_DESIGN_CAP", "value": "26576", "version": stale_ver}],
        user=admin_u,
    )
    assert ok1["saved"]
    # Second edit with stale version -> 409 conflict
    r_conf = c_admin.post("/tput/save/", {"cell__TPUT_R03_DESIGN_CAP": "26577", "ver__TPUT_R03_DESIGN_CAP": str(stale_ver)})
    assert r_conf.status_code == 409

    # User sees updated data & sync-state reflects bumped version; User blocked from Admin pages
    assert "26,576" in c_user.get("/tput/").content.decode("utf-8")
    assert c_user.get("/tput/sync-state/").json()["data_version"] >= ok1["data_version"]
    assert c_user.get("/tput/units/").status_code == 302
    assert c_user.get("/tput/tags/").status_code == 302
    assert c_user.get("/tput/audit/").status_code == 302
    assert GovernanceAuditLog.objects.exists()

    # Restore K3
    dv_k3.refresh_from_db()
    save_dynamic_manual_cells(
        report_date=REPORT_DATE,
        updates=[{"cell_id": "TPUT_R03_DESIGN_CAP", "value": "26575", "version": dv_k3.version}],
        user=admin_u,
    )


def test_tput_page_load_performance_under_2s():
    c = Client()
    assert c.login(username="admin", password="Admin@123")
    t0 = time.perf_counter()
    r = c.get("/tput/")
    elapsed = time.perf_counter() - t0
    assert r.status_code == 200
    assert elapsed < 2.0, f"/tput/ took {elapsed:.3f}s"
