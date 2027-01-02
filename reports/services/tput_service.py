"""T'puts data & MySQL formula evaluation service for T'puts!A2:O21."""

from datetime import date, datetime, time, timedelta
from functools import lru_cache
import json
from pathlib import Path
from typing import Any

import openpyxl

from database.mysql_read_service import fetch_all
from reports.models import TPutManualEdit

WORKBOOK_PATH = Path(__file__).resolve().parent.parent.parent / "Energy and Loss report Master 2026.xlsm"
_CACHE_PATH = Path(__file__).resolve().parent / "tput_workbook_cache.json"

EDITABLE_COL_LETTERS = {"K", "M"}  # Only Design Capacity (K) and Density (M)
PROTECTED_COL_LETTERS = {"A", "B", "C", "D", "E", "F", "G", "I", "J", "N"}
FORMULA_COL_LETTERS = {"H", "L", "O"}


@lru_cache(maxsize=1)
def _load_tput_workbook_spec() -> dict[str, Any]:
<<<<<<< HEAD
    """Load T'puts!A2:O21 from fast JSON cache (auto-refreshed if .xlsm changes)."""
    if _CACHE_PATH.exists() and (not WORKBOOK_PATH.exists() or _CACHE_PATH.stat().st_mtime >= WORKBOOK_PATH.stat().st_mtime):
        with _CACHE_PATH.open("r", encoding="utf-8") as f:
            return json.load(f)
=======
    """Load T'puts!A2:O21 from fast JSON cache (auto-refreshed if .xlsm exists and is newer)."""
    if _CACHE_PATH.exists():
        if not WORKBOOK_PATH.exists() or _CACHE_PATH.stat().st_mtime >= WORKBOOK_PATH.stat().st_mtime:
            with _CACHE_PATH.open("r", encoding="utf-8") as f:
                return json.load(f)
>>>>>>> upstream/main

    wb_v = openpyxl.load_workbook(WORKBOOK_PATH, data_only=True, read_only=True)
    wb_f = openpyxl.load_workbook(WORKBOOK_PATH, data_only=False, read_only=True)
    ws_v = wb_v["T'puts"]
    ws_f = wb_f["T'puts"]

    headers = [str(ws_v.cell(2, c).value or "").strip().replace("\n", " ") for c in range(1, 16)]
    headers = [" ".join(h.split()) for h in headers]

    rows = []
    for r_idx in range(3, 22):  # 19 process rows: R03..R21
        vals = [ws_v.cell(r_idx, c).value for c in range(1, 16)]
        forms = [ws_f.cell(r_idx, c).value for c in range(1, 16)]
        rows.append({"row_index": r_idx, "values": vals, "formulas": forms})

    wb_v.close()
    wb_f.close()
    spec = {"headers": headers, "rows": rows}
    with _CACHE_PATH.open("w", encoding="utf-8") as f:
        json.dump(spec, f)
    return spec


def _parse_tag_expression(expr: Any) -> tuple[list[str], float]:
    """Parse 'TAG1+TAG2' or 'TAG1*1.20' into (tag_list, multiplier)."""
    if not expr or not isinstance(expr, str):
        return [], 1.0
    s = expr.strip()
    mult = 1.0
    if "*" in s:
        s, m_part = s.split("*", 1)
        try:
            mult = float(m_part.strip())
        except ValueError:
            mult = 1.0
    tags = [t.strip() for t in s.split("+") if t.strip()]
    return tags, mult


def fetch_phd_window_averages(report_date: date, tag_names: list[str]) -> dict[str, dict[str, Any]]:
    """Query MySQL tag_master + tag_readings over [report_date - 1 07:00, report_date 07:00)."""
    clean_tags = sorted({t for t in tag_names if t})
    if not clean_tags:
        return {}

    ph = ", ".join(["%s"] * len(clean_tags))
    tm_rows = fetch_all(
        f"SELECT tag_id, tag_name FROM tag_master WHERE tag_name IN ({ph})",
        clean_tags,
    )
    by_lower_tm = {r["tag_name"].lower(): r for r in tm_rows}
    tag_ids = [int(r["tag_id"]) for r in tm_rows]

    stats_by_id: dict[int, dict[str, Any]] = {}
    if tag_ids:
        win_start = datetime.combine(report_date - timedelta(days=1), time(7, 0, 0))
        win_end = datetime.combine(report_date, time(7, 0, 0))
        id_ph = ", ".join(["%s"] * len(tag_ids))
        tr_rows = fetch_all(
            f"""
            SELECT tag_id, COUNT(reading_id) AS samples, AVG(tag_value) AS avg_val, MAX(reading_timestamp) AS last_ts
            FROM tag_readings
            WHERE tag_id IN ({id_ph})
              AND reading_timestamp >= %s
              AND reading_timestamp < %s
              AND tag_value IS NOT NULL
            GROUP BY tag_id
            """,
            [*tag_ids, win_start, win_end],
        )
        for r in tr_rows:
            stats_by_id[int(r["tag_id"])] = r

    out: dict[str, dict[str, Any]] = {}
    for t in clean_tags:
        tm = by_lower_tm.get(t.lower())
        if not tm:
            out[t] = {"tag_id": None, "samples": 0, "avg": None, "status": "TAG_NOT_IN_MASTER"}
            continue
        tid = int(tm["tag_id"])
        st = stats_by_id.get(tid)
        if not st or st["avg_val"] is None:
            out[t] = {"tag_id": tid, "samples": 0, "avg": None, "last_ts": None, "status": "NO_READINGS_IN_WINDOW"}
            continue
        out[t] = {
            "tag_id": tid,
            "samples": int(st["samples"]),
            "avg": float(st["avg_val"]),
            "last_ts": st["last_ts"].strftime("%Y-%m-%d %H:%M:%S") if st.get("last_ts") else None,
            "status": "OK",
        }
    return out


def _fmt_val(val: Any) -> str:
    if val is None or val == "":
        return ""
    if isinstance(val, float):
        return f"{val:,.4f}".rstrip("0").rstrip(".") if abs(val) < 1000 else f"{val:,.2f}"
    return str(val)


def build_tput_base_cells(report_date: date) -> tuple[dict[str, Any], dict[int, float | None], dict[int, str], dict[tuple[int, str], Any]]:
    """Assemble base cell values ('G3', 'K3', 'M3', ...) from MySQL PHD + TPutManualEdit + workbook."""
    spec = _load_tput_workbook_spec()
    col_letters = [chr(ord("A") + i) for i in range(15)]

    all_tags: list[str] = []
    for r in spec["rows"]:
        tags, _ = _parse_tag_expression(r["values"][4])
        all_tags.extend(tags)
    phd_stats = fetch_phd_window_averages(report_date, all_tags)

    edits_qs = TPutManualEdit.objects.filter(report_date=report_date)
    edits_map = {(e.row_index, e.column_letter): e for e in edits_qs}

    base_cells: dict[str, Any] = {}
    phd_by_row: dict[int, float | None] = {}
    phd_issue_by_row: dict[int, str] = {}

    for r in spec["rows"]:
        r_idx = r["row_index"]
        tags, mult = _parse_tag_expression(r["values"][4])
        phd_val = None
        if not tags:
            phd_issue_by_row[r_idx] = "No PHD tag defined in workbook"
        else:
            comp_vals = []
            missing_t = []
            for t in tags:
                st = phd_stats.get(t, {})
                if st.get("avg") is None:
                    missing_t.append(f"{t} ({st.get('status', 'MISSING')})")
                else:
                    comp_vals.append(st["avg"])
            if missing_t:
                phd_issue_by_row[r_idx] = "Missing PHD: " + ", ".join(missing_t)
            else:
                phd_val = sum(comp_vals) * mult
        phd_by_row[r_idx] = phd_val

        for c_i, col_l in enumerate(col_letters):
            coord = f"{col_l}{r_idx}"
            if col_l == "G":
                base_cells[coord] = phd_val
            elif (col_l in EDITABLE_COL_LETTERS or coord == "L21") and (r_idx, col_l) in edits_map:
                e = edits_map[(r_idx, col_l)]
                base_cells[coord] = e.numeric_value if e.numeric_value is not None else e.value_text
            else:
                base_cells[coord] = r["values"][c_i]

    return base_cells, phd_by_row, phd_issue_by_row, edits_map


def get_tput_table_data(report_date: date) -> dict[str, Any]:
    """Build complete T'puts!A2:O21 table combining Excel, MySQL PHD, TPutManualEdit, TPutFormula & CellRegistry."""
    from reports.services.cell_registry_service import get_tput_registry_maps
    from reports.services.tput_formula_engine import evaluate_tput_graph

    spec = _load_tput_workbook_spec()
    headers = spec["headers"]
    col_letters = [chr(ord("A") + i) for i in range(15)]

    reg_by_coord, _, _ = get_tput_registry_maps()
    base_cells, phd_by_row, phd_issue_by_row, edits_map = build_tput_base_cells(report_date)
    eval_res = evaluate_tput_graph(base_cells)

    rows_out = []
    anomalies = []
    cell_meta_map: dict[str, dict[str, Any]] = {}

    for r in spec["rows"]:
        r_idx = r["row_index"]
        proc_name = str(r["values"][0] or "").strip()
        if r_idx in phd_issue_by_row:
            anomalies.append(f"Row {r_idx} ({proc_name}): {phd_issue_by_row[r_idx]}")

        cells = []
        for c_i, col_l in enumerate(col_letters):
            coord = f"{col_l}{r_idx}"
            raw_v = r["values"][c_i]
            raw_f = r["formulas"][c_i]
            reg = reg_by_coord.get(coord)
            fm = eval_res["formulas"].get(coord)
            is_formula = bool(reg.is_formula_allowed) if reg else (fm is not None)
            is_phd = (reg.cell_type == "PHD") if reg else (col_l == "G" and bool(r["values"][4]))
            editable = bool(reg.is_editable) if reg else (col_l in EDITABLE_COL_LETTERS and raw_v != "-")

            if col_l == "M" and isinstance(raw_v, str) and raw_v not in ("-", ""):
                try:
                    float(raw_v)
                except ValueError:
                    if (r_idx, col_l) not in edits_map:
                        anomalies.append(f"Row {r_idx} ({proc_name}) {coord}: Non-numeric Excel Density '{raw_v}'")

            edit_rec = edits_map.get((r_idx, col_l)) if editable else None
            modified = False
            calc_status = "OK"
            if is_phd:
                disp = _fmt_val(phd_by_row.get(r_idx))
            elif fm is not None:
                calc_v = eval_res["values"].get(coord)
                disp = _fmt_val(calc_v)
                if coord in eval_res["errors"]:
                    calc_status = f"Error: {eval_res['errors'][coord]}"
                    anomalies.append(f"Row {r_idx} ({proc_name}) {coord}: {calc_status}")
                elif calc_v is None:
                    miss = eval_res["missing_inputs"].get(coord, [])
                    calc_status = f"Unavailable (missing: {', '.join(miss)})" if miss else "Unavailable"
            elif is_formula:
                disp = ""
                calc_status = "No formula in MySQL"
            elif edit_rec is not None:
                disp = edit_rec.value_text
                modified = True
            else:
                disp = "" if raw_v is None else _fmt_val(raw_v)

            is_num = col_l in {"G", "H", "K", "L", "M", "O"}
            reg = reg_by_coord.get(coord)
            meta = {
                "cell_id": reg.cell_id if reg else f"TPUT_R{r_idx:02d}_{col_l}",
                "sheet_name": reg.sheet_name if reg else "T'puts",
                "table_name": reg.table_name if reg else "Unit-Wise Throughput & Capacity",
                "row_name": reg.row_name if reg else proc_name,
                "column_name": reg.column_name if reg else headers[c_i],
                "cell_type": reg.cell_type if reg else ("FORMULA" if is_formula else ("PHD" if is_phd else ("MANUAL" if editable else "PROTECTED"))),
                "data_source": reg.data_source if reg else "Workbook Master",
                "is_editable": reg.is_editable if reg else editable,
                "is_formula_allowed": reg.is_formula_allowed if reg else is_formula,
                "is_protected": reg.is_protected if reg else (not editable and not is_formula),
                "formula_id": fm.formula_id if fm else "",
                "excel_cell": coord,
                "field_label": headers[c_i],
                "process_name": proc_name,
                "current_value": disp if disp != "" else "(Blank / Unavailable)",
                "original_excel_formula": fm.original_excel_formula if fm else "",
                "formula_expression": fm.formula_expression if fm else "",
                "formula_version": fm.formula_version if fm else 0,
                "referenced_inputs": ", ".join(eval_res["upstream"].get(coord, [])) or "None",
                "calc_status": calc_status,
            }
            cell_meta_map[f"R{r_idx:02d}_{col_l}"] = meta
            cells.append({
                "row_index": r_idx,
                "col_letter": col_l,
                "col_name": headers[c_i],
                "cell_key": f"R{r_idx:02d}_{col_l}",
                "display": disp,
                "is_numeric": is_num,
                "is_phd": is_phd,
                "is_formula": is_formula,
                "editable": editable,
                "modified": modified,
            })
        rows_out.append({"row_index": r_idx, "process_name": proc_name, "cells": cells})

    return {
        "headers": headers,
        "rows": rows_out,
        "anomalies": anomalies,
        "cell_meta_map": cell_meta_map,
        "window_label": f"{(report_date - timedelta(days=1)).isoformat()} 07:00:00 to {report_date.isoformat()} 07:00:00",
    }
