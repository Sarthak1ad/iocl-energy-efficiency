"""Django models for permitted reporting dates, report submissions, and audit history."""

from datetime import date

from django.contrib.auth.models import User
from django.db import models


class ReportingConfig(models.Model):
    """Permitted reporting date configuration managed by Admin."""

    report_date = models.DateField(unique=True, default=date(2026, 12, 7))
    is_active = models.BooleanField(default=True)
    description = models.CharField(max_length=200, default="7 December 2026 Reporting Scope")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-report_date"]

    def __str__(self) -> str:
        return f"{self.report_date} ({'Active' if self.is_active else 'Inactive'})"


class ReportSubmission(models.Model):
    """User-submitted Daily Report with manual inputs and Admin approval state."""

    STATUS_DRAFT = "DRAFT"
    STATUS_SUBMITTED = "SUBMITTED"
    STATUS_APPROVED = "APPROVED"
    STATUS_REJECTED = "REJECTED"
    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_SUBMITTED, "Submitted"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_REJECTED, "Rejected"),
    ]

    report_date = models.DateField(default=date(2026, 12, 7))
    submitted_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="submitted_reports")
    manual_grid_mwh = models.FloatField(
        default=237.4,
        help_text="132 KV Grid Import (MWh/day, Excel cell I46)",
    )
    notes = models.TextField(blank=True, default="")
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_reports",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_comment = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        unique_together = [("report_date", "submitted_by")]

    def __str__(self) -> str:
        return f"{self.report_date} - {self.submitted_by.username} [{self.status}]"


class ReportAuditLog(models.Model):
    """Immutable audit trail for report saves, submissions, approvals, and rejections."""

    submission = models.ForeignKey(ReportSubmission, on_delete=models.CASCADE, related_name="audit_logs")
    actor = models.ForeignKey(User, on_delete=models.PROTECT)
    action = models.CharField(max_length=32)
    comment = models.TextField(blank=True, default="")
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self) -> str:
        return f"{self.timestamp:%Y-%m-%d %H:%M} | {self.actor.username} | {self.action}"
