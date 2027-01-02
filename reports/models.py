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


class MeasurementMaster(models.Model):
    """Centralized measurement categories (e.g., Mass, Volume, Flow Rate, Density)."""

    measurement_id = models.AutoField(primary_key=True)
    measurement_name = models.CharField(max_length=80, unique=True)
    description = models.CharField(max_length=255, blank=True, default="")
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_measurement_master"
        ordering = ["measurement_name"]

    def __str__(self) -> str:
        return self.measurement_name


class MeasurementUnit(models.Model):
    """Compatible measurement units belonging to a MeasurementMaster category."""

    unit_id = models.AutoField(primary_key=True)
    unit_name = models.CharField(max_length=80)
    unit_symbol = models.CharField(max_length=32)
    description = models.CharField(max_length=255, blank=True, default="")
    measurement = models.ForeignKey(MeasurementMaster, on_delete=models.PROTECT, related_name="units")
    base_unit = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="derived_units")
    conversion_factor = models.FloatField(default=1.0)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_measurement_unit"
        unique_together = [("measurement", "unit_symbol")]
        ordering = ["measurement__measurement_name", "unit_symbol"]

    def __str__(self) -> str:
        return f"{self.unit_symbol} ({self.measurement.measurement_name})"


class ReportingTable(models.Model):
    """Metadata header for dynamic reporting tables (starting with TPUT_MAIN)."""

    table_id = models.CharField(max_length=40, primary_key=True)
    sheet_name = models.CharField(max_length=80)
    table_name = models.CharField(max_length=120)
    data_version = models.PositiveIntegerField(default=1)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_reporting_table"


class TableColumn(models.Model):
    """Dynamic column definitions stored in MySQL without altering physical DB columns."""

    MODE_CHOICES = [("MANUAL", "Manual"), ("FORMULA", "Formula"), ("SOURCE", "Source"), ("PROTECTED", "Protected")]
    TYPE_CHOICES = [("TEXT", "Text"), ("NUMBER", "Number"), ("INTEGER", "Integer"), ("DATE", "Date")]

    column_id = models.AutoField(primary_key=True)
    table = models.ForeignKey(ReportingTable, on_delete=models.CASCADE, related_name="columns")
    col_code = models.CharField(max_length=32)  # 'A'..'O' or 'COL_01'
    field_id = models.CharField(max_length=64)  # 'PROCESS', 'DESIGN_CAP', etc.
    column_name = models.CharField(max_length=80)
    display_order = models.PositiveIntegerField(default=1)
    data_type = models.CharField(max_length=16, choices=TYPE_CHOICES, default="TEXT")
    default_mode = models.CharField(max_length=16, choices=MODE_CHOICES, default="MANUAL")
    measurement = models.ForeignKey(MeasurementMaster, null=True, blank=True, on_delete=models.SET_NULL)
    unit = models.ForeignKey(MeasurementUnit, null=True, blank=True, on_delete=models.SET_NULL)
    is_visible = models.BooleanField(default=True)
    is_required = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_table_column"
        unique_together = [("table", "col_code")]
        ordering = ["display_order", "column_id"]


class TableRow(models.Model):
    """Dynamic row definitions stored in MySQL (supports add/edit/soft-delete)."""

    row_pk = models.AutoField(primary_key=True)
    table = models.ForeignKey(ReportingTable, on_delete=models.CASCADE, related_name="rows")
    row_code = models.CharField(max_length=32)  # 'R03'..'R21', 'R22'...
    row_name = models.CharField(max_length=100)
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_table_row"
        unique_together = [("table", "row_code")]
        ordering = ["display_order", "row_pk"]


class DynamicCellValue(models.Model):
    """Typed cell storage separating manual, source, override, and formula values with optimistic locking."""

    id = models.AutoField(primary_key=True)
    cell = models.ForeignKey(PortalCellRegistry, on_delete=models.CASCADE, related_name="values")
    report_date = models.DateField(default=date(2026, 12, 7), db_index=True)
    cell_mode = models.CharField(max_length=16, default="MANUAL")  # MANUAL, FORMULA, SOURCE, PROTECTED
    text_value = models.CharField(max_length=255, blank=True, default="")
    numeric_value = models.FloatField(null=True, blank=True)
    formula_result = models.FloatField(null=True, blank=True)
    source_value = models.FloatField(null=True, blank=True)
    is_overridden = models.BooleanField(default=False)
    override_value = models.FloatField(null=True, blank=True)
    version = models.PositiveIntegerField(default=1)
    updated_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_cell_value"
        unique_together = [("cell", "report_date")]


class CellTagMapping(models.Model):
    """Many-to-many mapping between PortalCellRegistry cells and MySQL tag_master tags."""

    mapping_id = models.AutoField(primary_key=True)
    cell = models.ForeignKey(PortalCellRegistry, on_delete=models.CASCADE, related_name="tag_mappings")
    tag_id = models.IntegerField(db_index=True)
    tag_name = models.CharField(max_length=150)
    mapping_role = models.CharField(max_length=24, default="PRIMARY")
    sequence_order = models.PositiveIntegerField(default=1)
    aggregation_method = models.CharField(max_length=16, default="AVG")  # AVG, SUM, MIN, MAX, NONE
    unit_override = models.ForeignKey(MeasurementUnit, null=True, blank=True, on_delete=models.SET_NULL)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "reports_cell_tag_mapping"
        ordering = ["sequence_order", "mapping_id"]


class GovernanceAuditLog(models.Model):
    """Immutable audit log for all cell edits, mode switches, schema changes, units & tags."""

    audit_id = models.AutoField(primary_key=True)
    event_type = models.CharField(max_length=32, db_index=True)
    target_id = models.CharField(max_length=120)
    cell_id = models.CharField(max_length=80, blank=True, default="", db_index=True)
    column_id = models.IntegerField(null=True, blank=True)
    row_id = models.IntegerField(null=True, blank=True)
    old_value = models.TextField(blank=True, default="")
    new_value = models.TextField(blank=True, default="")
    formula_version = models.PositiveIntegerField(null=True, blank=True)
    actor = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "reports_governance_audit_log"
        ordering = ["-created_at"]
