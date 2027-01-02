"""Fully database-driven T'Put service: dynamic columns/rows, modes, multi-tag, units, optimistic locking & audit."""

from datetime import date, timedelta
import json
import re
from typing import Any

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import F

from accounts.models import is_portal_admin

from database.mysql_connection import get_mysql_connection
from database.mysql_read_service import fetch_all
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
    TPutManualEdit,
)
from reports.services.cell_registry_service import get_tput_registry_maps
from reports.services.dynamic_seed_service import ensure_dynamic_tput_seeded
from reports.services.tput_formula_engine import _get_cached_tput_formulas, evaluate_tput_graph
from reports.services.tput_service import fetch_phd_window_averages


def _fmt_val(val: Any) -> str:
    if val is None or val == "":
        return ""
    if isinstance(val, float):
        return f"{val:,.4f}".rstrip("0").rstrip(".") if abs(val) < 1000 else f"{val:,.2f}"
    return str(val)


PROTECTED_MASTER_FIELDS = {
    "PROCESS",
    "PROCESS_TYPE",
    "UNIT_CAP_BASIS",
    "FEED_STREAMS",
    "TAG",
    "TAG_UOM",
    "UOM",
    "UOM_BASIS",
}


def _eligible_modes_for_cell(field_id: str, has_tags: bool) -> list[str]:
    if field_id in PROTECTED_MASTER_FIELDS:
        return ["PROTECTED"]
    modes = ["MANUAL", "FORMULA", "PROTECTED"]
    if has_tags:
        modes.insert(2, "SOURCE")
    return modes


def _safe_code(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_").upper()[:40] or "COL"


def _bump_table_version(table_id: str = "TPUT_MAIN") -> int:
    ReportingTable.objects.filter(table_id=table_id).update(data_version=F("data_version") + 1)
    return int(ReportingTable.objects.get(table_id=table_id).data_version)


def get_dynamic_tput_table(report_date: date, include_hidden_cols: bool = False) -> dict[str, Any]:
    """Build complete T'Put table dynamically from MySQL metadata & values."""
    tbl = ensure_dynamic_tput_seeded(report_date)

    cols_qs = TableColumn.objects.filter(table=tbl, is_active=True).select_related("measurement", "unit")
    if not include_hidden_cols:
        cols_qs = cols_qs.filter(is_visible=True)
    cols = list(cols_qs.order_by("display_order", "column_id"))

    rows = list(TableRow.objects.filter(table=tbl, is_active=True).order_by("display_order", "row_pk"))

    # Batch-fetch PortalCellRegistry, DynamicCellValue, CellTagMapping, TPutManualEdit
    regs = list(PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN"))
    reg_by_rc = {(r.row_id, r.field_id): r for r in regs}

    dvals = {
        dv.cell_id: dv
        for dv in DynamicCellValue.objects.filter(report_date=report_date, cell__table_id="TPUT_MAIN")
    }
    legacy_edits = {
        (e.row_index, e.column_letter): e
        for e in TPutManualEdit.objects.filter(report_date=report_date)
    }

    # Batch-fetch active CellTagMappings & live MySQL PHD readings
    mappings = list(
        CellTagMapping.objects.filter(is_active=True, cell__table_id="TPUT_MAIN").order_by("sequence_order", "mapping_id")
    )
    tags_by_cell: dict[str, list[CellTagMapping]] = {}
    all_tag_names: list[str] = []
    for m in mappings:
        tags_by_cell.setdefault(m.cell_id, []).append(m)
        all_tag_names.append(m.tag_name)
    phd_stats = fetch_phd_window_averages(report_date, all_tag_names)

    # Build base_cells keyed by both excel_coordinate (e.g. 'G3') AND cell_id (e.g. 'TPUT_R03_VALUE')
    base_cells: dict[str, Any] = {}
    source_val_by_cid: dict[str, float | None] = {}
    source_last_ts_by_cid: dict[str, str | None] = {}
    source_status_by_cid: dict[str, str] = {}
    anomalies: list[str] = []

    for r in rows:
        for col in cols:
            reg = reg_by_rc.get((r.row_code, col.field_id))
            if not reg:
                continue
            dv = dvals.get(reg.cell_id)
            mode = dv.cell_mode if dv else col.default_mode

            # Resolve SOURCE value from CellTagMapping + tag_readings
            c_maps = tags_by_cell.get(reg.cell_id, [])
            src_val = None
            last_ts_list: list[str] = []
            src_status = "UNCONFIGURED"
            if c_maps:
                comp_vals = []
                missing = []
                for cm in c_maps:
                    st = phd_stats.get(cm.tag_name, {})
                    if st.get("last_ts"):
                        last_ts_list.append(st["last_ts"])
                    if st.get("avg") is None:
                        missing.append(f"{cm.tag_name} ({st.get('status', 'MISSING')})")
                    else:
                        comp_vals.append(st["avg"])
                if not missing and comp_vals:
                    agg = c_maps[0].aggregation_method
                    if agg == "SUM":
                        src_val = sum(comp_vals)
                    elif agg == "MIN":
                        src_val = min(comp_vals)
                    elif agg == "MAX":
                        src_val = max(comp_vals)
                    elif agg == "NONE":
                        src_val = comp_vals[0]
                    else:  # AVG
                        src_val = sum(comp_vals) / len(comp_vals) if len(c_maps) > 1 and agg == "AVG" else sum(comp_vals)
                    # Special workbook *1.20 multiplier preserved for R18 ASP
                    if reg.cell_id == "TPUT_R18_VALUE":
                        src_val *= 1.20
                    src_status = "OK"
                else:
                    src_status = "MISSING"
                    if mode == "SOURCE":
                        anomalies.append(f"{r.row_code} ({r.row_name}) {col.column_name}: Missing PHD {', '.join(missing)}")
            source_val_by_cid[reg.cell_id] = src_val
            source_last_ts_by_cid[reg.cell_id] = max(last_ts_list) if last_ts_list else None
            source_status_by_cid[reg.cell_id] = src_status

            # Choose effective base value for downstream formula evaluation
            eff_val: Any = None
            if mode == "SOURCE":
                eff_val = dv.override_value if (dv and dv.is_overridden) else src_val
            elif mode == "MANUAL":
                # Check legacy TPutManualEdit first if newer or DynamicCellValue
                r_num = int(r.row_code[1:]) if r.row_code.startswith("R") and r.row_code[1:].isdigit() else 0
                leg = legacy_edits.get((r_num, col.col_code))
                if dv and dv.numeric_value is not None:
                    eff_val = dv.numeric_value
                elif dv and dv.text_value != "":
                    eff_val = dv.text_value
                elif leg is not None:
                    eff_val = leg.numeric_value if leg.numeric_value is not None else leg.value_text
            elif mode == "PROTECTED" and dv:
                eff_val = dv.numeric_value if dv.numeric_value is not None else dv.text_value

            base_cells[reg.cell_id] = eff_val
            if reg.excel_coordinate:
                base_cells[reg.excel_coordinate] = eff_val

    eval_res = evaluate_tput_graph(base_cells)

    # Assemble UI table rows
    rows_out = []
    cell_meta_map: dict[str, dict[str, Any]] = {}

    for r in rows:
        row_cells = []
        for col in cols:
            reg = reg_by_rc.get((r.row_code, col.field_id))
            if not reg:
                continue
            dv = dvals.get(reg.cell_id)
            mode = dv.cell_mode if dv else col.default_mode
            fm = eval_res["formulas"].get(reg.excel_coordinate) or eval_res["formulas"].get(reg.cell_id)
            f_key = fm.excel_cell if fm else reg.excel_coordinate

            is_formula = mode == "FORMULA"
            is_source = mode == "SOURCE"
            is_manual = mode == "MANUAL"

            calc_status = "OK"
            if is_source:
                raw_v = dv.override_value if (dv and dv.is_overridden) else source_val_by_cid.get(reg.cell_id)
                disp = _fmt_val(raw_v)
            elif is_formula:
                calc_v = eval_res["values"].get(f_key)
                disp = _fmt_val(calc_v)
                if f_key in eval_res["errors"]:
                    calc_status = f"Error: {eval_res['errors'][f_key]}"
                elif calc_v is None:
                    miss = eval_res["missing_inputs"].get(f_key, [])
                    calc_status = f"Unavailable (missing: {', '.join(miss)})" if miss else "Unavailable"
            elif is_manual:
                raw_v = base_cells.get(reg.cell_id)
                disp = _fmt_val(raw_v)
            else:
                disp = dv.text_value if dv else ""

            c_tags = [
                {
                    "mapping_id": cm.mapping_id,
                    "tag_id": cm.tag_id,
                    "tag_name": cm.tag_name,
                    "role": cm.mapping_role,
                    "order": cm.sequence_order,
                    "aggregation": cm.aggregation_method,
                }
                for cm in tags_by_cell.get(reg.cell_id, [])
            ]

            meta = {
                "cell_id": reg.cell_id,
                "sheet_name": reg.sheet_name,
                "table_name": tbl.table_name,
                "row_pk": r.row_pk,
                "row_code": r.row_code,
                "row_name": r.row_name,
                "column_id": col.column_id,
                "col_code": col.col_code,
                "column_name": col.column_name,
                "cell_mode": mode,
                "cell_type": mode,
                "data_type": col.data_type,
                "unit_symbol": col.unit.unit_symbol if col.unit else "-",
                "measurement_name": col.measurement.measurement_name if col.measurement else "-",
                "data_source": reg.data_source,
                "source_info": f"PHD Tag ({len(c_tags)} mapped)" if c_tags else (reg.data_source or "N/A"),
                "source_system": "PHD" if c_tags else "",
                "source_reading_type": "24h Window Average",
                "source_aggregation": c_tags[0]["aggregation"] if c_tags else "AVG",
                "source_last_ts": source_last_ts_by_cid.get(reg.cell_id) or "No readings in window",
                "source_status": source_status_by_cid.get(reg.cell_id, "UNCONFIGURED"),
                "source_window": f"{report_date - timedelta(days=1)} 07:00:00 to {report_date} 07:00:00",
                "is_master_protected": reg.field_id in PROTECTED_MASTER_FIELDS,
                "eligible_modes": _eligible_modes_for_cell(reg.field_id, bool(c_tags)),
                "is_editable": is_manual,
                "is_formula_allowed": is_formula,
                "is_protected": mode == "PROTECTED",
                "version": dv.version if dv else 1,
                "current_value": disp if disp != "" else "(Blank / Unavailable)",
                "formula_id": fm.formula_id if fm else "",
                "excel_cell": reg.excel_coordinate,
                "original_excel_formula": fm.original_excel_formula if fm else "",
                "formula_expression": fm.formula_expression if fm else "",
                "formula_version": fm.formula_version if fm else 0,
                "referenced_inputs": ", ".join(eval_res["upstream"].get(f_key, [])) or "None",
                "calc_status": calc_status,
                "tags": c_tags,
            }
            cell_meta_map[reg.cell_id] = meta
            row_cells.append({
                "cell_id": reg.cell_id,
                "col_code": col.col_code,
                "column_id": col.column_id,
                "column_name": col.column_name,
                "display": disp,
                "is_numeric": col.data_type in ("NUMBER", "INTEGER"),
                "cell_mode": mode,
                "editable": is_manual,
                "is_formula": is_formula,
                "is_source": is_source,
                "version": dv.version if dv else 1,
            })
        rows_out.append({
            "row_pk": r.row_pk,
            "row_code": r.row_code,
            "row_name": r.row_name,
            "cells": row_cells,
        })

    return {
        "table": tbl,
        "data_version": tbl.data_version,
        "columns": cols,
        "rows": rows_out,
        "anomalies": anomalies,
        "cell_meta_map": cell_meta_map,
        "window_label": f"{(report_date - timedelta(days=1)).isoformat()} 07:00:00 to {report_date.isoformat()} 07:00:00",
    }


def save_dynamic_manual_cells(
    *,
    report_date: date,
    updates: list[dict[str, Any]],  # [{"cell_id": ..., "value": ..., "version": ...}]
    user: User,
) -> dict[str, Any]:
    """Save Admin manual cell edits with optimistic locking & GovernanceAuditLog."""
    saved = 0
    with transaction.atomic():
        for item in updates:
            cid = item["cell_id"]
            new_text = str(item.get("value") or "").strip()
            expected_ver = item.get("version")

            reg = PortalCellRegistry.objects.filter(cell_id=cid).first()
            if not reg:
                continue
            dv, _ = DynamicCellValue.objects.select_for_update().get_or_create(
                cell=reg,
                report_date=report_date,
                defaults={"cell_mode": "SOURCE" if reg.cell_type == "PHD" else reg.cell_type},
            )
            if dv.cell_mode != "MANUAL":
                continue  # Server-side protection for SOURCE, FORMULA, PROTECTED
            if expected_ver is not None and int(expected_ver) != dv.version:
                return {
                    "saved": False,
                    "conflict": True,
                    "error": f"Simultaneous edit conflict on {cid} (expected v{expected_ver}, current v{dv.version}). Refresh and retry.",
                }

            old_disp = dv.text_value
            if new_text == old_disp:
                continue
            try:
                num_v = float(new_text.replace(",", "")) if new_text != "" else None
            except ValueError:
                num_v = None

            dv.text_value = new_text[:255]
            dv.numeric_value = num_v
            dv.version += 1
            dv.updated_by = user
            dv.save()

            GovernanceAuditLog.objects.create(
                event_type="CELL_EDIT",
                target_id=cid,
                cell_id=cid,
                old_value=old_disp,
                new_value=new_text,
                actor=user,
            )
            saved += 1

        if saved:
            _bump_table_version("TPUT_MAIN")

    return {"saved": True, "count": saved, "data_version": ReportingTable.objects.get(table_id="TPUT_MAIN").data_version}


def switch_cell_mode(
    *,
    report_date: date,
    cell_id: str,
    new_mode: str,
    user: User,
    confirmed: bool = False,
    change_reason: str = "",
) -> dict[str, Any]:
    """Switch a cell between MANUAL, FORMULA, SOURCE, PROTECTED while preserving values, formulas & tag mappings."""
    if not is_portal_admin(user):
        return {"ok": False, "error": "Admin authorization required to switch cell mode."}
    if new_mode not in ("MANUAL", "FORMULA", "SOURCE", "PROTECTED"):
        return {"ok": False, "error": f"Invalid mode: {new_mode}"}

    with transaction.atomic():
        reg = PortalCellRegistry.objects.select_for_update().get(cell_id=cell_id)
        dv, _ = DynamicCellValue.objects.select_for_update().get_or_create(
            cell=reg,
            report_date=report_date,
            defaults={"cell_mode": "SOURCE" if reg.cell_type == "PHD" else reg.cell_type},
        )
        old_mode = dv.cell_mode

        # Master-data / identifier cells cannot be switched out of PROTECTED
        if reg.field_id in PROTECTED_MASTER_FIELDS and new_mode != "PROTECTED":
            return {
                "ok": False,
                "error": f"Cell {cell_id} ({reg.column_name}) is protected master data and cannot be switched to {new_mode}.",
            }

        if old_mode == new_mode:
            return {"ok": True, "mode": new_mode, "old_mode": old_mode, "open_formula_editor": False}

        # SOURCE mode requires at least one active tag mapping
        if new_mode == "SOURCE":
            has_tag = CellTagMapping.objects.filter(cell=reg, is_active=True).exists()
            if not has_tag:
                return {
                    "ok": False,
                    "error": "Cannot switch to SOURCE: no active PHD tag mapping configured. Add a tag mapping first.",
                }

        # Transitions to or from PROTECTED require explicit Admin confirmation
        if (new_mode == "PROTECTED" or old_mode == "PROTECTED") and not confirmed:
            return {
                "ok": False,
                "error": "Confirmation required to switch to or from PROTECTED mode.",
            }

        coord = reg.excel_coordinate or reg.cell_id
        prev_formula = (
            TPutFormula.objects.filter(excel_cell=coord).first()
            or TPutFormula.objects.filter(formula_id=f"FRM_{reg.cell_id}"[:40]).first()
        )
        prev_val = dv.numeric_value if dv.numeric_value is not None else dv.text_value

        dv.cell_mode = new_mode
        dv.version += 1
        dv.updated_by = user
        dv.save()

        reg.cell_type = "PHD" if new_mode == "SOURCE" else new_mode
        reg.is_editable = new_mode == "MANUAL"
        reg.is_formula_allowed = new_mode == "FORMULA"
        reg.is_protected = new_mode in ("SOURCE", "PROTECTED")
        reg.save()

        # Preserve existing TPutFormula if present; only create draft if missing when switching to FORMULA
        if new_mode == "FORMULA":
            if prev_formula:
                if not prev_formula.is_active:
                    prev_formula.is_active = True
                    prev_formula.save(update_fields=["is_active", "updated_at"])
            else:
                TPutFormula.objects.create(
                    formula_id=f"FRM_{reg.cell_id}"[:40],
                    row_index=0,
                    column_letter=reg.field_id[:4],
                    excel_cell=coord[:12] if len(coord) <= 12 else reg.cell_id[:12],
                    field_label=reg.column_name[:64],
                    original_excel_formula="",
                    formula_expression="=0",
                    formula_version=1,
                    is_active=True,
                    updated_by=user,
                )
            _get_cached_tput_formulas.cache_clear()

        new_val = dv.numeric_value if dv.numeric_value is not None else dv.text_value
        GovernanceAuditLog.objects.create(
            event_type="MODE_SWITCH",
            target_id=cell_id,
            cell_id=cell_id,
            old_value=json.dumps({
                "mode": old_mode,
                "value": prev_val,
                "formula_id": prev_formula.formula_id if prev_formula else None,
                "formula": prev_formula.formula_expression if prev_formula else None,
            }, default=str),
            new_value=json.dumps({
                "mode": new_mode,
                "value": new_val,
                "reason": change_reason or "",
            }, default=str),
            formula_version=prev_formula.formula_version if prev_formula else None,
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")

    get_tput_registry_maps.cache_clear()
    return {
        "ok": True,
        "mode": new_mode,
        "old_mode": old_mode,
        "open_formula_editor": (new_mode == "FORMULA"),
    }


def add_dynamic_row(*, report_date: date, row_name: str, user: User) -> TableRow:
    """Add a new row to TPUT_MAIN and generate permanent Cell IDs for all active columns."""
    tbl = ensure_dynamic_tput_seeded(report_date)
    with transaction.atomic():
        last_order = TableRow.objects.filter(table=tbl).order_by("-display_order").values_list("display_order", flat=True).first() or 0
        next_num = TableRow.objects.filter(table=tbl).count() + 3
        row_code = f"R{next_num:02d}"
        while TableRow.objects.filter(table=tbl, row_code=row_code).exists():
            next_num += 1
            row_code = f"R{next_num:02d}"

        row_obj = TableRow.objects.create(
            table=tbl,
            row_code=row_code,
            row_name=row_name.strip(),
            display_order=last_order + 1,
            is_active=True,
        )

        cols = list(TableColumn.objects.filter(table=tbl, is_active=True).order_by("display_order"))
        for col in cols:
            cid = f"TPUT_{row_code}_{col.field_id}"
            coord = f"{col.col_code}{next_num}" if len(col.col_code) <= 2 else cid[:16]
            is_first = col.col_code == "A"
            mode = "PROTECTED" if is_first else col.default_mode
            reg = PortalCellRegistry.objects.create(
                cell_id=cid,
                sheet_id="TPUT",
                sheet_name="T'puts",
                table_id="TPUT_MAIN",
                table_name=tbl.table_name,
                row_id=row_code,
                row_name=row_obj.row_name,
                field_id=col.field_id,
                column_name=col.column_name,
                excel_coordinate=coord,
                cell_type="PHD" if mode == "SOURCE" else mode,
                data_source="Dynamic Row",
                is_editable=(mode == "MANUAL"),
                is_formula_allowed=(mode == "FORMULA"),
                is_protected=(mode in ("SOURCE", "PROTECTED")),
            )
            DynamicCellValue.objects.create(
                cell=reg,
                report_date=report_date,
                cell_mode=mode,
                text_value=row_obj.row_name if is_first else "",
                updated_by=user,
            )

        GovernanceAuditLog.objects.create(
            event_type="ROW_ADD",
            target_id=row_code,
            row_id=row_obj.row_pk,
            new_value=row_obj.row_name,
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")

    get_tput_registry_maps.cache_clear()
    return row_obj


def add_dynamic_column(
    *,
    report_date: date,
    column_name: str,
    data_type: str,
    default_mode: str,
    measurement_id: int | None,
    unit_id: int | None,
    is_required: bool,
    user: User,
) -> dict[str, Any]:
    """Add a new column to TPUT_MAIN, validate unit compatibility, and generate Cell IDs for all rows."""
    tbl = ensure_dynamic_tput_seeded(report_date)
    meas = MeasurementMaster.objects.filter(measurement_id=measurement_id, is_active=True).first() if measurement_id else None
    unit = MeasurementUnit.objects.filter(unit_id=unit_id, is_active=True).first() if unit_id else None
    if unit and meas and unit.measurement_id != meas.measurement_id:
        return {"ok": False, "error": f"Incompatible unit '{unit.unit_symbol}' for measurement '{meas.measurement_name}'."}
    if unit_id and not unit:
        return {"ok": False, "error": "Selected unit is inactive or does not exist."}

    with transaction.atomic():
        last_order = TableColumn.objects.filter(table=tbl).order_by("-display_order").values_list("display_order", flat=True).first() or 0
        base_fid = _safe_code(column_name)
        field_id = base_fid
        idx = 1
        while TableColumn.objects.filter(table=tbl, field_id=field_id).exists():
            idx += 1
            field_id = f"{base_fid[:34]}_{idx}"
        col_code = f"C{TableColumn.objects.filter(table=tbl).count() + 1:02d}"

        col_obj = TableColumn.objects.create(
            table=tbl,
            col_code=col_code,
            field_id=field_id,
            column_name=column_name.strip(),
            display_order=last_order + 1,
            data_type=data_type,
            default_mode=default_mode,
            measurement=meas,
            unit=unit,
            is_visible=True,
            is_required=is_required,
            is_active=True,
        )

        rows = list(TableRow.objects.filter(table=tbl, is_active=True))
        for r in rows:
            cid = f"TPUT_{r.row_code}_{field_id}"[:80]
            reg = PortalCellRegistry.objects.create(
                cell_id=cid,
                sheet_id="TPUT",
                sheet_name="T'puts",
                table_id="TPUT_MAIN",
                table_name=tbl.table_name,
                row_id=r.row_code,
                row_name=r.row_name,
                field_id=field_id,
                column_name=col_obj.column_name,
                excel_coordinate=cid[:16],
                cell_type="PHD" if default_mode == "SOURCE" else default_mode,
                data_source="Dynamic Column",
                is_editable=(default_mode == "MANUAL"),
                is_formula_allowed=(default_mode == "FORMULA"),
                is_protected=(default_mode in ("SOURCE", "PROTECTED")),
            )
            DynamicCellValue.objects.create(
                cell=reg,
                report_date=report_date,
                cell_mode=default_mode,
                updated_by=user,
            )

        GovernanceAuditLog.objects.create(
            event_type="COL_ADD",
            target_id=field_id,
            column_id=col_obj.column_id,
            new_value=col_obj.column_name,
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")

    get_tput_registry_maps.cache_clear()
    return {"ok": True, "column": col_obj}


def _find_formula_dependents_for_cells(cell_ids: list[str], coords: list[str]) -> list[str]:
    targets = set(cell_ids) | {c for c in coords if c}
    hits = []
    for fm in TPutFormula.objects.filter(is_active=True):
        if fm.excel_cell in targets:
            hits.append(fm.formula_id)
            continue
        expr = fm.formula_expression.upper()
        for t in targets:
            if f"[{t.upper()}]" in expr or re.search(rf"(?<![A-Z0-9_]){re.escape(t.upper())}(?![A-Z0-9_])", expr):
                if fm.formula_id not in hits:
                    hits.append(fm.formula_id)
    return hits


def soft_delete_dynamic_row(*, row_pk: int, user: User) -> dict[str, Any]:
    row = TableRow.objects.filter(row_pk=row_pk, is_active=True).first()
    if not row:
        return {"ok": False, "error": "Row not found."}
    regs = list(PortalCellRegistry.objects.filter(table_id="TPUT_MAIN", row_id=row.row_code))
    deps = _find_formula_dependents_for_cells([r.cell_id for r in regs], [r.excel_coordinate for r in regs])
    if deps:
        return {"ok": False, "error": f"Cannot delete row '{row.row_name}': referenced by formula(s) {', '.join(deps[:5])}."}

    with transaction.atomic():
        row.is_active = False
        row.save(update_fields=["is_active", "updated_at"])
        GovernanceAuditLog.objects.create(
            event_type="ROW_DELETE",
            target_id=row.row_code,
            row_id=row.row_pk,
            old_value=row.row_name,
            new_value="SOFT_DELETED",
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")
    return {"ok": True}


def soft_delete_dynamic_column(*, column_id: int, user: User) -> dict[str, Any]:
    col = TableColumn.objects.filter(column_id=column_id, is_active=True).first()
    if not col:
        return {"ok": False, "error": "Column not found."}
    regs = list(PortalCellRegistry.objects.filter(table_id="TPUT_MAIN", field_id=col.field_id))
    deps = _find_formula_dependents_for_cells([r.cell_id for r in regs], [r.excel_coordinate for r in regs])
    if deps:
        return {"ok": False, "error": f"Cannot delete column '{col.column_name}': referenced by formula(s) {', '.join(deps[:5])}."}

    with transaction.atomic():
        col.is_active = False
        col.save(update_fields=["is_active", "updated_at"])
        GovernanceAuditLog.objects.create(
            event_type="COL_DELETE",
            target_id=col.field_id,
            column_id=col.column_id,
            old_value=col.column_name,
            new_value="SOFT_DELETED",
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")
    return {"ok": True}


def update_column_config(
    *,
    column_id: int,
    column_name: str,
    display_order: int,
    is_visible: bool,
    measurement_id: int | None,
    unit_id: int | None,
    user: User,
) -> dict[str, Any]:
    col = TableColumn.objects.filter(column_id=column_id, is_active=True).first()
    if not col:
        return {"ok": False, "error": "Column not found."}
    meas = MeasurementMaster.objects.filter(measurement_id=measurement_id, is_active=True).first() if measurement_id else None
    unit = MeasurementUnit.objects.filter(unit_id=unit_id, is_active=True).first() if unit_id else None
    if unit and meas and unit.measurement_id != meas.measurement_id:
        return {"ok": False, "error": f"Incompatible unit '{unit.unit_symbol}' for measurement '{meas.measurement_name}'."}
    if unit_id and not unit:
        return {"ok": False, "error": "Inactive or invalid unit selected."}

    with transaction.atomic():
        old_name = col.column_name
        col.column_name = column_name.strip() or old_name
        col.display_order = display_order
        col.is_visible = is_visible
        col.measurement = meas
        col.unit = unit
        col.save()
        if col.column_name != old_name:
            PortalCellRegistry.objects.filter(table_id="TPUT_MAIN", field_id=col.field_id).update(
                column_name=col.column_name
            )
            GovernanceAuditLog.objects.create(
                event_type="COL_RENAME",
                target_id=col.field_id,
                column_id=col.column_id,
                old_value=old_name,
                new_value=col.column_name,
                actor=user,
            )
        else:
            GovernanceAuditLog.objects.create(
                event_type="COL_CONFIG",
                target_id=col.field_id,
                column_id=col.column_id,
                new_value=f"order={display_order}, visible={is_visible}",
                actor=user,
            )
        _bump_table_version("TPUT_MAIN")
    get_tput_registry_maps.cache_clear()
    return {"ok": True}


def create_tag_in_master(*, tag_name: str, description: str, unit_id: int | None, tag_type: str, user: User) -> dict[str, Any]:
    """Insert a new tag into MySQL tag_master via the dedicated Tag Management page."""
    tname = tag_name.strip()
    if not tname:
        return {"ok": False, "error": "Tag name is required."}
    existing = fetch_all("SELECT tag_id FROM tag_master WHERE tag_name = %s", [tname])
    if existing:
        return {"ok": False, "error": f"Tag '{tname}' already exists in tag_master."}
    with get_mysql_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO tag_master (tag_name, description, unit_id, tag_type, source_sheet, verification_status, is_active) "
            "VALUES (%s, %s, %s, %s, %s, %s, 1)",
            (tname, description.strip(), unit_id, tag_type or "PHYSICAL", "T'puts", "ADMIN_CREATED"),
        )
        conn.commit()
        new_id = cur.lastrowid
        cur.close()
    GovernanceAuditLog.objects.create(event_type="TAG_CREATE", target_id=tname, new_value=f"tag_id={new_id}", actor=user)
    return {"ok": True, "tag_id": new_id, "tag_name": tname}


def search_active_phd_tags(query: str = "", limit: int = 40) -> list[dict[str, Any]]:
    """Search active tags in MySQL tag_master with measurement & unit metadata."""
    q = f"%{query.strip()}%"
    rows = fetch_all(
        """
        SELECT tm.tag_id, tm.tag_name, COALESCE(tm.description, '') AS description,
               COALESCE(tm.tag_type, 'PHD') AS tag_type,
               COALESCE(pm.parameter_name, '') AS measurement,
               COALESCE(pm.measurement_unit, '') AS unit,
               COALESCE(um.unit_name, '') AS process_unit
        FROM tag_master tm
        LEFT JOIN parameter_master pm ON pm.parameter_id = tm.parameter_id
        LEFT JOIN unit_master um ON um.unit_id = tm.unit_id
        WHERE COALESCE(tm.is_active, 1) = 1
          AND (tm.tag_name LIKE %s OR COALESCE(tm.description, '') LIKE %s OR COALESCE(pm.parameter_name, '') LIKE %s)
        ORDER BY tm.tag_name
        LIMIT %s
        """,
        [q, q, q, int(limit)],
    )
    return rows


def _validate_source_tags_and_agg(
    *, cell_id: str, source_system: str, tag_ids: list[int], aggregation: str
) -> dict[str, Any]:
    if source_system != "PHD":
        return {"ok": False, "errors": [f"Source system '{source_system}' adapter is Coming Soon. Only PHD is supported."]}
    if aggregation not in ("AVG", "SUM", "MIN", "MAX", "NONE"):
        return {"ok": False, "errors": [f"Invalid aggregation method: {aggregation}"]}
    if not tag_ids:
        return {"ok": False, "errors": ["Select at least one active PHD tag."]}
    if len(set(tag_ids)) != len(tag_ids):
        return {"ok": False, "errors": ["Duplicate tag mappings are not allowed for the same cell."]}

    reg = PortalCellRegistry.objects.filter(cell_id=cell_id).first()
    if not reg:
        return {"ok": False, "errors": [f"Cell '{cell_id}' not found."]}
    if reg.field_id in PROTECTED_MASTER_FIELDS:
        return {"ok": False, "errors": [f"Cell '{cell_id}' is protected master data and cannot use SOURCE mode."]}

    ph = ", ".join(["%s"] * len(tag_ids))
    tm_rows = fetch_all(
        f"""
        SELECT tm.tag_id, tm.tag_name, COALESCE(tm.description, '') AS description,
               COALESCE(tm.is_active, 1) AS is_active,
               COALESCE(pm.parameter_name, '') AS measurement,
               COALESCE(pm.measurement_unit, '') AS unit
        FROM tag_master tm
        LEFT JOIN parameter_master pm ON pm.parameter_id = tm.parameter_id
        WHERE tm.tag_id IN ({ph})
        """,
        tag_ids,
    )
    by_id = {int(r["tag_id"]): r for r in tm_rows}
    errors: list[str] = []
    warnings: list[str] = []
    ordered_tags: list[dict[str, Any]] = []

    col = TableColumn.objects.filter(table__table_id=reg.table_id, field_id=reg.field_id, is_active=True).select_related("unit").first()
    col_unit = (col.unit.unit_symbol if col and col.unit else "").strip().lower()

    for tid in tag_ids:
        r = by_id.get(int(tid))
        if not r:
            errors.append(f"Tag ID {tid} does not exist in tag_master.")
        elif not r["is_active"]:
            errors.append(f"Tag '{r['tag_name']}' is inactive.")
        else:
            ordered_tags.append(r)
            t_unit = (r["unit"] or "").strip().lower()
            if col_unit and t_unit and col_unit != t_unit and not (col_unit in t_unit or t_unit in col_unit):
                warnings.append(f"Unit note: tag '{r['tag_name']}' unit '{r['unit']}' differs from column unit '{col.unit.unit_symbol}'.")

    if errors:
        return {"ok": False, "errors": errors, "warnings": warnings}
    return {"ok": True, "reg": reg, "ordered_tags": ordered_tags, "warnings": warnings}


def preview_source_configuration(
    *, report_date: date, cell_id: str, source_system: str, tag_ids: list[int], aggregation: str
) -> dict[str, Any]:
    """Validate source tags & preview live PHD reading over the T'Put reporting window."""
    val = _validate_source_tags_and_agg(
        cell_id=cell_id, source_system=source_system, tag_ids=tag_ids, aggregation=aggregation
    )
    if not val["ok"]:
        return {"ok": False, "valid": False, "errors": val["errors"], "warnings": val.get("warnings", [])}

    ordered_tags = val["ordered_tags"]
    tag_names = [t["tag_name"] for t in ordered_tags]
    stats = fetch_phd_window_averages(report_date, tag_names)
    win_label = f"{report_date - timedelta(days=1)} 07:00:00 to {report_date} 07:00:00"

    comp_vals: list[float] = []
    missing: list[str] = []
    ts_list: list[str] = []
    tag_details: list[dict[str, Any]] = []
    for t in ordered_tags:
        st = stats.get(t["tag_name"], {})
        if st.get("last_ts"):
            ts_list.append(st["last_ts"])
        if st.get("avg") is None:
            missing.append(t["tag_name"])
        else:
            comp_vals.append(float(st["avg"]))
        tag_details.append({
            "tag_id": t["tag_id"],
            "tag_name": t["tag_name"],
            "samples": st.get("samples", 0),
            "avg": st.get("avg"),
            "last_ts": st.get("last_ts"),
            "status": st.get("status", "UNKNOWN"),
        })

    agg_val = None
    status = "MISSING"
    if not missing and comp_vals:
        if aggregation == "SUM":
            agg_val = sum(comp_vals)
        elif aggregation == "MIN":
            agg_val = min(comp_vals)
        elif aggregation == "MAX":
            agg_val = max(comp_vals)
        elif aggregation == "NONE":
            agg_val = comp_vals[0]
        else:
            agg_val = sum(comp_vals) / len(comp_vals) if len(comp_vals) > 1 else comp_vals[0]
        if cell_id == "TPUT_R18_VALUE":
            agg_val *= 1.20
        status = "OK"

    return {
        "ok": True,
        "valid": True,
        "source_system": source_system,
        "aggregation": aggregation,
        "window_label": win_label,
        "preview_value": round(agg_val, 4) if agg_val is not None else None,
        "status": status,
        "missing_tags": missing,
        "last_timestamp": max(ts_list) if ts_list else None,
        "tag_details": tag_details,
        "warnings": val.get("warnings", []),
        "errors": [],
    }


def save_source_configuration(
    *,
    report_date: date,
    cell_id: str,
    source_system: str,
    tag_ids: list[int],
    aggregation: str,
    change_reason: str,
    user: User,
) -> dict[str, Any]:
    """Persist multi-tag SOURCE configuration in MySQL, switch cell mode to SOURCE, and preserve history."""
    if not is_portal_admin(user):
        return {"ok": False, "errors": ["Admin authorization required."]}

    val = _validate_source_tags_and_agg(
        cell_id=cell_id, source_system=source_system, tag_ids=tag_ids, aggregation=aggregation
    )
    if not val["ok"]:
        return {"ok": False, "errors": val["errors"], "warnings": val.get("warnings", [])}

    ordered_tags = val["ordered_tags"]
    with transaction.atomic():
        reg = PortalCellRegistry.objects.select_for_update().get(cell_id=cell_id)
        dv, _ = DynamicCellValue.objects.select_for_update().get_or_create(
            cell=reg,
            report_date=report_date,
            defaults={"cell_mode": "SOURCE" if reg.cell_type == "PHD" else reg.cell_type},
        )
        old_mode = dv.cell_mode
        old_tags = list(
            CellTagMapping.objects.filter(cell=reg, is_active=True)
            .order_by("sequence_order", "mapping_id")
            .values_list("tag_name", flat=True)
        )

        # Deactivate prior active mappings (history preserved) & write ordered mappings
        CellTagMapping.objects.filter(cell=reg, is_active=True).update(is_active=False)
        for idx, t in enumerate(ordered_tags, 1):
            CellTagMapping.objects.create(
                cell=reg,
                tag_id=int(t["tag_id"]),
                tag_name=t["tag_name"],
                mapping_role="PRIMARY" if idx == 1 else "COMPONENT",
                sequence_order=idx,
                aggregation_method=aggregation,
                is_active=True,
                created_by=user,
            )

        dv.cell_mode = "SOURCE"
        dv.is_overridden = False
        dv.version += 1
        dv.updated_by = user
        dv.save()

        reg.cell_type = "PHD"
        reg.data_source = f"PHD ({len(ordered_tags)} tag{'s' if len(ordered_tags) > 1 else ''}, {aggregation})"
        reg.is_editable = False
        reg.is_formula_allowed = False
        reg.is_protected = True
        reg.save()

        GovernanceAuditLog.objects.create(
            event_type="SOURCE_CONFIG",
            target_id=cell_id,
            cell_id=cell_id,
            old_value=json.dumps({"mode": old_mode, "tags": old_tags}, default=str),
            new_value=json.dumps({
                "mode": "SOURCE",
                "source_system": source_system,
                "aggregation": aggregation,
                "tags": [t["tag_name"] for t in ordered_tags],
                "reason": change_reason or "",
            }, default=str),
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")

    get_tput_registry_maps.cache_clear()
    prev = preview_source_configuration(
        report_date=report_date, cell_id=cell_id, source_system=source_system, tag_ids=tag_ids, aggregation=aggregation
    )
    return {"ok": True, "mode": "SOURCE", "preview": prev, "warnings": val.get("warnings", [])}
