"""Minimal T'Put manual-edit persistence model (non-destructive addition only)."""

from datetime import date

from django.contrib.auth.models import User
from django.db import models


class TPutManualEdit(models.Model):
    """Stores Admin-edited manual values (Design Capacity / Density) for T'puts."""

    report_date = models.DateField(default=date(2026, 12, 7), db_index=True)
    row_index = models.PositiveSmallIntegerField()  # 3..21 matching Excel row
    column_letter = models.CharField(max_length=4)  # 'K' (Design Capacity) or 'M' (Density)
    field_label = models.CharField(max_length=64)
    process_name = models.CharField(max_length=80)
    value_text = models.CharField(max_length=100, blank=True, default="")
    numeric_value = models.FloatField(null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="tput_manual_edits")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_tput_manual_edit"
        unique_together = [("report_date", "row_index", "column_letter")]
        ordering = ["row_index", "column_letter"]

    def __str__(self) -> str:
        return f"{self.report_date} R{self.row_index:02d}{self.column_letter}={self.value_text}"


class TPutFormula(models.Model):
    """Stores T'puts Excel formulas in MySQL with stable IDs and versioning."""

    formula_id = models.CharField(max_length=40, primary_key=True)  # e.g. FRM_TPUT_R03_H
    row_index = models.PositiveSmallIntegerField()
    column_letter = models.CharField(max_length=4)  # 'H', 'L', or 'O'
    excel_cell = models.CharField(max_length=12, unique=True)  # e.g. 'H3'
    field_label = models.CharField(max_length=64)
    original_excel_formula = models.CharField(max_length=300)
    formula_expression = models.CharField(max_length=300)
    formula_version = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    updated_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="tput_formulas_updated")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_tput_formula"
        ordering = ["row_index", "column_letter"]

    def __str__(self) -> str:
        return f"{self.formula_id} ({self.excel_cell} v{self.formula_version})"


class TPutFormulaAudit(models.Model):
    """Immutable audit log for T'puts formula edits."""

    audit_id = models.AutoField(primary_key=True)
    formula = models.ForeignKey(TPutFormula, to_field="formula_id", db_column="formula_id", on_delete=models.PROTECT, related_name="audits")
    previous_expression = models.CharField(max_length=300)
    new_expression = models.CharField(max_length=300)
    previous_version = models.PositiveIntegerField()
    new_version = models.PositiveIntegerField()
    changed_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="tput_formula_audits")
    changed_at = models.DateTimeField(auto_now_add=True)
    change_reason = models.CharField(max_length=300, blank=True, default="")

    class Meta:
        db_table = "reports_tput_formula_audit"
        ordering = ["-changed_at"]


class PortalCellRegistry(models.Model):
    """Universal, globally unique cell ID registry mapped to original Excel coordinates."""

    cell_id = models.CharField(max_length=80, primary_key=True)
    sheet_id = models.CharField(max_length=40, db_index=True)
    sheet_name = models.CharField(max_length=80)
    table_id = models.CharField(max_length=40, db_index=True)
    table_name = models.CharField(max_length=120)
    row_id = models.CharField(max_length=32)
    row_name = models.CharField(max_length=100)
    field_id = models.CharField(max_length=64)
    column_name = models.CharField(max_length=80)
    excel_coordinate = models.CharField(max_length=16, db_index=True)
    cell_type = models.CharField(max_length=24)  # MANUAL, FORMULA, PHD, PROTECTED
    data_source = models.CharField(max_length=80)
    is_editable = models.BooleanField(default=False)
    is_formula_allowed = models.BooleanField(default=False)
    is_protected = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_cell_registry"
        unique_together = [("sheet_id", "table_id", "excel_coordinate")]
        ordering = ["sheet_id", "row_id", "excel_coordinate"]

    def __str__(self) -> str:
        return f"{self.cell_id} ({self.sheet_name}!{self.excel_coordinate})"
