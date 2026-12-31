"""Read-only reference extractor for Energy and Loss report Master 2026.xlsm."""

from functools import lru_cache
import os
import openpyxl

from config.db_config import get_workbook_path


@lru_cache(maxsize=1)
def load_daily_el_excel_snapshot() -> dict:
    """Load cached values and formulas from 'Daily E&L report' (2026-12-07) read-only."""
    wb_path = get_workbook_path()
    if not wb_path.exists():
        return {"available": False, "cells": {}, "formulas": {}}

    wb_v = openpyxl.load_workbook(wb_path, read_only=True, data_only=True)
    wb_f = openpyxl.load_workbook(wb_path, read_only=True, data_only=False)

    cells = {}
    formulas = {}
    ws_v = wb_v["Daily E&L report"]
    ws_f = wb_f["Daily E&L report"]
    for ri, (rv, rf) in enumerate(zip(ws_v.iter_rows(values_only=True), ws_f.iter_rows(values_only=True)), 1):
        for ci, (cv, cf) in enumerate(zip(rv[:20], rf[:20]), 1):
            coord = f"{openpyxl.utils.get_column_letter(ci)}{ri}"
            if cv is not None:
                cells[coord] = cv
            if cf is not None:
                formulas[coord] = cf

    # Also grab Fuel and Flare tags summary cells (rows 56..63) for upstream comparison
    ff_cells = {}
    ws_ff = wb_v["Fuel and Flare tags "]
    for ri, rv in enumerate(ws_ff.iter_rows(values_only=True), 1):
        if 55 <= ri <= 64:
            for ci, cv in enumerate(rv[:12], 1):
                if cv is not None:
                    ff_cells[f"{openpyxl.utils.get_column_letter(ci)}{ri}"] = cv

    wb_v.close()
    wb_f.close()
    return {
        "available": True,
        "report_date": str(cells.get("E2", "2026-12-07"))[:10],
        "cells": cells,
        "formulas": formulas,
        "fuel_flare_summary": ff_cells,
    }


@lru_cache(maxsize=1)
def load_fuel_flare_excel_snapshot() -> dict:
    """Load cached values and formulas from 'Fuel and Flare tags ' (2026-12-07) read-only."""
    if os.getenv("IOCL_SKIP_EXCEL_SNAPSHOT") == "1":
        return {"available": False, "cells": {}, "formulas": {}}
    wb_path = get_workbook_path()
    if not wb_path.exists():
        return {"available": False, "cells": {}, "formulas": {}}

    wb_v = openpyxl.load_workbook(wb_path, read_only=True, data_only=True)
    wb_f = openpyxl.load_workbook(wb_path, read_only=True, data_only=False)
    ws_v = wb_v["Fuel and Flare tags "]
    ws_f = wb_f["Fuel and Flare tags "]

    cells = {}
    formulas = {}
    target_rows = set(range(1, 28)) | set(range(50, 64))
    for ri, (rv, rf) in enumerate(zip(ws_v.iter_rows(values_only=True), ws_f.iter_rows(values_only=True)), 1):
        if ri not in target_rows:
            continue
        for ci, (cv, cf) in enumerate(zip(rv, rf), 1):
            coord = f"{openpyxl.utils.get_column_letter(ci)}{ri}"
            if cv is not None:
                cells[coord] = cv
            if cf is not None:
                formulas[coord] = cf

    wb_v.close()
    wb_f.close()
    return {
        "available": True,
        "report_date": "2026-12-07",
        "cells": cells,
        "formulas": formulas,
    }


@lru_cache(maxsize=64)
def load_sheet_cells_snapshot(sheet_name: str, coords: tuple[str, ...]) -> dict[str, Any]:
    """Read-only cached lookup of specific cell values from any worksheet."""
    if os.getenv("IOCL_SKIP_EXCEL_SNAPSHOT") == "1":
        return {}
    wb_path = get_workbook_path()
    if not wb_path.exists():
        return {}
    wb_v = openpyxl.load_workbook(wb_path, read_only=True, data_only=True)
    if sheet_name not in wb_v.sheetnames:
        wb_v.close()
        return {}
    ws = wb_v[sheet_name]
    target_rc = {}
    for c in coords:
        col_s = "".join(ch for ch in c if ch.isalpha())
        row_i = int("".join(ch for ch in c if ch.isdigit()))
        target_rc[(row_i, openpyxl.utils.column_index_from_string(col_s))] = c
    max_r = max((r for r, _ in target_rc), default=1)
    out = {}
    for ri, row in enumerate(ws.iter_rows(min_row=1, max_row=max_r, values_only=True), 1):
        for (tr, tc), coord in target_rc.items():
            if tr == ri and tc <= len(row):
                out[coord] = row[tc - 1]
    wb_v.close()
    return out
