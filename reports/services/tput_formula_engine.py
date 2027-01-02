"""Safe, MySQL-driven formula parser, global [CELL_ID] & range resolver, preview & save engine."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
import math
import re
from typing import Any

from django.contrib.auth.models import User
from django.db import transaction
import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter

from reports.models import (
    GovernanceAuditLog,
    PortalCellRegistry,
    ReportingTable,
    TableColumn,
    TableRow,
    TPutFormula,
    TPutFormulaAudit,
)
from reports.services.cell_registry_service import get_tput_registry_maps
from reports.services.tput_service import WORKBOOK_PATH

ALLOWED_FUNCTIONS = {
    "SUM", "AVERAGE", "AVG", "MIN", "MAX", "COUNT",
    "IF", "AND", "OR", "NOT", "SUMIF", "COUNTIF",
    "ROUND", "ABS", "SQRT", "IFERROR", "ISBLANK",
}


class FormulaError(ValueError):
    """Raised on formula syntax, missing reference, type mismatch, cycle, or arithmetic error."""


@dataclass
class _Tok:
    kind: str  # NUM, STR, REF, CID, RANGE_REF, RANGE_CID, FUNC, OP, LPAREN, RPAREN, COMMA, EOF
    val: Any


_TOK_RE = re.compile(
    r"(?P<SPACE>\s+)"
    r"|(?P<STR>\"[^\"]*\")"
    r"|(?P<RANGE_CID>\[[A-Za-z0-9_]+\]\s*:\s*\[[A-Za-z0-9_]+\])"
    r"|(?P<CID>\[[A-Za-z0-9_]+\])"
    r"|(?P<RANGE_REF>\$?[A-Z]{1,2}\$?\d+\s*:\s*\$?[A-Z]{1,2}\$?\d+)"
    r"|(?P<REF>\$?[A-Z]{1,2}\$?\d+(?!\s*\())"
    r"|(?P<NUM>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)"
    r"|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<OP2><=|>=|<>)"
    r"|(?P<OP>[+\-*/^=<>])"
    r"|(?P<LPAREN>\()"
    r"|(?P<RPAREN>\))"
    r"|(?P<COMMA>,)"
)


def _norm_ref(ref: str) -> str:
    return ref.replace("$", "").strip().upper()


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
        elif kind == "STR":
            tokens.append(_Tok("STR", txt[1:-1]))
        elif kind == "RANGE_CID":
            a, b = [p.strip()[1:-1].upper() for p in txt.split(":", 1)]
            tokens.append(_Tok("RANGE_CID", (a, b)))
        elif kind == "CID":
            tokens.append(_Tok("CID", txt[1:-1].upper()))
        elif kind == "RANGE_REF":
            a, b = [_norm_ref(p) for p in txt.split(":", 1)]
            tokens.append(_Tok("RANGE_REF", (a, b)))
        elif kind == "REF":
            tokens.append(_Tok("REF", _norm_ref(txt)))
        elif kind == "IDENT":
            up = txt.upper()
            if up not in ALLOWED_FUNCTIONS:
                raise FormulaError(f"Unsupported function '{txt}'")
            tokens.append(_Tok("FUNC", up))
        elif kind in ("OP", "OP2"):
            tokens.append(_Tok("OP", txt))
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

    def p_cmp() -> tuple:
        node = p_add()
        while peek().kind == "OP" and peek().val in ("=", "<>", "<", "<=", ">", ">="):
            op = consume("OP").val
            node = ("BIN", op, node, p_add())
        return node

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
        if t.kind == "STR":
            consume()
            return ("STR", t.val)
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
        if t.kind == "RANGE_REF":
            a, b = consume().val
            return ("RANGE_REF", a, b)
        if t.kind == "RANGE_CID":
            a, b = consume().val
            return ("RANGE_CID", a, b)
        if t.kind == "FUNC":
            fn = consume("FUNC").val
            consume("LPAREN")
            args: list[tuple] = []
            if peek().kind != "RPAREN":
                args.append(p_cmp())
                while peek().kind == "COMMA":
                    consume("COMMA")
                    args.append(p_cmp())
            consume("RPAREN")
            return ("CALL", fn, args)
        if t.kind == "LPAREN":
            consume("LPAREN")
            n = p_cmp()
            consume("RPAREN")
            return n
        raise FormulaError(f"Unexpected token: {t.val}")

    ast = p_cmp()
    if peek().kind != "EOF":
        raise FormulaError(f"Unexpected trailing token: {peek().val}")
    return ast, coord_refs, cid_refs


def ensure_tput_formulas_seeded() -> int:
    """Seed T'puts formula cells (H, L, O) from workbook cache/spec into MySQL if empty."""
    if TPutFormula.objects.exists():
        return TPutFormula.objects.count()

    from reports.services.tput_service import _load_tput_workbook_spec

    spec = _load_tput_workbook_spec()
    headers = spec["headers"]
    col_map = {7: ("H", headers[7] if len(headers) > 7 else "T'PUT/DAY"), 11: ("L", headers[11] if len(headers) > 11 else "Utilized Capacity"), 14: ("O", headers[14] if len(headers) > 14 else "T'put (MT/DAY)")}
    objs = []
    for r in spec["rows"]:
        r_idx = r["row_index"]
        forms = r["formulas"]
        for c_idx, (col_l, label) in col_map.items():
            raw = forms[c_idx] if c_idx < len(forms) else None
            if isinstance(raw, str) and raw.startswith("="):
                coord = f"{col_l}{r_idx}"
                objs.append(
                    TPutFormula(
                        formula_id=f"FRM_TPUT_R{r_idx:02d}_{col_l}",
                        row_index=r_idx,
                        column_letter=col_l,
                        excel_cell=coord,
                        field_label=str(label)[:64],
                        original_excel_formula=raw,
                        formula_expression=raw,
                        formula_version=1,
                        is_active=True,
                    )
                )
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


def _expand_coord_range(a: str, b: str) -> list[str]:
    m1 = re.match(r"([A-Z]+)(\d+)", a)
    m2 = re.match(r"([A-Z]+)(\d+)", b)
    if not m1 or not m2:
        return []
    c1, r1 = column_index_from_string(m1.group(1)), int(m1.group(2))
    c2, r2 = column_index_from_string(m2.group(1)), int(m2.group(2))
    return [
        f"{get_column_letter(ci)}{ri}"
        for ri in range(min(r1, r2), max(r1, r2) + 1)
        for ci in range(min(c1, c2), max(c1, c2) + 1)
    ]


def _expand_cid_range(cid_a: str, cid_b: str, cid_to_coord: dict[str, str]) -> list[str]:
    """Expand [CELL_A]:[CELL_B] using registered Excel coords or dynamic row/col grid."""
    if cid_a in cid_to_coord and cid_b in cid_to_coord:
        ca, cb = cid_to_coord[cid_a], cid_to_coord[cid_b]
        if re.match(r"^[A-Z]{1,2}\d+$", ca) and re.match(r"^[A-Z]{1,2}\d+$", cb):
            return _expand_coord_range(ca, cb)

    # Fallback: expand over active TableRow / TableColumn order
    ra = PortalCellRegistry.objects.filter(cell_id=cid_a).first()
    rb = PortalCellRegistry.objects.filter(cell_id=cid_b).first()
    if not ra or not rb:
        raise FormulaError(f"Missing range reference: [{cid_a}]:[{cid_b}]")
    rows = list(TableRow.objects.filter(table_id="TPUT_MAIN", is_active=True).order_by("display_order").values_list("row_code", flat=True))
    cols = list(TableColumn.objects.filter(table_id="TPUT_MAIN", is_active=True).order_by("display_order").values_list("field_id", flat=True))
    if ra.row_id not in rows or rb.row_id not in rows or ra.field_id not in cols or rb.field_id not in cols:
        return [cid_a, cid_b]
    r1, r2 = rows.index(ra.row_id), rows.index(rb.row_id)
    c1, c2 = cols.index(ra.field_id), cols.index(rb.field_id)
    out = []
    for ri in range(min(r1, r2), max(r1, r2) + 1):
        for ci in range(min(c1, c2), max(c1, c2) + 1):
            out.append(f"TPUT_{rows[ri]}_{cols[ci]}")
    return out


def _matches_criteria(val: Any, criteria: Any) -> bool:
    if isinstance(criteria, str):
        c = criteria.strip()
        for op in ("<=", ">=", "<>", "<", ">", "="):
            if c.startswith(op):
                rhs = c[len(op):].strip()
                try:
                    lv = float(val)
                    rv = float(rhs)
                    return {"<=": lv <= rv, ">=": lv >= rv, "<>": lv != rv, "<": lv < rv, ">": lv > rv, "=": lv == rv}[op]
                except (TypeError, ValueError):
                    return str(val) == rhs if op == "=" else (str(val) != rhs if op == "<>" else False)
        return str(val) == c
    return val == criteria


def _eval_ast(node: tuple, lookup_coord, lookup_cid, cid_to_coord: dict[str, str]) -> Any:
    kind = node[0]
    if kind == "NUM":
        return node[1]
    if kind == "STR":
        return node[1]
    if kind == "REF":
        return lookup_coord(node[1])
    if kind == "CID":
        return lookup_cid(node[1])
    if kind == "RANGE_REF":
        return [lookup_coord(c) for c in _expand_coord_range(node[1], node[2])]
    if kind == "RANGE_CID":
        items = _expand_cid_range(node[1], node[2], cid_to_coord)
        return [lookup_coord(x) if re.match(r"^[A-Z]{1,2}\d+$", x) else lookup_cid(x) for x in items]
    if kind == "UN":
        v = _to_float_strict(_eval_ast(node[2], lookup_coord, lookup_cid, cid_to_coord), "unary")
        if v is None:
            return None
        return -v if node[1] == "-" else v
    if kind == "BIN":
        op = node[1]
        lv_raw = _eval_ast(node[2], lookup_coord, lookup_cid, cid_to_coord)
        rv_raw = _eval_ast(node[3], lookup_coord, lookup_cid, cid_to_coord)
        if op in ("=", "<>", "<", "<=", ">", ">="):
            if lv_raw is None or rv_raw is None:
                return False
            if op == "=":
                return lv_raw == rv_raw
            if op == "<>":
                return lv_raw != rv_raw
            lf = _to_float_strict(lv_raw, "lhs")
            rf = _to_float_strict(rv_raw, "rhs")
            if lf is None or rf is None:
                return False
            return {"<": lf < rf, "<=": lf <= rf, ">": lf > rf, ">=": lf >= rf}[op]

        lv = _to_float_strict(lv_raw, "lhs")
        rv = _to_float_strict(rv_raw, "rhs")
        if lv is None or rv is None:
            return None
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

    if kind == "CALL":
        fn, args = node[1], node[2]
        if fn == "IFERROR":
            if len(args) < 2:
                raise FormulaError("IFERROR requires 2 arguments")
            try:
                return _eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord)
            except FormulaError:
                return _eval_ast(args[1], lookup_coord, lookup_cid, cid_to_coord)
        if fn == "ISBLANK":
            v = _eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord)
            return v is None or v == ""
        if fn == "IF":
            cond = _eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord)
            if cond:
                return _eval_ast(args[1], lookup_coord, lookup_cid, cid_to_coord)
            return _eval_ast(args[2], lookup_coord, lookup_cid, cid_to_coord) if len(args) >= 3 else 0.0
        if fn == "AND":
            return all(bool(_eval_ast(a, lookup_coord, lookup_cid, cid_to_coord)) for a in args)
        if fn == "OR":
            return any(bool(_eval_ast(a, lookup_coord, lookup_cid, cid_to_coord)) for a in args)
        if fn == "NOT":
            return not bool(_eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord))
        if fn in ("SUMIF", "COUNTIF"):
            rng_vals = _eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord)
            crit = _eval_ast(args[1], lookup_coord, lookup_cid, cid_to_coord)
            sum_vals = _eval_ast(args[2], lookup_coord, lookup_cid, cid_to_coord) if (fn == "SUMIF" and len(args) >= 3) else rng_vals
            if not isinstance(rng_vals, list):
                rng_vals = [rng_vals]
            if not isinstance(sum_vals, list):
                sum_vals = [sum_vals]
            matched = []
            for idx_i, rv_i in enumerate(rng_vals):
                if rv_i is not None and _matches_criteria(rv_i, crit):
                    if fn == "COUNTIF":
                        matched.append(1.0)
                    elif idx_i < len(sum_vals) and sum_vals[idx_i] is not None:
                        matched.append(_to_float_strict(sum_vals[idx_i], "SUMIF"))
            return float(sum(x for x in matched if x is not None))

        flat: list[float] = []
        for a in args:
            val = _eval_ast(a, lookup_coord, lookup_cid, cid_to_coord)
            items = val if isinstance(val, list) else [val]
            for it in items:
                if it is not None and it != "":
                    flat.append(_to_float_strict(it, fn))

        if fn == "SUM":
            return sum(flat) if flat else None
        if fn in ("AVERAGE", "AVG"):
            return (sum(flat) / len(flat)) if flat else None
        if fn == "MIN":
            return min(flat) if flat else None
        if fn == "MAX":
            return max(flat) if flat else None
        if fn == "COUNT":
            return float(len(flat))
        if fn == "ABS":
            return abs(flat[0]) if flat else None
        if fn == "SQRT":
            if not flat:
                return None
            if flat[0] < 0:
                raise FormulaError("SQRT of negative number")
            return math.sqrt(flat[0])
        if fn == "ROUND":
            if not args:
                return None
            v = _to_float_strict(_eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord), "ROUND")
            d = int(_to_float_strict(_eval_ast(args[1], lookup_coord, lookup_cid, cid_to_coord), "ROUND_DIGITS") or 0) if len(args) > 1 else 0
            return round(v, d) if v is not None else None

    raise FormulaError("Invalid AST")


def _extract_deps(ast: tuple, c_refs: list[str], cid_refs: list[str], cid_to_coord: dict[str, str], ext_vals: dict[str, Any]) -> list[str]:
    all_deps: list[str] = list(c_refs)
    for cid in cid_refs:
        mapped = cid_to_coord.get(cid)
        if mapped:
            if mapped not in all_deps:
                all_deps.append(mapped)
        elif cid not in ext_vals and not PortalCellRegistry.objects.filter(cell_id=cid).exists():
            raise FormulaError(f"Missing reference: [{cid}] is not registered.")
        else:
            all_deps.append(f"[{cid}]")

    # Also walk RANGE_REF and RANGE_CID nodes for dependency graph
    def _walk_rng(n: Any):
        if not isinstance(n, tuple):
            return
        if n[0] == "RANGE_REF":
            for c in _expand_coord_range(n[1], n[2]):
                if c not in all_deps:
                    all_deps.append(c)
        elif n[0] == "RANGE_CID":
            for item in _expand_cid_range(n[1], n[2], cid_to_coord):
                if item not in all_deps:
                    all_deps.append(item)
        else:
            for ch in n[1:]:
                if isinstance(ch, list):
                    for s in ch:
                        _walk_rng(s)
                elif isinstance(ch, tuple):
                    _walk_rng(ch)

    _walk_rng(ast)
    return all_deps


@lru_cache(maxsize=1)
def _get_cached_tput_formulas() -> tuple[dict[str, TPutFormula], dict[str, tuple], dict[str, list[str]], dict[str, list[str]], dict[str, str]]:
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
            all_deps = _extract_deps(ast, c_refs, cid_refs, cid_to_coord, {})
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
                all_deps = _extract_deps(ast, c_refs, cid_refs, cid_to_coord, ext_vals)
                ast_map[ov_coord] = ast
                upstream[ov_coord] = all_deps
                for r in all_deps:
                    if ov_coord not in downstream[r]:
                        downstream[r].append(ov_coord)
            except FormulaError as exc:
                errors[ov_coord] = str(exc)
                ast_map.pop(ov_coord, None)
                upstream[ov_coord] = []

    memo: dict[str, Any] = {}
    visiting: set[str] = set()

    def _lookup_coord(coord: str) -> Any:
        if coord in memo:
            return memo[coord]
        if coord in visiting:
            raise FormulaError(f"Circular dependency involving {coord}")
        if coord in ast_map:
            visiting.add(coord)
            try:
                val = _eval_ast(ast_map[coord], _lookup_coord, _lookup_cid, cid_to_coord)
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
        if cid in base_cells:
            return base_cells[cid]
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
                    if ext_vals.get(cid) is None and base_cells.get(cid) is None:
                        miss.append(r)
                else:
                    v = memo.get(r) if r in expr_map else base_cells.get(r)
                    if v is None or v == "":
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
        GovernanceAuditLog.objects.create(
            event_type="FORMULA_EDIT",
            target_id=fm.formula_id,
            cell_id=fm.excel_cell,
            old_value=old_expr,
            new_value=new_expr,
            formula_version=fm.formula_version,
            actor=user,
        )
        ReportingTable.objects.filter(table_id="TPUT_MAIN").update(
            data_version=models_f_bump()
        )

    _get_cached_tput_formulas.cache_clear()
    return {
        "saved": True,
        "formula_id": fm.formula_id,
        "new_version": fm.formula_version,
        "new_expression": fm.formula_expression,
    }


def models_f_bump():
    from django.db.models import F
    return F("data_version") + 1
