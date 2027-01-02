"""Views for Dynamic Database-Driven T'Put Report, Units, Tags, Modes, Audit & Live Sync."""

from datetime import date
import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import redirect, render

from accounts.models import is_portal_admin
from database.mysql_connection import get_mysql_connection
from database.mysql_read_service import fetch_all
from database.mysql_schema_inspector import inspect_mysql_tables
from reports.models import (
    CellTagMapping,
    GovernanceAuditLog,
    MeasurementMaster,
    MeasurementUnit,
    PortalCellRegistry,
    ReportingTable,
    TableColumn,
    TPutFormula,
    TPutFormulaAudit,
)
from reports.services.dynamic_seed_service import ensure_dynamic_tput_seeded
from reports.services.dynamic_tput_service import (
    add_dynamic_column,
    add_dynamic_row,
    create_tag_in_master,
    get_dynamic_tput_table,
    preview_source_configuration,
    save_dynamic_manual_cells,
    save_source_configuration,
    search_active_phd_tags,
    soft_delete_dynamic_column,
    soft_delete_dynamic_row,
    switch_cell_mode,
    update_column_config,
)
from reports.services.tput_formula_engine import preview_tput_formula, save_tput_formula

DEFAULT_REPORT_DATE = date(2026, 12, 7)


@login_required
def home_view(request):
    return render(
        request,
        "reports/home.html",
        {
            "is_admin": is_portal_admin(request.user),
            "tables": inspect_mysql_tables(),
            "active_nav": "home",
        },
    )


@login_required
def tput_view(request):
    """Dynamic database-driven T'Put view (shared layout for User read-only and Admin)."""
    admin_flag = is_portal_admin(request.user)
    table_data = get_dynamic_tput_table(DEFAULT_REPORT_DATE, include_hidden_cols=False)
    all_columns = (
        list(TableColumn.objects.filter(table=table_data["table"], is_active=True).select_related("measurement", "unit").order_by("display_order", "column_id"))
        if admin_flag else []
    )
    measurements = list(MeasurementMaster.objects.filter(is_active=True)) if admin_flag else []
    active_units = list(MeasurementUnit.objects.filter(is_active=True).select_related("measurement")) if admin_flag else []
    active_tags = fetch_all("SELECT tag_id, tag_name, description FROM tag_master WHERE is_active = 1 ORDER BY tag_name") if admin_flag else []

    return render(
        request,
        "reports/tput.html",
        {
            "is_admin": admin_flag,
            "report_date": DEFAULT_REPORT_DATE,
            "table_data": table_data,
            "all_columns": all_columns,
            "measurements": measurements,
            "active_units": active_units,
            "active_tags": active_tags,
            "active_nav": "tput",
        },
    )


@login_required
def tput_save_view(request):
    """Admin-only manual cell save with optimistic locking."""
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Read-only access: only Admin can modify T'Put values.")
    if request.method != "POST":
        return redirect("reports:tput")

    updates = []
    for k, v in request.POST.items():
        if k.startswith("cell__"):
            cid = k[len("cell__"):]
            ver_str = request.POST.get(f"ver__{cid}")
            updates.append({
                "cell_id": cid,
                "value": v,
                "version": int(ver_str) if ver_str and ver_str.isdigit() else None,
            })

    res = save_dynamic_manual_cells(report_date=DEFAULT_REPORT_DATE, updates=updates, user=request.user)
    if res.get("conflict"):
        messages.error(request, res["error"])
        table_data = get_dynamic_tput_table(DEFAULT_REPORT_DATE, include_hidden_cols=False)
        all_columns = list(TableColumn.objects.filter(table=table_data["table"], is_active=True).select_related("measurement", "unit").order_by("display_order", "column_id"))
        return render(
            request,
            "reports/tput.html",
            {
                "is_admin": True,
                "report_date": DEFAULT_REPORT_DATE,
                "table_data": table_data,
                "all_columns": all_columns,
                "measurements": list(MeasurementMaster.objects.filter(is_active=True)),
                "active_units": list(MeasurementUnit.objects.filter(is_active=True).select_related("measurement")),
                "active_tags": fetch_all("SELECT tag_id, tag_name, description FROM tag_master WHERE is_active = 1 ORDER BY tag_name"),
                "active_nav": "tput",
            },
            status=409,
        )
    if res.get("count"):
        messages.success(request, f"Saved {res['count']} cell change(s) in MySQL.")
    else:
        messages.info(request, "No changes detected.")
    return redirect("reports:tput")


def tput_sync_state_api(request):
    """Live synchronization endpoint returning current ReportingTable.data_version and auth status."""
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "session_expired": True}, status=401)
    tbl = ReportingTable.objects.filter(table_id="TPUT_MAIN").first()
    return JsonResponse({
        "ok": True,
        "data_version": tbl.data_version if tbl else 1,
        "is_admin": is_portal_admin(request.user),
        "username": request.user.username,
    })


@login_required
def row_add_view(request):
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Admin required.")
    if request.method == "POST":
        rname = (request.POST.get("row_name") or "").strip()
        if rname:
            add_dynamic_row(report_date=DEFAULT_REPORT_DATE, row_name=rname, user=request.user)
            messages.success(request, f"Added row '{rname}' with permanent Cell IDs.")
    return redirect("reports:tput")


@login_required
def row_delete_view(request):
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Admin required.")
    if request.method == "POST":
        res = soft_delete_dynamic_row(row_pk=int(request.POST.get("row_pk", 0)), user=request.user)
        if res["ok"]:
            messages.success(request, "Row soft-deleted.")
        else:
            messages.error(request, res["error"])
    return redirect("reports:tput")


@login_required
def column_add_view(request):
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Admin required.")
    if request.method == "POST":
        mid = request.POST.get("measurement_id")
        uid = request.POST.get("unit_id")
        res = add_dynamic_column(
            report_date=DEFAULT_REPORT_DATE,
            column_name=request.POST.get("column_name") or "New Column",
            data_type=request.POST.get("data_type") or "NUMBER",
            default_mode=request.POST.get("default_mode") or "MANUAL",
            measurement_id=int(mid) if mid and mid.isdigit() else None,
            unit_id=int(uid) if uid and uid.isdigit() else None,
            is_required=bool(request.POST.get("is_required")),
            user=request.user,
        )
        if res["ok"]:
            messages.success(request, f"Added column '{res['column'].column_name}' and generated Cell IDs.")
        else:
            messages.error(request, res["error"])
    return redirect("reports:tput")


@login_required
def column_update_view(request):
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Admin required.")
    if request.method == "POST":
        mid = request.POST.get("measurement_id")
        uid = request.POST.get("unit_id")
        res = update_column_config(
            column_id=int(request.POST.get("column_id", 0)),
            column_name=request.POST.get("column_name") or "",
            display_order=int(request.POST.get("display_order", 1)),
            is_visible=bool(request.POST.get("is_visible")),
            measurement_id=int(mid) if mid and mid.isdigit() else None,
            unit_id=int(uid) if uid and uid.isdigit() else None,
            user=request.user,
        )
        if res["ok"]:
            messages.success(request, "Updated column configuration.")
        else:
            messages.error(request, res["error"])
    return redirect("reports:tput")


@login_required
def column_delete_view(request):
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Admin required.")
    if request.method == "POST":
        res = soft_delete_dynamic_column(column_id=int(request.POST.get("column_id", 0)), user=request.user)
        if res["ok"]:
            messages.success(request, "Column soft-deleted.")
        else:
            messages.error(request, res["error"])
    return redirect("reports:tput")


@login_required
def cell_mode_switch_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)
    p = json.loads(request.body.decode("utf-8"))
    res = switch_cell_mode(
        report_date=DEFAULT_REPORT_DATE,
        cell_id=(p.get("cell_id") or "").strip(),
        new_mode=(p.get("new_mode") or "").strip(),
        user=request.user,
        confirmed=bool(p.get("confirmed", False)),
        change_reason=(p.get("change_reason") or "").strip(),
    )
    return JsonResponse(res, status=200 if res.get("ok") else 400)


@login_required
def cell_tag_mapping_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)

    p = json.loads(request.body.decode("utf-8"))
    action = p.get("action")
    cid = (p.get("cell_id") or "").strip()
    reg = PortalCellRegistry.objects.filter(cell_id=cid).first()
    if not reg:
        return JsonResponse({"ok": False, "error": "Cell not found."}, status=404)

    if action == "add":
        tag_id = int(p.get("tag_id"))
        tm = fetch_all("SELECT tag_id, tag_name, is_active FROM tag_master WHERE tag_id = %s", [tag_id])
        if not tm or not tm[0]["is_active"]:
            return JsonResponse({"ok": False, "error": "Tag is inactive or does not exist."}, status=400)
        seq = CellTagMapping.objects.filter(cell=reg, is_active=True).count() + 1
        CellTagMapping.objects.create(
            cell=reg,
            tag_id=tag_id,
            tag_name=tm[0]["tag_name"],
            mapping_role=p.get("role") or "COMPONENT",
            sequence_order=seq,
            aggregation_method=p.get("aggregation") or "NONE",
            is_active=True,
            created_by=request.user,
        )
        GovernanceAuditLog.objects.create(
            event_type="TAG_MAP", target_id=cid, cell_id=cid, new_value=f"ADD {tm[0]['tag_name']}", actor=request.user
        )
    elif action == "remove":
        mid = int(p.get("mapping_id"))
        m = CellTagMapping.objects.filter(mapping_id=mid, cell=reg).first()
        if m:
            m.is_active = False
            m.save(update_fields=["is_active"])
            GovernanceAuditLog.objects.create(
                event_type="TAG_MAP", target_id=cid, cell_id=cid, old_value=m.tag_name, new_value="REMOVED", actor=request.user
            )
    elif action == "reorder":
        order_ids = p.get("mapping_ids") or []
        for idx, mid in enumerate(order_ids, 1):
            CellTagMapping.objects.filter(mapping_id=mid, cell=reg).update(sequence_order=idx)

    ReportingTable.objects.filter(table_id="TPUT_MAIN").update(data_version=ReportingTable.objects.get(table_id="TPUT_MAIN").data_version + 1)
    tags = [
        {"mapping_id": m.mapping_id, "tag_id": m.tag_id, "tag_name": m.tag_name, "role": m.mapping_role, "order": m.sequence_order, "aggregation": m.aggregation_method}
        for m in CellTagMapping.objects.filter(cell=reg, is_active=True).order_by("sequence_order", "mapping_id")
    ]
    return JsonResponse({"ok": True, "tags": tags})


@login_required
def tag_master_search_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)
    q = (request.GET.get("q") or "").strip()
    return JsonResponse({"ok": True, "results": search_active_phd_tags(q, limit=40)})


@login_required
def cell_source_preview_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)
    p = json.loads(request.body.decode("utf-8"))
    raw_ids = p.get("tag_ids") or []
    try:
        tag_ids = [int(x) for x in raw_ids]
    except (TypeError, ValueError):
        return JsonResponse({"ok": False, "valid": False, "errors": ["Invalid tag IDs."]}, status=400)
    res = preview_source_configuration(
        report_date=DEFAULT_REPORT_DATE,
        cell_id=(p.get("cell_id") or "").strip(),
        source_system=(p.get("source_system") or "PHD").strip(),
        tag_ids=tag_ids,
        aggregation=(p.get("aggregation") or "AVG").strip(),
    )
    return JsonResponse(res, status=200 if res.get("ok") else 400)


@login_required
def cell_source_save_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)
    p = json.loads(request.body.decode("utf-8"))
    raw_ids = p.get("tag_ids") or []
    try:
        tag_ids = [int(x) for x in raw_ids]
    except (TypeError, ValueError):
        return JsonResponse({"ok": False, "errors": ["Invalid tag IDs."]}, status=400)
    res = save_source_configuration(
        report_date=DEFAULT_REPORT_DATE,
        cell_id=(p.get("cell_id") or "").strip(),
        source_system=(p.get("source_system") or "PHD").strip(),
        tag_ids=tag_ids,
        aggregation=(p.get("aggregation") or "AVG").strip(),
        change_reason=(p.get("change_reason") or "").strip(),
        user=request.user,
    )
    return JsonResponse(res, status=200 if res.get("ok") else 400)


def _get_dynamic_base_cells(report_date: date) -> dict:
    td = get_dynamic_tput_table(report_date, include_hidden_cols=True)
    base = {}
    for row in td["rows"]:
        for c in row["cells"]:
            meta = td["cell_meta_map"][c["cell_id"]]
            val = c["display"]
            if c["is_numeric"] and val != "":
                try:
                    val = float(str(val).replace(",", ""))
                except ValueError:
                    pass
            base[c["cell_id"]] = val
            if meta.get("excel_cell"):
                base[meta["excel_cell"]] = val
    return base


@login_required
def tput_formula_preview_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"valid": False, "errors": ["Forbidden"]}, status=403)
    if request.method != "POST":
        return JsonResponse({"valid": False, "errors": ["POST required"]}, status=405)
    payload = json.loads(request.body.decode("utf-8"))
    base = _get_dynamic_base_cells(DEFAULT_REPORT_DATE)
    res = preview_tput_formula(
        formula_id=(payload.get("formula_id") or "").strip(),
        proposed_expression=payload.get("formula_expression") or "",
        base_cells=base,
    )
    return JsonResponse(res, status=200 if res.get("valid") else 400)


@login_required
def tput_formula_save_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"saved": False, "errors": ["Forbidden"]}, status=403)
    if request.method != "POST":
        return JsonResponse({"saved": False, "errors": ["POST required"]}, status=405)
    payload = json.loads(request.body.decode("utf-8"))
    base = _get_dynamic_base_cells(DEFAULT_REPORT_DATE)
    res = save_tput_formula(
        formula_id=(payload.get("formula_id") or "").strip(),
        proposed_expression=payload.get("formula_expression") or "",
        change_reason=(payload.get("change_reason") or "").strip(),
        base_cells=base,
        user=request.user,
    )
    return JsonResponse(res, status=200 if res.get("saved") else 400)


@login_required
def cell_registry_search_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"error": "Forbidden"}, status=403)
    from reports.services.cell_registry_service import search_cell_registry

    return JsonResponse({"results": search_cell_registry(request.GET.get("q") or "", limit=25)})


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def unit_management_view(request):
    """Dedicated Unit & Measurement Management page."""
    ensure_dynamic_tput_seeded(DEFAULT_REPORT_DATE)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_unit":
            meas = MeasurementMaster.objects.filter(measurement_id=request.POST.get("measurement_id"), is_active=True).first()
            uname = (request.POST.get("unit_name") or "").strip()
            usym = (request.POST.get("unit_symbol") or "").strip()
            cf = float(request.POST.get("conversion_factor") or 1.0)
            if not meas or not uname or not usym:
                messages.error(request, "Measurement category, unit name, and symbol are required.")
            elif MeasurementUnit.objects.filter(measurement=meas, unit_symbol=usym).exists():
                messages.error(request, f"Unit '{usym}' already exists in '{meas.measurement_name}'.")
            else:
                u = MeasurementUnit.objects.create(
                    measurement=meas, unit_name=uname, unit_symbol=usym, conversion_factor=cf, is_active=True, created_by=request.user
                )
                GovernanceAuditLog.objects.create(
                    event_type="UNIT_CREATE", target_id=usym, new_value=f"{uname} ({meas.measurement_name})", actor=request.user
                )
                messages.success(request, f"Created unit '{u.unit_symbol}'.")
        elif action == "toggle_unit":
            u = MeasurementUnit.objects.filter(unit_id=request.POST.get("unit_id")).first()
            if u:
                u.is_active = not u.is_active
                u.save(update_fields=["is_active", "updated_at"])
                messages.success(request, f"Updated '{u.unit_symbol}' active={u.is_active}.")
        return redirect("reports:unit_management")

    return render(
        request,
        "reports/unit_management.html",
        {
            "is_admin": True,
            "measurements": MeasurementMaster.objects.all(),
            "units": MeasurementUnit.objects.select_related("measurement").all(),
            "active_nav": "unit_management",
        },
    )


@login_required
def compatible_units_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"error": "Forbidden"}, status=403)
    mid = request.GET.get("measurement_id")
    qs = MeasurementUnit.objects.filter(is_active=True)
    if mid and mid.isdigit():
        qs = qs.filter(measurement_id=int(mid))
    return JsonResponse({"units": [{"unit_id": u.unit_id, "unit_symbol": u.unit_symbol, "unit_name": u.unit_name} for u in qs]})


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def tag_management_view(request):
    """Dedicated Tag Management page backed by MySQL tag_master."""
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_tag":
            uid = request.POST.get("unit_id")
            res = create_tag_in_master(
                tag_name=request.POST.get("tag_name") or "",
                description=request.POST.get("description") or "",
                unit_id=int(uid) if uid and uid.isdigit() else None,
                tag_type=request.POST.get("tag_type") or "PHYSICAL",
                user=request.user,
            )
            if res["ok"]:
                messages.success(request, f"Created tag '{res['tag_name']}' (tag_id={res['tag_id']}).")
            else:
                messages.error(request, res["error"])
        elif action == "toggle_tag":
            tid = int(request.POST.get("tag_id", 0))
            with get_mysql_connection() as conn:
                cur = conn.cursor()
                cur.execute("UPDATE tag_master SET is_active = NOT COALESCE(is_active, 1) WHERE tag_id = %s", (tid,))
                conn.commit()
                cur.close()
            messages.success(request, f"Toggled active status for tag_id={tid}.")
        return redirect("reports:tag_management")

    tags = fetch_all(
        "SELECT tm.tag_id, tm.tag_name, tm.description, tm.tag_type, tm.source_sheet, tm.is_active, um.unit_name "
        "FROM tag_master tm LEFT JOIN unit_master um ON um.unit_id = tm.unit_id ORDER BY tm.tag_id DESC LIMIT 120"
    )
    iocl_units = fetch_all("SELECT unit_id, unit_name FROM unit_master ORDER BY unit_name")
    return render(
        request,
        "reports/tag_management.html",
        {"is_admin": True, "tags": tags, "iocl_units": iocl_units, "active_nav": "tag_management"},
    )


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def audit_history_view(request):
    """Dedicated Audit & Change History page."""
    gov_logs = GovernanceAuditLog.objects.select_related("actor").all()[:150]
    formula_logs = TPutFormulaAudit.objects.select_related("changed_by", "formula").all()[:100]
    return render(
        request,
        "reports/audit_history.html",
        {"is_admin": True, "gov_logs": gov_logs, "formula_logs": formula_logs, "active_nav": "audit_history"},
    )
