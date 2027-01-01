"""Views for T'Put reporting, Admin manual edits, and T'Put Formula Editor APIs."""

from datetime import date
import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import redirect, render

from accounts.models import is_portal_admin
from database.mysql_schema_inspector import inspect_mysql_tables
from reports.models import TPutManualEdit
from reports.services.tput_formula_engine import preview_tput_formula, save_tput_formula
from reports.services.tput_service import (
    EDITABLE_COL_LETTERS,
    build_tput_base_cells,
    get_tput_table_data,
)

DEFAULT_REPORT_DATE = date(2026, 12, 7)


@login_required
def home_view(request):
    tables = inspect_mysql_tables()
    return render(
        request,
        "reports/home.html",
        {
            "is_admin": is_portal_admin(request.user),
            "tables": tables,
            "active_nav": "home",
        },
    )


@login_required
def tput_view(request):
    """Display T'puts!A2:O21 for both User (read-only) and Admin (K/M editable + Formula Editor)."""
    table_data = get_tput_table_data(DEFAULT_REPORT_DATE)
    return render(
        request,
        "reports/tput.html",
        {
            "is_admin": is_portal_admin(request.user),
            "report_date": DEFAULT_REPORT_DATE,
            "table_data": table_data,
            "active_nav": "tput",
        },
    )


@login_required
def tput_save_view(request):
    """Admin-only POST handler saving ONLY approved Design Capacity (K) and Density (M) edits."""
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Read-only access: only Admin can modify Design Capacity or Density.")
    if request.method != "POST":
        return redirect("reports:tput")

    table_data = get_tput_table_data(DEFAULT_REPORT_DATE)
    allowed_cells: dict[str, tuple[int, str, str, str, str]] = {}
    for row in table_data["rows"]:
        for cell in row["cells"]:
            if cell["editable"] and cell["col_letter"] in EDITABLE_COL_LETTERS:
                allowed_cells[cell["cell_key"]] = (
                    row["row_index"],
                    cell["col_letter"],
                    cell["col_name"],
                    row["process_name"],
                    cell["display"],
                )

    saved = 0
    for post_key, raw_val in request.POST.items():
        if not post_key.startswith("cell__"):
            continue
        cell_key = post_key[len("cell__"):]
        if cell_key not in allowed_cells:
            continue
        row_idx, col_l, col_name, proc_name, old_disp = allowed_cells[cell_key]
        new_text = (raw_val or "").strip()
        if new_text == old_disp:
            continue
        try:
            num_val = float(new_text.replace(",", "")) if new_text != "" else None
        except ValueError:
            num_val = None

        TPutManualEdit.objects.update_or_create(
            report_date=DEFAULT_REPORT_DATE,
            row_index=row_idx,
            column_letter=col_l,
            defaults={
                "field_label": col_name,
                "process_name": proc_name,
                "value_text": new_text,
                "numeric_value": num_val,
                "updated_by": request.user,
            },
        )
        saved += 1

    if saved:
        messages.success(request, f"Saved {saved} T'Put manual edit(s) to MySQL (TPutManualEdit).")
    else:
        messages.info(request, "No changes detected.")
    return redirect("reports:tput")


@login_required
def tput_formula_preview_api(request):
    """Admin-only JSON endpoint for Verify & Preview of a T'Put formula."""
    if not is_portal_admin(request.user):
        return JsonResponse({"valid": False, "errors": ["Forbidden: Admin access required."]}, status=403)
    if request.method != "POST":
        return JsonResponse({"valid": False, "errors": ["POST required."]}, status=405)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"valid": False, "errors": ["Invalid JSON."]}, status=400)

    base_cells, _, _, _ = build_tput_base_cells(DEFAULT_REPORT_DATE)
    res = preview_tput_formula(
        formula_id=(payload.get("formula_id") or "").strip(),
        proposed_expression=payload.get("formula_expression") or "",
        base_cells=base_cells,
    )
    return JsonResponse(res, status=200 if res.get("valid") else 400)


@login_required
def tput_formula_save_api(request):
    """Admin-only JSON endpoint to Confirm & Save a verified T'Put formula to MySQL."""
    if not is_portal_admin(request.user):
        return JsonResponse({"saved": False, "errors": ["Forbidden: Admin access required."]}, status=403)
    if request.method != "POST":
        return JsonResponse({"saved": False, "errors": ["POST required."]}, status=405)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"saved": False, "errors": ["Invalid JSON."]}, status=400)

    base_cells, _, _, _ = build_tput_base_cells(DEFAULT_REPORT_DATE)
    res = save_tput_formula(
        formula_id=(payload.get("formula_id") or "").strip(),
        proposed_expression=payload.get("formula_expression") or "",
        change_reason=(payload.get("change_reason") or "").strip(),
        base_cells=base_cells,
        user=request.user,
    )
    return JsonResponse(res, status=200 if res.get("saved") else 400)


@login_required
def cell_registry_search_api(request):
    """Admin-only searchable cell registry autocomplete for Formula Editor."""
    if not is_portal_admin(request.user):
        return JsonResponse({"error": "Forbidden"}, status=403)
    from reports.services.cell_registry_service import search_cell_registry

    q = (request.GET.get("q") or "").strip()
    return JsonResponse({"results": search_cell_registry(q, limit=25)})
