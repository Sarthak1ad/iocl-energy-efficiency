"""Read-only reference extractor for Energy and Loss report Master 2026.xlsm."""

from functools import lru_cache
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
