"""Safe, MySQL-driven formula parser, global [CELL_ID] resolver, preview & save engine."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
import re
from typing import Any

from django.contrib.auth.models import User
from django.db import transaction
import openpyxl

from reports.models import PortalCellRegistry, TPutFormula, TPutFormulaAudit
from reports.services.cell_registry_service import get_tput_registry_maps
from reports.services.tput_service import WORKBOOK_PATH


class FormulaError(ValueError):
    """Raised on formula syntax, missing reference, type mismatch, cycle, or arithmetic error."""


@dataclass
class _Tok:
    kind: str  # NUM, REF, CID, OP, LPAREN, RPAREN, EOF
    val: Any


_TOK_RE = re.compile(
    r"(?P<SPACE>\s+)"
    r"|(?P<CID>\[[A-Za-z0-9_]+\])"
    r"|(?P<REF>\$?[A-Z]{1,2}\$?\d+)"
    r"|(?P<NUM>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)"
    r"|(?P<OP>[+\-*/^])"
    r"|(?P<LPAREN>\()"
    r"|(?P<RPAREN>\))"
)


def _norm_ref(ref: str) -> str:
    return ref.replace("$", "").upper()


def parse_tput_formula(expr: str) -> tuple[tuple, list[str], list[str]]:
    """Parse an Excel or [CELL_ID] formula safely (no eval/exec).

    Returns (ast, coord_refs, cell_id_refs).
    """
    s = (expr or "").strip()
    if not s:
        raise FormulaError("Formula expression cannot be empty.")
    if s.startswith("="):
        s = s[1:].strip()
    if s.startswith("+") and len(s) > 1 and not s[1].isdigit():
        s = s[1:].strip()

    tokens: list[_Tok] = []
    pos = 0
    while pos < len(s):
        m = _TOK_RE.match(s, pos)
        if not m:
            raise FormulaError(f"Unsupported or invalid syntax at '{s[pos:]}'")
        kind = m.lastgroup
        txt = m.group(0)
        pos = m.end()
        if kind == "SPACE":
            continue
        if kind == "NUM":
            tokens.append(_Tok("NUM", float(txt)))
        elif kind == "CID":
            tokens.append(_Tok("CID", txt[1:-1].upper()))
        elif kind == "REF":
            tokens.append(_Tok("REF", _norm_ref(txt)))
        else:
            tokens.append(_Tok(kind, txt))
    tokens.append(_Tok("EOF", None))

    idx = 0
    coord_refs: list[str] = []
    cid_refs: list[str] = []

    def peek() -> _Tok:
        return tokens[idx]

    def consume(k: str | None = None) -> _Tok:
        nonlocal idx
        t = tokens[idx]
        if k and t.kind != k:
            raise FormulaError(f"Expected {k}, got {t.kind} ({t.val})")
        idx += 1
        return t

    def p_add() -> tuple:
        node = p_mul()
        while peek().kind == "OP" and peek().val in ("+", "-"):
            op = consume("OP").val
            node = ("BIN", op, node, p_mul())
        return node

    def p_mul() -> tuple:
        node = p_pow()
        while peek().kind == "OP" and peek().val in ("*", "/"):
            op = consume("OP").val
            node = ("BIN", op, node, p_pow())
        return node

    def p_pow() -> tuple:
        node = p_un()
        if peek().kind == "OP" and peek().val == "^":
            consume("OP")
            return ("BIN", "^", node, p_pow())
        return node

    def p_un() -> tuple:
        if peek().kind == "OP" and peek().val in ("+", "-"):
            return ("UN", consume("OP").val, p_un())
        return p_prim()

    def p_prim() -> tuple:
        t = peek()
        if t.kind == "NUM":
            consume()
            return ("NUM", t.val)
        if t.kind == "REF":
            r = consume().val
            if r not in coord_refs:
                coord_refs.append(r)
            return ("REF", r)
        if t.kind == "CID":
            cid = consume().val
            if cid not in cid_refs:
                cid_refs.append(cid)
            return ("CID", cid)
        if t.kind == "LPAREN":
            consume("LPAREN")
            n = p_add()
            consume("RPAREN")
            return n
        raise FormulaError(f"Unexpected token: {t.val}")

    ast = p_add()
    if peek().kind != "EOF":
        raise FormulaError(f"Unexpected trailing token: {peek().val}")
    return ast, coord_refs, cid_refs


def ensure_tput_formulas_seeded() -> int:
    """Seed T'puts formula cells (H, L, O) from original Excel workbook into MySQL if empty."""
    if TPutFormula.objects.exists():
        return TPutFormula.objects.count()

    wb = openpyxl.load_workbook(WORKBOOK_PATH, data_only=False, read_only=True)
    ws = wb["T'puts"]
    headers = {
        8: str(ws.cell(2, 8).value or "T'PUT/DAY").strip(),
        12: str(ws.cell(2, 12).value or "Utilized Capacity").strip(),
        15: str(ws.cell(2, 15).value or "T'put (MT/DAY)").strip(),
    }
    col_letters = {8: "H", 12: "L", 15: "O"}
    objs = []
    for r_idx in range(3, 22):
        for c_idx in (8, 12, 15):
            raw = ws.cell(r_idx, c_idx).value
            if isinstance(raw, str) and raw.startswith("="):
                col_l = col_letters[c_idx]
                coord = f"{col_l}{r_idx}"
                objs.append(
                    TPutFormula(
                        formula_id=f"FRM_TPUT_R{r_idx:02d}_{col_l}",
                        row_index=r_idx,
                        column_letter=col_l,
                        excel_cell=coord,
                        field_label=headers[c_idx],
                        original_excel_formula=raw,
                        formula_expression=raw,
                        formula_version=1,
                        is_active=True,
                    )
                )
    wb.close()
    TPutFormula.objects.bulk_create(objs)
    return len(objs)


def _to_float_strict(v: Any, ref_label: str) -> float | None:
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        raise FormulaError(f"Type error: '{ref_label}' is boolean, expected numeric.")
    try:
        return float(v)
    except (TypeError, ValueError):
        raise FormulaError(f"Type error: '{ref_label}' has non-numeric value '{v}'.")


def _eval_ast(node: tuple, lookup_coord, lookup_cid) -> float | None:
    kind = node[0]
    if kind == "NUM":
        return node[1]
    if kind == "REF":
        return _to_float_strict(lookup_coord(node[1]), node[1])
    if kind == "CID":
        return _to_float_strict(lookup_cid(node[1]), f"[{node[1]}]")
    if kind == "UN":
        v = _eval_ast(node[2], lookup_coord, lookup_cid)
        if v is None:
            return None
        return -v if node[1] == "-" else v
    if kind == "BIN":
        lv = _eval_ast(node[2], lookup_coord, lookup_cid)
        rv = _eval_ast(node[3], lookup_coord, lookup_cid)
        if lv is None or rv is None:
            return None
        op = node[1]
        if op == "+":
            return lv + rv
        if op == "-":
            return lv - rv
        if op == "*":
            return lv * rv
        if op == "/":
            if rv == 0.0:
                raise FormulaError("Division by zero")
            return lv / rv
        if op == "^":
            return lv ** rv
    raise FormulaError("Invalid AST")


@lru_cache(maxsize=1)
def _get_cached_tput_formulas() -> tuple[dict[str, TPutFormula], dict[str, tuple], dict[str, list[str]], dict[str, list[str]], dict[str, str]]:
    """Load and parse active TPutFormula definitions once; cleared on formula save."""
    ensure_tput_formulas_seeded()
    _, cid_to_coord, _ = get_tput_registry_maps()
    formulas = {f.excel_cell: f for f in TPutFormula.objects.filter(is_active=True)}
    ast_map: dict[str, tuple] = {}
    upstream: dict[str, list[str]] = {}
    downstream: dict[str, list[str]] = defaultdict(list)
    errors: dict[str, str] = {}

    for coord, fm in formulas.items():
        try:
            ast, c_refs, cid_refs = parse_tput_formula(fm.formula_expression)
            all_deps: list[str] = list(c_refs)
            for cid in cid_refs:
                mapped_coord = cid_to_coord.get(cid)
                if mapped_coord:
                    if mapped_coord not in all_deps:
                        all_deps.append(mapped_coord)
                elif not PortalCellRegistry.objects.filter(cell_id=cid).exists():
                    raise FormulaError(f"Missing reference: [{cid}] is not registered.")
                else:
                    all_deps.append(f"[{cid}]")
            ast_map[coord] = ast
            upstream[coord] = all_deps
            for r in all_deps:
                if coord not in downstream[r]:
                    downstream[r].append(coord)
        except FormulaError as exc:
            errors[coord] = str(exc)
            upstream[coord] = []

    return formulas, ast_map, upstream, dict(downstream), errors


def evaluate_tput_graph(
    base_cells: dict[str, Any],
    override_formula: tuple[str, str] | None = None,
    external_cell_values: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate all active TPutFormula rows using cached ASTs & dependency graph."""
    _, cid_to_coord, _ = get_tput_registry_maps()
    ext_vals = external_cell_values or {}

    formulas, c_ast, c_up, c_down, c_err = _get_cached_tput_formulas()
    expr_map = {coord: f.formula_expression for coord, f in formulas.items()}

    if override_formula is None and not ext_vals:
        ast_map = c_ast
        upstream = c_up
        downstream = c_down
        errors = dict(c_err)
    else:
        ast_map = dict(c_ast)
        upstream = {k: list(v) for k, v in c_up.items()}
        downstream = defaultdict(list, {k: list(v) for k, v in c_down.items()})
        errors = dict(c_err)
        if override_formula:
            ov_coord, ov_expr = override_formula
            expr_map[ov_coord] = ov_expr
            errors.pop(ov_coord, None)
            try:
                ast, c_refs, cid_refs = parse_tput_formula(ov_expr)
                all_deps = list(c_refs)
                for cid in cid_refs:
                    mapped_coord = cid_to_coord.get(cid)
                    if mapped_coord:
                        if mapped_coord not in all_deps:
                            all_deps.append(mapped_coord)
                    elif cid not in ext_vals and not PortalCellRegistry.objects.filter(cell_id=cid).exists():
                        raise FormulaError(f"Missing reference: [{cid}] is not registered.")
                    else:
                        all_deps.append(f"[{cid}]")
                ast_map[ov_coord] = ast
                upstream[ov_coord] = all_deps
                for r in all_deps:
                    if ov_coord not in downstream[r]:
                        downstream[r].append(ov_coord)
            except FormulaError as exc:
                errors[ov_coord] = str(exc)
                ast_map.pop(ov_coord, None)
                upstream[ov_coord] = []

    memo: dict[str, float | None] = {}
    visiting: set[str] = set()

    def _lookup_coord(coord: str) -> Any:
        if coord in memo:
            return memo[coord]
        if coord in visiting:
            raise FormulaError(f"Circular dependency involving {coord}")
        if coord in ast_map:
            visiting.add(coord)
            try:
                val = _eval_ast(ast_map[coord], _lookup_coord, _lookup_cid)
                memo[coord] = val
                return val
            except FormulaError as exc:
                errors[coord] = str(exc)
                memo[coord] = None
                return None
            finally:
                visiting.discard(coord)
        return base_cells.get(coord)

    def _lookup_cid(cid: str) -> Any:
        if cid in cid_to_coord:
            return _lookup_coord(cid_to_coord[cid])
        if cid in ext_vals:
            return ext_vals[cid]
        raise FormulaError(f"Missing reference: [{cid}] has no registered value.")

    for coord in expr_map:
        if coord not in memo and coord not in errors:
            _lookup_coord(coord)

    missing_inputs: dict[str, list[str]] = {}
    for coord, refs in upstream.items():
        if memo.get(coord) is None and coord not in errors:
            miss = []
            for r in refs:
                if r.startswith("["):
                    cid = r[1:-1]
                    if ext_vals.get(cid) is None:
                        miss.append(r)
                else:
                    v = memo.get(r) if r in expr_map else base_cells.get(r)
                    try:
                        if v is None or v == "" or float(v) != float(v):
                            miss.append(r)
                    except (TypeError, ValueError):
                        miss.append(r)
            if miss:
                missing_inputs[coord] = miss

    return {
        "values": memo,
        "errors": errors,
        "missing_inputs": missing_inputs,
        "upstream": upstream,
        "downstream": dict(downstream),
        "formulas": formulas,
    }


def _find_cycle(start_coord: str, upstream: dict[str, list[str]]) -> list[str] | None:
    visiting: set[str] = set()
    path: list[str] = []

    def _dfs(node: str) -> list[str] | None:
        if node in visiting:
            return path[path.index(node):] + [node]
        visiting.add(node)
        path.append(node)
        for dep in upstream.get(node, []):
            cyc = _dfs(dep)
            if cyc:
                return cyc
        path.pop()
        visiting.remove(node)
        return None

    return _dfs(start_coord)


def preview_tput_formula(
    *,
    formula_id: str,
    proposed_expression: str,
    base_cells: dict[str, Any],
    external_cell_values: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate syntax, missing refs, type errors, cycles, div-zero, and compute preview."""
    ensure_tput_formulas_seeded()
    _, cid_to_coord, _ = get_tput_registry_maps()
    fm = TPutFormula.objects.filter(formula_id=formula_id).first()
    if not fm:
        return {"valid": False, "errors": [f"Formula {formula_id} not found."]}

    try:
        _, c_refs, cid_refs = parse_tput_formula(proposed_expression)
    except FormulaError as exc:
        return {"valid": False, "errors": [str(exc)], "previous_formula": fm.formula_expression}

    prev_res = evaluate_tput_graph(base_cells, external_cell_values=external_cell_values)
    new_res = evaluate_tput_graph(
        base_cells,
        override_formula=(fm.excel_cell, proposed_expression),
        external_cell_values=external_cell_values,
    )

    cyc = _find_cycle(fm.excel_cell, new_res["upstream"])
    if cyc:
        return {
            "valid": False,
            "errors": [f"Circular dependency detected: {' -> '.join(cyc)}"],
            "previous_formula": fm.formula_expression,
        }

    if fm.excel_cell in new_res["errors"]:
        return {
            "valid": False,
            "errors": [new_res["errors"][fm.excel_cell]],
            "previous_formula": fm.formula_expression,
        }

    affected = []
    queue = list(new_res["downstream"].get(fm.excel_cell, []))
    seen = set()
    while queue:
        cur = queue.pop(0)
        if cur in seen or cur == fm.excel_cell:
            continue
        seen.add(cur)
        ov = prev_res["values"].get(cur)
        nv = new_res["values"].get(cur)
        if ov != nv:
            affected.append({"cell": cur, "previous": ov, "preview": nv})
        queue.extend(new_res["downstream"].get(cur, []))

    all_refs = list(c_refs) + [f"[{cid}] ({cid_to_coord.get(cid, 'CROSS_SHEET')})" for cid in cid_refs]
    return {
        "valid": True,
        "errors": [],
        "formula_id": fm.formula_id,
        "excel_cell": fm.excel_cell,
        "formula_version": fm.formula_version,
        "previous_formula": fm.formula_expression,
        "proposed_formula": proposed_expression.strip(),
        "previous_result": prev_res["values"].get(fm.excel_cell),
        "preview_result": new_res["values"].get(fm.excel_cell),
        "referenced_inputs": all_refs,
        "affected_downstream": affected,
    }


def save_tput_formula(
    *,
    formula_id: str,
    proposed_expression: str,
    change_reason: str,
    base_cells: dict[str, Any],
    user: User,
    external_cell_values: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Verify, atomically save formula in MySQL, increment version, and log audit."""
    prev = preview_tput_formula(
        formula_id=formula_id,
        proposed_expression=proposed_expression,
        base_cells=base_cells,
        external_cell_values=external_cell_values,
    )
    if not prev.get("valid"):
        return {"saved": False, "errors": prev.get("errors", ["Verification failed."])}

    new_expr = prev["proposed_formula"]
    with transaction.atomic():
        fm = TPutFormula.objects.select_for_update().get(formula_id=formula_id)
        old_expr = fm.formula_expression
        old_ver = fm.formula_version
        if new_expr == old_expr:
            return {"saved": False, "errors": ["Proposed formula is identical to current formula."]}
        fm.formula_expression = new_expr
        fm.formula_version = old_ver + 1
        fm.updated_by = user
        fm.save(update_fields=["formula_expression", "formula_version", "updated_by", "updated_at"])

        TPutFormulaAudit.objects.create(
            formula=fm,
            previous_expression=old_expr,
            new_expression=new_expr,
            previous_version=old_ver,
            new_version=fm.formula_version,
            changed_by=user,
            change_reason=(change_reason or "Admin formula update")[:300],
        )

    _get_cached_tput_formulas.cache_clear()
    return {
        "saved": True,
        "formula_id": fm.formula_id,
        "new_version": fm.formula_version,
        "new_expression": fm.formula_expression,
    }
