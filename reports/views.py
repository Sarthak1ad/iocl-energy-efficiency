"""Django views for Daily E&L Reporting (USER) and Review/Approval (ADMIN)."""

from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import is_portal_admin
from reports.models import ReportAuditLog, ReportingConfig, ReportSubmission
from reports.services.daily_report_service import build_daily_report_context
from reports.services.phd_service import fetch_phd_date_bounds

DEFAULT_SCOPE_DATE = date(2026, 12, 7)


def _get_permitted_dates() -> list[ReportingConfig]:
    """Ensure 2026-12-07 exists as the initial permitted date and return active configs."""
    if not ReportingConfig.objects.exists():
        ReportingConfig.objects.create(
            report_date=DEFAULT_SCOPE_DATE,
            is_active=True,
            description="7 December 2026 Initial Reporting Scope",
        )
    return list(ReportingConfig.objects.filter(is_active=True).order_by("-report_date"))


@login_required
def daily_report_view(request):
    """Main User & Admin reporting page for permitted reporting dates (default 7 Dec 2026)."""
    permitted = _get_permitted_dates()
    permitted_dates = [c.report_date for c in permitted]
    selected_date = permitted_dates[0] if permitted_dates else DEFAULT_SCOPE_DATE

    req_date_str = request.GET.get("date")
    if req_date_str:
        try:
            parsed = date.fromisoformat(req_date_str)
            if parsed in permitted_dates:
                selected_date = parsed
            else:
                messages.warning(request, f"{parsed} is not in permitted reporting dates.")
        except ValueError:
            pass

    submission, _ = ReportSubmission.objects.get_or_create(
        report_date=selected_date,
        submitted_by=request.user,
        defaults={"manual_grid_mwh": 237.4},
    )

    if request.method == "POST":
        action = request.POST.get("action")
        raw_grid = request.POST.get("manual_grid_mwh")
        notes = (request.POST.get("notes") or "").strip()
        try:
            grid_val = float(raw_grid) if raw_grid not in (None, "") else 237.4
        except ValueError:
            messages.error(request, "132 KV Grid Import must be a valid number.")
            return redirect(f"/?date={selected_date.isoformat()}")

        if submission.status == ReportSubmission.STATUS_APPROVED:
            messages.warning(request, "Approved reports cannot be modified.")
            return redirect(f"/?date={selected_date.isoformat()}")

        submission.manual_grid_mwh = grid_val
        submission.notes = notes
        if action == "submit":
            submission.status = ReportSubmission.STATUS_SUBMITTED
            log_action = "SUBMITTED"
            msg = f"Report for {selected_date} submitted for Admin review."
        else:
            submission.status = ReportSubmission.STATUS_DRAFT
            log_action = "SAVED"
            msg = f"Draft for {selected_date} saved."
        submission.save()
        ReportAuditLog.objects.create(
            submission=submission,
            actor=request.user,
            action=log_action,
            comment=notes,
        )
        messages.success(request, msg)
        return redirect(f"/?date={selected_date.isoformat()}")

    report_ctx = build_daily_report_context(selected_date, manual_grid_mwh=submission.manual_grid_mwh)
    try:
        phd_min, phd_max = fetch_phd_date_bounds()
    except Exception:
        phd_min, phd_max = None, None

    return render(
        request,
        "reports/daily_report.html",
        {
            "is_admin": is_portal_admin(request.user),
            "permitted_dates": permitted_dates,
            "selected_date": selected_date,
            "submission": submission,
            "phd_min": phd_min,
            "phd_max": phd_max,
            **report_ctx,
        },
    )


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def admin_dashboard_view(request):
    """Admin view for managing permitted reporting dates, reviewing submissions, and audit history."""
    permitted = _get_permitted_dates()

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
                messages.success(request, f"Permitted reporting date {dt} enabled.")
            except (TypeError, ValueError):
                messages.error(request, "Invalid date format.")
            return redirect("reports:admin_dashboard")

        if action == "toggle_date":
            cfg_id = request.POST.get("config_id")
            cfg = get_object_or_404(ReportingConfig, id=cfg_id)
            cfg.is_active = not cfg.is_active
            cfg.save(update_fields=["is_active"])
            messages.success(request, f"Updated {cfg.report_date} active={cfg.is_active}.")
            return redirect("reports:admin_dashboard")

    configs = ReportingConfig.objects.all().order_by("-report_date")
    submissions = ReportSubmission.objects.select_related("submitted_by", "reviewed_by").all()
    audit_logs = ReportAuditLog.objects.select_related("submission", "actor").all()[:50]

    return render(
        request,
        "reports/admin_dashboard.html",
        {
            "is_admin": True,
            "configs": configs,
            "submissions": submissions,
            "audit_logs": audit_logs,
            "permitted": permitted,
        },
    )


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def admin_review_submission_view(request, submission_id: int):
    """Approve or reject a submitted Daily Report with an audit log entry."""
    submission = get_object_or_404(ReportSubmission, id=submission_id)
    if request.method == "POST":
        decision = request.POST.get("decision")
        comment = (request.POST.get("review_comment") or "").strip()
        if decision in (ReportSubmission.STATUS_APPROVED, ReportSubmission.STATUS_REJECTED):
            submission.status = decision
            submission.reviewed_by = request.user
            submission.reviewed_at = timezone.now()
            submission.review_comment = comment
            submission.save()
            ReportAuditLog.objects.create(
                submission=submission,
                actor=request.user,
                action=decision,
                comment=comment,
            )
            messages.success(
                request,
                f"Report #{submission.id} ({submission.report_date}) marked {decision}.",
            )
    return redirect("reports:admin_dashboard")
