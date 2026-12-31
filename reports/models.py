"""Django models for permitted reporting dates, inline Admin overrides, and audit history."""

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


class AdminCellOverride(models.Model):
    """Stores Admin-edited manual input values per reporting date without touching MySQL PHD."""

    report_date = models.DateField(default=date(2026, 12, 7))
    tier = models.PositiveSmallIntegerField()
    sheet_name = models.CharField(max_length=80)
    table_id = models.CharField(max_length=32)
    cell_key = models.CharField(max_length=120)
    label = models.CharField(max_length=160)
    value = models.FloatField()
    updated_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="cell_overrides")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("report_date", "cell_key")]
        ordering = ["tier", "sheet_name", "table_id", "cell_key"]

    def __str__(self) -> str:
        return f"{self.report_date} | {self.cell_key} = {self.value}"


class CellEditAuditLog(models.Model):
    """Immutable audit trail recording who changed what manual input, when, and previous value."""

    report_date = models.DateField(default=date(2026, 12, 7))
    tier = models.PositiveSmallIntegerField()
    sheet_name = models.CharField(max_length=80)
    table_id = models.CharField(max_length=32)
    cell_key = models.CharField(max_length=120)
    label = models.CharField(max_length=160)
    old_value = models.FloatField(null=True, blank=True)
    new_value = models.FloatField()
    changed_by = models.ForeignKey(User, on_delete=models.PROTECT)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at"]

    def __str__(self) -> str:
        return f"{self.changed_at:%Y-%m-%d %H:%M} | {self.changed_by.username} | {self.cell_key}: {self.old_value} -> {self.new_value}"


class ReportSubmission(models.Model):
    """Retained for migration compatibility."""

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
    manual_grid_mwh = models.FloatField(default=237.4)
    notes = models.TextField(blank=True, default="")
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_reports")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_comment = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        unique_together = [("report_date", "submitted_by")]


class ReportAuditLog(models.Model):
    """Retained for migration compatibility."""

    submission = models.ForeignKey(ReportSubmission, on_delete=models.CASCADE, related_name="audit_logs")
    actor = models.ForeignKey(User, on_delete=models.PROTECT)
    action = models.CharField(max_length=32)
    comment = models.TextField(blank=True, default="")
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]


# =============================================================================
# T'Put Database-Driven, Formula-Editable Models (Scoped ONLY to T'Put)
# =============================================================================


class TPutSheetMaster(models.Model):
    sheet_id = models.CharField(max_length=32, primary_key=True)
    sheet_name = models.CharField(max_length=80, unique=True)
    sheet_type = models.CharField(max_length=40, default="TIER1_SOURCE")
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.sheet_id}: {self.sheet_name}"


class TPutTableMaster(models.Model):
    table_id = models.CharField(max_length=40, primary_key=True)
    sheet = models.ForeignKey(TPutSheetMaster, on_delete=models.CASCADE, related_name="tables")
    table_name = models.CharField(max_length=120)
    original_excel_range = models.CharField(max_length=40)

    def __str__(self) -> str:
        return f"{self.table_id} ({self.original_excel_range})"


class TPutFieldMaster(models.Model):
    CAT_DB_SOURCE = "DB_SOURCE"
    CAT_MANUAL = "MANUAL_INPUT"
    CAT_DESIGN = "DESIGN_VALUE"
    CAT_CALCULATED = "CALCULATED"
    CAT_STATIC = "STATIC_LABEL"
    CATEGORY_CHOICES = [
        (CAT_DB_SOURCE, "Database PHD Source"),
        (CAT_MANUAL, "Manual Input"),
        (CAT_DESIGN, "Design Value"),
        (CAT_CALCULATED, "Formula Calculated"),
        (CAT_STATIC, "Static Label"),
    ]

    field_id = models.CharField(max_length=64, primary_key=True)
    table = models.ForeignKey(TPutTableMaster, on_delete=models.CASCADE, related_name="fields")
    row_index = models.PositiveIntegerField()
    process_name = models.CharField(max_length=80)
    col_letter = models.CharField(max_length=4)
    field_name = models.CharField(max_length=120)
    field_type = models.CharField(max_length=16, default="FLOAT")
    unit = models.CharField(max_length=32, blank=True, default="")
    field_category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    is_editable = models.BooleanField(default=False)
    phd_tag_expr = models.CharField(max_length=200, blank=True, default="")

    class Meta:
        ordering = ["row_index", "col_letter"]

    def __str__(self) -> str:
        return f"{self.field_id} ({self.process_name} {self.col_letter})"


class TPutManualValue(models.Model):
    value_id = models.AutoField(primary_key=True)
    field = models.ForeignKey(TPutFieldMaster, on_delete=models.CASCADE, related_name="manual_values")
    reporting_date = models.DateField(default=date(2026, 12, 7))
    value = models.FloatField(null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("field", "reporting_date")]
        ordering = ["reporting_date", "field__row_index", "field__col_letter"]


class TPutFormulaMaster(models.Model):
    formula_id = models.CharField(max_length=64, primary_key=True)
    field = models.ForeignKey(TPutFieldMaster, on_delete=models.CASCADE, related_name="formulas")
    formula_expression = models.CharField(max_length=500)
    formula_version = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["field__row_index", "field__col_letter", "-formula_version"]


class TPutFormulaAuditHistory(models.Model):
    audit_id = models.AutoField(primary_key=True)
    formula = models.ForeignKey(TPutFormulaMaster, on_delete=models.CASCADE, related_name="audit_logs")
    field = models.ForeignKey(TPutFieldMaster, on_delete=models.CASCADE)
    old_formula = models.CharField(max_length=500, blank=True, default="")
    new_formula = models.CharField(max_length=500)
    old_version = models.PositiveIntegerField(null=True, blank=True)
    new_version = models.PositiveIntegerField()
    changed_by = models.ForeignKey(User, on_delete=models.PROTECT)
    changed_at = models.DateTimeField(auto_now_add=True)
    change_reason = models.CharField(max_length=300, blank=True, default="")

    class Meta:
        ordering = ["-changed_at"]


class FormulaMaster(models.Model):
    """Dedicated standalone formula storage table (reports_formula_master) for future use."""

    formula_id = models.CharField(max_length=64, primary_key=True)
    sheet_id = models.CharField(max_length=32, db_index=True)
    field_id = models.CharField(max_length=64, db_index=True)
    formula_expression = models.CharField(max_length=500)
    formula_version = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_formula_master"
        ordering = ["sheet_id", "field_id", "-formula_version"]

    def __str__(self) -> str:
        return f"{self.formula_id} ({self.sheet_id}.{self.field_id} v{self.formula_version})"
