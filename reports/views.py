"""Django views with strict User (read-only) and Admin (inline editable) role separation."""

from datetime import date
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import is_portal_admin
from reports.models import (
    AdminCellOverride,
    CellEditAuditLog,
    ReportingConfig,
    TPutFieldMaster,
    TPutManualValue,
)
from reports.services.tput_data_service import get_tput_data_only
from reports.services.daily_report_service import (
    EDITABLE_BY_KEY,
    _cached_tier3_and_tier4,
    build_tier_context,
)
from reports.services.phd_service import fetch_phd_date_bounds

DEFAULT_SCOPE_DATE = date(2026, 12, 7)


def _get_permitted_dates() -> list[date]:
    if not ReportingConfig.objects.exists():
        ReportingConfig.objects.create(
            report_date=DEFAULT_SCOPE_DATE,
            is_active=True,
            description="7 December 2026 Reporting Scope",
        )
    return list(ReportingConfig.objects.filter(is_active=True).order_by("-report_date").values_list("report_date", flat=True))


def _resolve_date(request) -> tuple[date, list[date]]:
    permitted = _get_permitted_dates()
    selected = permitted[0] if permitted else DEFAULT_SCOPE_DATE
    req_str = request.GET.get("date") or request.POST.get("date")
    if req_str:
        try:
            parsed = date.fromisoformat(req_str)
            if parsed in permitted:
                selected = parsed
        except ValueError:
            pass
    return selected, permitted


@login_required
def home_dashboard_view(request):
    """Role-separated landing page: Daily Reporting (USER) or Admin Dashboard (ADMIN)."""
    selected_date, permitted_dates = _resolve_date(request)
    admin_flag = is_portal_admin(request.user)
    try:
        phd_min, phd_max = fetch_phd_date_bounds()
    except Exception:
        phd_min, phd_max = None, None

    t3_ctx = build_tier_context(3, selected_date)
    d3_02_tbl = next((t for t in t3_ctx["tables"] if t["id"] == "D3-02"), None)

    if admin_flag:
        recent_edits = CellEditAuditLog.objects.select_related("changed_by").all()[:15]
        active_overrides = AdminCellOverride.objects.filter(report_date=selected_date).select_related("updated_by")
        return render(
            request,
            "reports/admin_dashboard.html",
            {
                "is_admin": True,
                "selected_date": selected_date,
                "permitted_dates": permitted_dates,
                "phd_min": phd_min,
                "phd_max": phd_max,
                "d3_02_tbl": d3_02_tbl,
                "recent_edits": recent_edits,
                "active_overrides": active_overrides,
            },
        )

    return render(
        request,
        "reports/user_home.html",
        {
            "is_admin": False,
            "selected_date": selected_date,
            "permitted_dates": permitted_dates,
            "phd_min": phd_min,
            "phd_max": phd_max,
            "d3_02_tbl": d3_02_tbl,
        },
    )


@login_required
def tier_view(request, tier_num: int):
    """Shared Tier 1-4 report view. Read-only for USER, inline editable for ADMIN."""
    if tier_num not in (1, 2, 3, 4):
        return redirect("reports:home")

    selected_date, permitted_dates = _resolve_date(request)
    sheet_param = request.GET.get("sheet") or request.POST.get("sheet")
    admin_flag = is_portal_admin(request.user)

    if request.method == "POST":
        if not admin_flag:
            return HttpResponseForbidden("Read-only access: only Admin can edit permitted manual inputs.")

        table_id = request.POST.get("table_id", "")
        saved_count = 0
        for field_name, raw_val in request.POST.items():
            if not field_name.startswith("cell_"):
                continue
            cell_key = field_name[len("cell_"):]
            if cell_key not in EDITABLE_BY_KEY:
                continue
            label, min_v, max_v = EDITABLE_BY_KEY[cell_key]
            raw_str = (raw_val or "").strip()
            if raw_str == "":
                continue
            try:
                new_val = float(raw_str)
            except ValueError:
                messages.error(request, f"Invalid numeric value for {label}: {raw_str}")
                continue
            if not (min_v <= new_val <= max_v):
                messages.error(request, f"{label} must be between {min_v} and {max_v}.")
                continue

            existing = AdminCellOverride.objects.filter(report_date=selected_date, cell_key=cell_key).first()
            old_val = existing.value if existing else None
            if old_val is not None and abs(old_val - new_val) < 1e-9:
                continue

            AdminCellOverride.objects.update_or_create(
                report_date=selected_date,
                cell_key=cell_key,
                defaults={
                    "tier": tier_num,
                    "sheet_name": sheet_param or f"Tier {tier_num}",
                    "table_id": table_id,
                    "label": label,
                    "value": new_val,
                    "updated_by": request.user,
                },
            )
            CellEditAuditLog.objects.create(
                report_date=selected_date,
                tier=tier_num,
                sheet_name=sheet_param or f"Tier {tier_num}",
                table_id=table_id,
                cell_key=cell_key,
                label=label,
                old_value=old_val,
                new_value=new_val,
                changed_by=request.user,
            )
            saved_count += 1

        if saved_count > 0:
            _cached_tier3_and_tier4.cache_clear()
            messages.success(request, f"Saved {saved_count} manual input change(s) in {table_id}.")
        else:
            messages.info(request, "No changes detected.")

        qs = urlencode({"date": selected_date.isoformat(), **({"sheet": sheet_param} if sheet_param else {})})
        return redirect(f"/tier/{tier_num}/?{qs}")

    ctx = build_tier_context(tier_num, selected_date, sheet_param=sheet_param)
    return render(
        request,
        "reports/tier_view.html",
        {
            "is_admin": admin_flag,
            "selected_date": selected_date,
            "permitted_dates": permitted_dates,
            **ctx,
        },
    )


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def admin_config_view(request):
    """Admin-only permitted reporting dates configuration."""
    _get_permitted_dates()
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_date":
            date_str = request.POST.get("report_date")
            desc = (request.POST.get("description") or "").strip() or "Permitted Reporting Date"
            try:
                dt = date.fromisoformat(date_str)
                cfg, created = ReportingConfig.objects.get_or_create(
                    report_date=dt,
                    defaults={"is_active": True, "description": desc},
                )
                if not created:
                    cfg.is_active = True
                    cfg.description = desc
                    cfg.save()
                messages.success(request, f"Enabled reporting date {dt}.")
            except (TypeError, ValueError):
                messages.error(request, "Invalid date format.")
            return redirect("reports:admin_config")

        if action == "toggle_date":
            cfg = get_object_or_404(ReportingConfig, id=request.POST.get("config_id"))
            cfg.is_active = not cfg.is_active
            cfg.save(update_fields=["is_active"])
            messages.success(request, f"Updated {cfg.report_date} active={cfg.is_active}.")
            return redirect("reports:admin_config")

    configs = ReportingConfig.objects.all().order_by("-report_date")
    return render(request, "reports/admin_config.html", {"is_admin": True, "configs": configs})


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def admin_history_view(request):
    """Admin-only audit trail of all inline cell edits and active overrides."""
    audit_logs = CellEditAuditLog.objects.select_related("changed_by").all()[:200]
    overrides = AdminCellOverride.objects.select_related("updated_by").all()
    return render(
        request,
        "reports/admin_history.html",
        {
            "is_admin": True,
            "audit_logs": audit_logs,
            "overrides": overrides,
        },
    )


# =============================================================================
# T'Put Database-Driven & Formula-Editable Views
# =============================================================================


@login_required
def tput_sheet_view(request):
    """Unified T'Put view (Data Display Only): read-only for USER, manual/design editable for ADMIN."""
    selected_date, permitted_dates = _resolve_date(request)
    admin_flag = is_portal_admin(request.user)
    data = get_tput_data_only(selected_date)

    return render(
        request,
        "reports/tput_sheet.html",
        {
            "is_admin": admin_flag,
            "selected_date": selected_date,
            "permitted_dates": permitted_dates,
            "main_rows": data["main_rows"],
            "scratch_cells": data["scratch_cells"],
        },
    )


@login_required
def tput_save_values_view(request):
    """Admin-only inline save of T'Put manual & design values."""
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Only Admin can edit T'Put manual/design values.")
    if request.method != "POST":
        return redirect("reports:tput_sheet")

    selected_date, _ = _resolve_date(request)
    updated = 0
    for key, raw_val in request.POST.items():
        if not key.startswith("tput_val_"):
            continue
        field_id = key[len("tput_val_"):]
        fobj = TPutFieldMaster.objects.filter(field_id=field_id, is_editable=True).first()
        if not fobj:
            continue
        val_str = (raw_val or "").strip()
        if val_str == "":
            continue
        try:
            new_val = float(val_str)
        except ValueError:
            messages.error(request, f"Invalid number for {fobj.field_name}: {val_str}")
            continue
        if new_val < 0:
            messages.error(request, f"{fobj.field_name} cannot be negative.")
            continue

        mv, _ = TPutManualValue.objects.get_or_create(field=fobj, reporting_date=selected_date)
        if mv.value is None or abs(mv.value - new_val) > 1e-9:
            old_v = mv.value
            mv.value = new_val
            mv.updated_by = request.user
            mv.save()
            CellEditAuditLog.objects.create(
                report_date=selected_date,
                tier=1,
                sheet_name="T'puts",
                table_id="TBL_TPUT_MAIN",
                cell_key=field_id,
                label=fobj.field_name,
                old_value=old_v,
                new_value=new_val,
                changed_by=request.user,
            )
            updated += 1

    if updated:
        messages.success(request, f"Updated {updated} T'Put manual/design value(s) and recalculated.")
    else:
        messages.info(request, "No manual/design values changed.")
    return redirect(f"/tput/?date={selected_date.isoformat()}")


@login_required
def tput_formula_preview_view(request):
    """Admin-only JSON endpoint to validate and preview a formula edit before confirmation."""
    if not is_portal_admin(request.user):
        return JsonResponse({"valid": False, "error": "Forbidden: Admin role required."}, status=403)
    if request.method != "POST":
        return JsonResponse({"valid": False, "error": "POST required."}, status=405)

    selected_date, _ = _resolve_date(request)
    field_id = (request.POST.get("field_id") or "").strip()
    new_expr = (request.POST.get("formula_expression") or "").strip()
    try:
        preview = preview_formula_change(field_id, new_expr, selected_date)
        return JsonResponse(preview)
    except FormulaValidationError as exc:
        return JsonResponse({"valid": False, "error": str(exc)}, status=400)


@login_required
def tput_formula_save_view(request):
    """Admin-only endpoint to confirm and save a validated formula change."""
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Only Admin can edit T'Put formulas.")
    if request.method != "POST":
        return redirect("reports:tput_sheet")

    selected_date, _ = _resolve_date(request)
    field_id = (request.POST.get("field_id") or "").strip()
    new_expr = (request.POST.get("formula_expression") or "").strip()
    reason = (request.POST.get("change_reason") or "").strip()
    try:
        fm = save_formula_change(field_id, new_expr, request.user, change_reason=reason, report_date=selected_date)
        messages.success(request, f"Saved {fm.formula_id} (v{fm.formula_version}) and recalculated T'Put.")
    except FormulaValidationError as exc:
        messages.error(request, f"Formula not saved: {exc}")
    return redirect(f"/tput/?date={selected_date.isoformat()}")


@login_required
def tput_formula_rollback_view(request):
    """Admin-only endpoint to roll back a field's formula to a prior version."""
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Only Admin can roll back T'Put formulas.")
    if request.method != "POST":
        return redirect("reports:tput_sheet")

    selected_date, _ = _resolve_date(request)
    field_id = (request.POST.get("field_id") or "").strip()
    try:
        target_ver = int(request.POST.get("target_version", "1"))
        fm = rollback_formula_version(field_id, target_ver, request.user, report_date=selected_date)
        messages.success(request, f"Rolled back {field_id} to v{target_ver} (new active {fm.formula_id}).")
    except Exception as exc:
        messages.error(request, f"Rollback failed: {exc}")
    return redirect(f"/tput/?date={selected_date.isoformat()}")
