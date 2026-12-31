"""Database-driven, safe AST-based T'Put Calculation Engine.

Responsibilities:
- Fetch PHD source values from MySQL tag_readings (07:00-07:00), preserving NULL
- Fetch manual/design values and active formulas from Django models
- Validate formula syntax, AST allowlist, field references, and circular dependencies
- Evaluate formulas safely without eval() or exec()
- Preview, transactionally save (with version increment + audit history), and rollback formulas
"""

import ast
from datetime import date
import operator
from typing import Any

from django.db import transaction

from backend.services.phd_data_service import get_tag_window_stats
from reports.models import (
    TPutFieldMaster,
    TPutFormulaAuditHistory,
    TPutFormulaMaster,
    TPutManualValue,
)
from reports.services.tput_seed_service import TPUT_ROWS_SPEC, ensure_tput_seeded

_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}
_SAFE_FUNCS = {
    "min": min,
    "max": max,
    "abs": abs,
    "round": round,
}


class FormulaValidationError(ValueError):
    """Raised when a formula fails AST, reference, or cycle validation."""


def extract_formula_refs(expr: str) -> list[str]:
    """Parse an expression with AST and return referenced field_ids in order."""
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except SyntaxError as exc:
        raise FormulaValidationError(f"Syntax error: {exc.msg}") from exc

    refs: list[str] = []

    def _visit(node: ast.AST) -> None:
        if isinstance(node, ast.Expression):
            _visit(node.body)
        elif isinstance(node, ast.BinOp):
            if type(node.op) not in _BIN_OPS:
                raise FormulaValidationError(f"Unsupported operator: {type(node.op).__name__}")
            _visit(node.left)
            _visit(node.right)
        elif isinstance(node, ast.UnaryOp):
            if type(node.op) not in _UNARY_OPS:
                raise FormulaValidationError(f"Unsupported unary operator: {type(node.op).__name__}")
            _visit(node.operand)
        elif isinstance(node, ast.Constant):
            if not isinstance(node.value, (int, float)) or isinstance(node.value, bool):
                raise FormulaValidationError("Only numeric constants are allowed.")
        elif isinstance(node, ast.Name):
            if node.id not in refs:
                refs.append(node.id)
        elif isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in _SAFE_FUNCS:
                raise FormulaValidationError("Only min, max, abs, round functions are allowed.")
            if node.keywords:
                raise FormulaValidationError("Keyword arguments are not allowed in formulas.")
            for arg in node.args:
                _visit(arg)
        else:
            raise FormulaValidationError(f"Disallowed expression construct: {type(node).__name__}")

    _visit(tree)
    return refs


def eval_safe_ast(expr: str, values: dict[str, float | None]) -> float | None:
    """Safely evaluate a validated AST expression. Preserves NULL (None) if any input is None."""
    tree = ast.parse(expr.strip(), mode="eval")

    def _eval(node: ast.AST) -> float | None:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant):
            return float(node.value)
        if isinstance(node, ast.Name):
            return values.get(node.id)
        if isinstance(node, ast.UnaryOp):
            v = _eval(node.operand)
            return None if v is None else float(_UNARY_OPS[type(node.op)](v))
        if isinstance(node, ast.BinOp):
            lv = _eval(node.left)
            rv = _eval(node.right)
            if lv is None or rv is None:
                return None
            if isinstance(node.op, ast.Div) and rv == 0.0:
                return None
            return float(_BIN_OPS[type(node.op)](lv, rv))
        if isinstance(node, ast.Call):
            fn = _SAFE_FUNCS[node.func.id]  # type: ignore[attr-defined]
            args = [_eval(a) for a in node.args]
            if any(a is None for a in args):
                return None
            return float(fn(*args))
        raise FormulaValidationError(f"Unsupported AST node: {type(node).__name__}")

    return _eval(tree)


def detect_tput_cycles(expr_map: dict[str, str]) -> list[list[str]]:
    """Detect circular dependencies across all active T'Put formulas."""
    adj: dict[str, list[str]] = {}
    for fid, expr in expr_map.items():
        adj[fid] = [r for r in extract_formula_refs(expr) if r in expr_map]

    visited: set[str] = set()
    in_stack: set[str] = set()
    stack: list[str] = []
    cycles: list[list[str]] = []

    def _dfs(u: str) -> None:
        visited.add(u)
        in_stack.add(u)
        stack.append(u)
        for v in adj.get(u, []):
            if v in in_stack:
                cycles.append(stack[stack.index(v):] + [v])
            elif v not in visited:
                _dfs(v)
        stack.pop()
        in_stack.remove(u)

    for fid in adj:
        if fid not in visited:
            _dfs(fid)
    return cycles


def validate_formula_candidate(
    field_id: str,
    new_expr: str,
    known_field_ids: set[str],
    active_formulas: dict[str, str],
) -> list[str]:
    """Validate syntax, field references, and cycle freedom for a candidate formula."""
    if not new_expr or not new_expr.strip():
        raise FormulaValidationError("Formula expression cannot be empty.")
    refs = extract_formula_refs(new_expr)
    unknown = [r for r in refs if r not in known_field_ids]
    if unknown:
        raise FormulaValidationError(f"Unknown field ID(s): {', '.join(unknown)}")
    if field_id in refs:
        raise FormulaValidationError(f"Self-reference detected on {field_id}.")

    candidate_map = dict(active_formulas)
    candidate_map[field_id] = new_expr.strip()
    cycles = detect_tput_cycles(candidate_map)
    if cycles:
        raise FormulaValidationError(f"Circular dependency detected: {' -> '.join(cycles[0])}")
    return refs


def _eval_phd_tag_expr(tag_expr: str, stats: dict[str, dict[str, Any]]) -> tuple[float | None, int]:
    """Evaluate a PHD tag or sum/scaled expression from MySQL tag_readings stats."""
    if "*" in tag_expr:
        base, mult_s = tag_expr.split("*", 1)
        st = stats.get(base.strip(), {})
        avg = st.get("avg")
        cnt = int(st.get("sample_count", 0))
        return (float(avg) * float(mult_s.strip()), cnt) if avg is not None else (None, cnt)
    parts = [p.strip() for p in tag_expr.split("+") if p.strip()]
    avgs = [stats.get(p, {}).get("avg") for p in parts]
    cnts = [int(stats.get(p, {}).get("sample_count", 0)) for p in parts]
    min_cnt = min(cnts) if cnts else 0
    if any(a is None for a in avgs):
        return None, min_cnt
    return float(sum(float(a) for a in avgs)), min_cnt


def _collect_all_base_tags(fields: list[TPutFieldMaster]) -> list[str]:
    tags: set[str] = set()
    for f in fields:
        if not f.phd_tag_expr:
            continue
        expr = f.phd_tag_expr.split("*")[0]
        for p in expr.split("+"):
            if p.strip():
                tags.add(p.strip())
    return sorted(tags)


def _evaluate_all_fields(
    report_date: date,
    override_formula: tuple[str, str] | None = None,
) -> tuple[dict[str, float | None], dict[str, int], dict[str, TPutFormulaMaster], list[TPutFieldMaster]]:
    """Fetch PHD + manual values and evaluate all active formulas in topological order."""
    ensure_tput_seeded(report_date)
    fields = list(TPutFieldMaster.objects.all().order_by("row_index", "col_letter"))
    base_tags = _collect_all_base_tags(fields)
    stats = get_tag_window_stats(report_date, base_tags)

    values: dict[str, float | None] = {}
    samples_map: dict[str, int] = {}
    for f in fields:
        if f.field_category == TPutFieldMaster.CAT_DB_SOURCE:
            val, cnt = _eval_phd_tag_expr(f.phd_tag_expr, stats)
            values[f.field_id] = val
            samples_map[f.field_id] = cnt

    for mv in TPutManualValue.objects.filter(reporting_date=report_date).select_related("field"):
        values[mv.field.field_id] = mv.value

    active_qs = TPutFormulaMaster.objects.filter(is_active=True).select_related("field")
    formula_objs: dict[str, TPutFormulaMaster] = {fm.field_id: fm for fm in active_qs}
    expr_map: dict[str, str] = {fid: fm.formula_expression for fid, fm in formula_objs.items()}
    if override_formula is not None:
        expr_map[override_formula[0]] = override_formula[1]

    # Topological evaluation
    evaluated: set[str] = set()

    def _resolve(fid: str, visiting: set[str]) -> float | None:
        if fid in evaluated:
            return values.get(fid)
        if fid not in expr_map:
            return values.get(fid)
        if fid in visiting:
            raise FormulaValidationError(f"Circular dependency at {fid}")
        visiting.add(fid)
        expr = expr_map[fid]
        for ref in extract_formula_refs(expr):
            if ref in expr_map and ref not in evaluated:
                _resolve(ref, visiting)
        visiting.remove(fid)
        res = eval_safe_ast(expr, values)
        values[fid] = res
        evaluated.add(fid)
        return res

    for fid in expr_map:
        _resolve(fid, set())

    return values, samples_map, formula_objs, fields


def compute_tput_sheet(report_date: date) -> dict[str, Any]:
    """Compute the complete T'Put sheet (A2:O21 main table + G25:M26 scratch cells)."""
    values, samples_map, formula_objs, fields = _evaluate_all_fields(report_date)
    field_by_id = {f.field_id: f for f in fields}

    main_rows = []
    for (
        r_idx, proc, ptype, basis, stream, tag_expr, tag_uom, uom, uom_basis,
        _des_k, _dens_m, remarks, _h_frm, _l_item, _o_frm,
    ) in TPUT_ROWS_SPEC:
        r_tag = f"R{r_idx:02d}"

        def _cell_info(col: str) -> dict[str, Any]:
            fid = f"TPUT_{r_tag}_{col}"
            fobj = field_by_id.get(fid)
            fm = formula_objs.get(fid)
            val = values.get(fid)
            return {
                "field_id": fid if fobj else None,
                "value": val,
                "category": fobj.field_category if fobj else "EMPTY",
                "is_editable": bool(fobj and fobj.is_editable),
                "is_formula": fm is not None,
                "formula_id": fm.formula_id if fm else None,
                "formula_expr": fm.formula_expression if fm else None,
                "formula_version": fm.formula_version if fm else None,
                "samples": samples_map.get(fid),
            }

        main_rows.append({
            "row_index": r_idx,
            "A_PROCESSES": proc,
            "B_PROCESS_TYPE": ptype,
            "C_BASIS": basis,
            "D_FEED_STREAMS": stream,
            "E_TPUT_TAGS": tag_expr,
            "F_TAGS_UOM": tag_uom,
            "G_VALUE": _cell_info("G"),
            "H_TPUT_DAY": _cell_info("H"),
            "I_UOM": uom,
            "J_UOM_BASIS": uom_basis,
            "K_DESIGN_CAP": _cell_info("K"),
            "L_UTILIZED_CAP": _cell_info("L"),
            "M_DENSITY": _cell_info("M"),
            "N_REMARKS": remarks,
            "O_TPUT_MTPD": _cell_info("O"),
        })

    scratch_cells = []
    for fid, coord, label in [("TPUT_R25_G", "G25", "Scratch G25"), ("TPUT_R26_M", "M26", "Scratch M26")]:
        fm = formula_objs.get(fid)
        scratch_cells.append({
            "coord": coord,
            "field_id": fid,
            "label": label,
            "value": values.get(fid),
            "formula_id": fm.formula_id if fm else None,
            "formula_expr": fm.formula_expression if fm else None,
            "formula_version": fm.formula_version if fm else None,
        })

    return {
        "report_date": report_date.strftime("%Y-%m-%d"),
        "main_rows": main_rows,
        "scratch_cells": scratch_cells,
        "fields_meta": [
            {
                "field_id": f.field_id,
                "row_index": f.row_index,
                "process_name": f.process_name,
                "col_letter": f.col_letter,
                "field_name": f.field_name,
                "unit": f.unit,
                "field_category": f.field_category,
                "is_editable": f.is_editable,
            }
            for f in fields
        ],
    }


def preview_formula_change(field_id: str, new_expr: str, report_date: date) -> dict[str, Any]:
    """Validate a candidate formula and preview its recalculated output without saving."""
    ensure_tput_seeded(report_date)
    fields = list(TPutFieldMaster.objects.all())
    known_ids = {f.field_id for f in fields}
    if field_id not in known_ids:
        raise FormulaValidationError(f"Unknown field_id: {field_id}")

    active_objs = {fm.field_id: fm for fm in TPutFormulaMaster.objects.filter(is_active=True)}
    active_map = {fid: fm.formula_expression for fid, fm in active_objs.items()}
    refs = validate_formula_candidate(field_id, new_expr, known_ids, active_map)

    prev_vals, _, _, _ = _evaluate_all_fields(report_date)
    new_vals, _, _, _ = _evaluate_all_fields(report_date, override_formula=(field_id, new_expr.strip()))

    downstream = [
        fid for fid, expr in active_map.items()
        if fid != field_id and field_id in extract_formula_refs(expr)
    ]
    return {
        "valid": True,
        "field_id": field_id,
        "formula_id": active_objs[field_id].formula_id if field_id in active_objs else None,
        "old_formula": active_map.get(field_id, ""),
        "new_formula": new_expr.strip(),
        "referenced_fields": [{"field_id": r, "value": prev_vals.get(r)} for r in refs],
        "previous_value": prev_vals.get(field_id),
        "preview_value": new_vals.get(field_id),
        "downstream_changes": [
            {"field_id": d, "old_value": prev_vals.get(d), "new_value": new_vals.get(d)}
            for d in downstream
        ],
    }


@transaction.atomic
def save_formula_change(
    field_id: str,
    new_expr: str,
    user: Any,
    change_reason: str = "",
    report_date: date = date(2026, 12, 7),
) -> TPutFormulaMaster:
    """Validate and transactionally save a new formula version with audit history."""
    ensure_tput_seeded(report_date)
    fields = list(TPutFieldMaster.objects.all())
    known_ids = {f.field_id for f in fields}
    active_objs = {fm.field_id: fm for fm in TPutFormulaMaster.objects.filter(is_active=True)}
    active_map = {fid: fm.formula_expression for fid, fm in active_objs.items()}
    validate_formula_candidate(field_id, new_expr, known_ids, active_map)

    field_obj = TPutFieldMaster.objects.get(field_id=field_id)
    old_fm = active_objs.get(field_id)
    old_expr = old_fm.formula_expression if old_fm else ""
    old_ver = old_fm.formula_version if old_fm else 0
    new_ver = old_ver + 1

    if old_fm:
        old_fm.is_active = False
        old_fm.save(update_fields=["is_active"])

    new_fm = TPutFormulaMaster.objects.create(
        formula_id=f"FRM_{field_id}_V{new_ver}",
        field=field_obj,
        formula_expression=new_expr.strip(),
        formula_version=new_ver,
        is_active=True,
        updated_by=user,
    )
    TPutFormulaAuditHistory.objects.create(
        formula=new_fm,
        field=field_obj,
        old_formula=old_expr,
        new_formula=new_expr.strip(),
        old_version=old_ver if old_fm else None,
        new_version=new_ver,
        changed_by=user,
        change_reason=change_reason,
    )
    return new_fm


@transaction.atomic
def rollback_formula_version(
    field_id: str,
    target_version: int,
    user: Any,
    change_reason: str = "",
    report_date: date = date(2026, 12, 7),
) -> TPutFormulaMaster:
    """Roll back a field's active formula to a previous version (creates a new version + audit)."""
    target_fm = TPutFormulaMaster.objects.get(field_id=field_id, formula_version=target_version)
    reason = change_reason or f"Rollback to version {target_version} ({target_fm.formula_id})"
    return save_formula_change(
        field_id=field_id,
        new_expr=target_fm.formula_expression,
        user=user,
        change_reason=reason,
        report_date=report_date,
    )
