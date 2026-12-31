"""Unified Tier 1-4 table builder for both User (read-only) and Admin (inline editable).

Preserves all original workbook sheets and tables across Tiers 1-4, strips all
Excel-vs-Python comparison columns, and enforces server-side editable cell rules.
"""

from datetime import date
from functools import lru_cache
from typing import Any

from backend.calculations.fuel_flare_tags_service import compute_fuel_and_flare_tags
from backend.calculations.tier1_phd_explorer_service import TIER1_SHEETS, compute_tier1_sheet
from backend.calculations.tier2_intermediate_service import TIER2_SHEETS, compute_tier2_sheet
from backend.calculations.tier3_daily_el_service import TIER3_INVENTORY, compute_tier3_daily_el
from backend.calculations.tier4_final_reports_service import compute_all_tier4_reports
from reports.models import AdminCellOverride

# Columns used only for internal Excel-vs-Python verification — excluded from UI
_COMPARISON_COLS = {
    "Excel",
    "Excel Actual",
    "Excel Actual (O)",
    "Excel Avg",
    "Excel Value",
    "Excel Power",
    "Excel Corr",
    "Excel Potential",
    "Excel Eff Steam (%)",
    "Excel Final %",
    "Excel Pure (Kg/hr)",
    "Excel (Kg/hr)",
    "Excel Curr",
    "Diff",
    "Diff (Corr TPH)",
    "Diff (MW)",
    "Diff (Eff Steam)",
    "Validation",
    "validation",
}

TIER4_SHEETS = [
    "Daily EII",
    "Cumm MBNEII",
    "RHQ ENCON DOR",
    "GR ENCON DOR",
    "TPS DOR",
    "Day Wise T'put, MBN, FL, EII",
]

# Explicit whitelist of permitted manual-input cells editable inline by ADMIN.
# Format: (table_id, row_key_col, row_key_val, target_col) -> (cell_key, label, min_val, max_val)
EDITABLE_CELL_SPECS: dict[tuple[str, str, str, str], tuple[str, str, float, float]] = {
    # Tier 2 Summary T01
    ("T01", "Boiler", "Boilers 3", "TPS DOR (MT)"): ("T01:B3:TPS_DOR", "Boiler 3 TPS DOR (MT)", 0.0, 2000.0),
    ("T01", "Boiler", "Boilers 4", "TPS DOR (MT)"): ("T01:B4:TPS_DOR", "Boiler 4 TPS DOR (MT)", 0.0, 2000.0),
    ("T01", "Boiler", "Boilers 5", "TPS DOR (MT)"): ("T01:B5:TPS_DOR", "Boiler 5 TPS DOR (MT)", 0.0, 2000.0),
    ("T01", "Boiler", "Boilers 6", "TPS DOR (MT)"): ("T01:B6:TPS_DOR", "Boiler 6 TPS DOR (MT)", 0.0, 2000.0),
    ("T01", "Boiler", "Boiler 7", "TPS DOR (MT)"): ("T01:B7:TPS_DOR", "Boiler 7 TPS DOR (MT)", 0.0, 2000.0),
    # Tier 2 Daily Steam Balance T06
    ("T06", "Unit", "BOILER 3*", "Gen HPS"): ("T06:B3:GEN_HPS", "Boiler 3* Gen HPS (MT/h)", 0.0, 100.0),
    ("T06", "Unit", "BOILER 4*", "Gen HPS"): ("T06:B4:GEN_HPS", "Boiler 4* Gen HPS (MT/h)", 0.0, 100.0),
    ("T06", "Unit", "LP Ex-MP Condensate Vessel", "Gen LPS"): ("T06:LP_VESSEL:GEN_LPS", "LP Ex-MP Condensate Vessel (MT/h)", 0.0, 50.0),
    ("T06", "Unit", "ETP", "Con MPS"): ("T06:ETP:CON_MPS", "ETP MPS Consumption (MT/h)", 0.0, 50.0),
    ("T06", "Unit", "Steam Tracing", "Con MPS"): ("T06:TRACING:CON_MPS", "Steam Tracing MPS (MT/h)", 0.0, 50.0),
    # Tier 2 Flare T15
    ("T15", "Parameter", "FO Cost (Manual)", "Value"): ("T15:FO_COST", "Flare FO Cost (Rs/MT)", 0.0, 500000.0),
    # Tier 2 CRS T24
    ("T24", "Parameter", "Process condensate to DM Plant", "Curr Day"): ("T24:DM_COND", "Process Condensate to DM Plant (MT/h)", 0.0, 100.0),
    # Tier 3 Daily E&L Report
    ("D3-03", "Fuel Type", "Coke Indmax", "Actual (O)"): ("D3-03:COKE_INDMAX", "Indmax Coke (MT, O11)", 0.0, 200.0),
    ("D3-09", "Parameter", "132 KV grid power", "Average"): ("D3-09:GRID_MWH", "132 KV Grid Import (MWh/day, I46)", 0.0, 1000.0),
    ("D3-12", "Parameter", "Slop stock", "Value"): ("D3-12:SLOP_STOCK", "Slop Stock (MT)", 0.0, 50000.0),
    ("D3-12", "Parameter", "Slop generated ex DCU", "Value"): ("D3-12:SLOP_GEN", "Slop Generated ex DCU (MTPD)", 0.0, 1000.0),
    ("D3-12", "Parameter", "Slop processed", "Value"): ("D3-12:SLOP_PROC", "Slop Processed (MTPD)", 0.0, 1000.0),
    # Tier 4 Daily EII
    ("T4-EII-PWR", "Consumption", "TPS Auxilliaries", "Cons MW"): ("T4:TPS_AUX_MW", "TPS Auxiliaries Power (MW)", 0.0, 20.0),
    ("T4-EII-PWR", "Consumption", "NRO", "Cons MW"): ("T4:NRO_MW", "NRO Power (MW)", 0.0, 20.0),
}

# Reverse lookup for server-side validation on POST
EDITABLE_BY_KEY: dict[str, tuple[str, float, float]] = {
    v[0]: (v[1], v[2], v[3]) for v in EDITABLE_CELL_SPECS.values()
}


def _fmt_cell(val: Any) -> str:
    if val is None:
        return "—"
    if isinstance(val, float):
        return f"{val:,.4f}".rstrip("0").rstrip(".") if abs(val) < 1000 else f"{val:,.2f}"
    return str(val)


def _load_overrides(report_date: date) -> dict[str, AdminCellOverride]:
    return {
        ov.cell_key: ov
        for ov in AdminCellOverride.objects.filter(report_date=report_date).select_related("updated_by")
    }


def _format_table(
    table_id: str,
    title: str,
    excel_range: str,
    rows: list[dict[str, Any]],
    overrides: dict[str, AdminCellOverride],
    key_col: str | None = None,
) -> dict[str, Any]:
    if not rows:
        return {"id": table_id, "title": title, "range": excel_range, "columns": [], "rows": []}

    columns = [c for c in rows[0].keys() if c not in _COMPARISON_COLS]
    if key_col is None and columns:
        key_col = columns[0]

    formatted_rows = []
    for r in rows:
        row_key_val = str(r.get(key_col, "")).strip() if key_col else ""
        cells = []
        for col in columns:
            raw_val = r.get(col)
            spec = EDITABLE_CELL_SPECS.get((table_id, str(key_col), row_key_val, col))
            if spec:
                cell_key, label, min_v, max_v = spec
                ov = overrides.get(cell_key)
                effective_val = ov.value if ov else raw_val
                # For D3-09 Grid Average, store/edit MWh/day (I46) when override exists or show MWh note
                if cell_key == "D3-09:GRID_MWH" and not ov and isinstance(raw_val, (int, float)):
                    input_val = round(float(raw_val) * 24.0, 2)
                else:
                    input_val = effective_val
                cells.append({
                    "display": _fmt_cell(effective_val / 24.0 if (cell_key == "D3-09:GRID_MWH" and ov) else effective_val),
                    "input_val": "" if input_val is None else input_val,
                    "editable": True,
                    "cell_key": cell_key,
                    "label": label,
                    "min_val": min_v,
                    "max_val": max_v,
                    "modified": ov is not None,
                    "modified_info": f"Edited by {ov.updated_by.username} at {ov.updated_at:%Y-%m-%d %H:%M}" if ov else "",
                })
            else:
                cells.append({
                    "display": _fmt_cell(raw_val),
                    "editable": False,
                    "modified": False,
                })
        formatted_rows.append(cells)

    return {
        "id": table_id,
        "title": title,
        "range": excel_range,
        "columns": columns,
        "rows": formatted_rows,
    }


@lru_cache(maxsize=16)
def _cached_tier1(sheet_name: str, report_date: date) -> dict[str, Any]:
    if sheet_name == "Fuel and Flare tags ":
        return compute_fuel_and_flare_tags(report_date)
    return compute_tier1_sheet(sheet_name, report_date)


@lru_cache(maxsize=16)
def _cached_tier2(sheet_name: str, report_date: date) -> dict[str, Any]:
    return compute_tier2_sheet(sheet_name, report_date)


@lru_cache(maxsize=8)
def _cached_tier3_and_tier4(report_date: date, manual_grid_mwh: float) -> tuple[dict[str, Any], dict[str, Any]]:
    t3 = compute_tier3_daily_el(report_date, manual_grid_mwh=manual_grid_mwh)
    t4 = compute_all_tier4_reports(report_date, manual_grid_mwh=manual_grid_mwh)
    return t3, t4


def build_tier_context(tier_num: int, report_date: date, sheet_param: str | None = None) -> dict[str, Any]:
    """Build identical table structures for both User (read-only) and Admin (inline editable)."""
    overrides = _load_overrides(report_date)
    grid_ov = overrides.get("D3-09:GRID_MWH")
    manual_grid_mwh = grid_ov.value if grid_ov else 237.4

    if tier_num == 1:
        sheets = list(TIER1_SHEETS)
        active = sheet_param if sheet_param in sheets else sheets[0]
        data = _cached_tier1(active, report_date)
        tables = []
        if active == "Fuel and Flare tags ":
            tables.append(_format_table("T1-FFT-MAT", "Unit Fuel Matrix (TPD / TPH)", "Fuel and Flare tags !B56:J63", data.get("unit_matrix", []), overrides, key_col="unit"))
            col_rows = [{"Excel Col": k, **v} for k, v in data.get("by_col", {}).items()]
            tables.append(_format_table("T1-FFT-COLS", "PHD Tag & Expression Aggregates (07:00–07:00)", "Fuel and Flare tags !C50:AY51", col_rows, overrides, key_col="Excel Col"))
        else:
            tables.append(_format_table(f"T1-{active.strip()}", f"{active.strip()} — PHD Tag Data", data.get("excel_interval", "07:00–07:00"), data.get("rows", []), overrides, key_col="excel_cell"))
        return {"tier": 1, "tier_title": "Tier 1 – PHD Tag Data", "sheets": sheets, "active_sheet": active, "tables": tables}

    if tier_num == 2:
        sheets = list(TIER2_SHEETS)
        active = sheet_param if sheet_param in sheets else sheets[0]
        data = _cached_tier2(active, report_date)
        tables = []
        for tbl in data.get("tables", []):
            tid = tbl["table_id"]
            rng = f"{tbl['sheet']}!{tbl['range']}"
            if tid in ("T14", "T18"):
                sum_rows = tbl.get("summary") or tbl.get("summary_rows") or []
                tables.append(_format_table(tid, tbl["title"], rng, sum_rows, overrides))
                hr_rows = tbl.get("hourly_rows", [])
                if hr_rows:
                    tables.append(_format_table(f"{tid}-HR", f"{tbl['title']} — Hourly Series", rng, hr_rows, overrides))
            else:
                tables.append(_format_table(tid, tbl["title"], rng, tbl.get("rows", []), overrides))
                if tid == "T13" and tbl.get("label_stubs"):
                    tables.append(_format_table("T13-STUBS", "Label-Only Stubs (No Formulas in Workbook)", "Fuel Analysis!C48:C55", tbl["label_stubs"], overrides))
        return {"tier": 2, "tier_title": "Tier 2 – Intermediate Calculations (25 Tables)", "sheets": sheets, "active_sheet": active, "tables": tables}

    if tier_num == 3:
        sheets = ["Daily E&L report"]
        active = "Daily E&L report"
        t3, _ = _cached_tier3_and_tier4(report_date, manual_grid_mwh)
        sections = t3["sections"]
        tables = [
            _format_table(sec_id, title, f"Daily E&L report!{rng}", sections[sec_id]["rows"], overrides)
            for sec_id, rng, title in TIER3_INVENTORY
        ]
        return {"tier": 3, "tier_title": "Tier 3 – Daily E&L Report (20 Sections)", "sheets": sheets, "active_sheet": active, "tables": tables}

    # Tier 4
    sheets = list(TIER4_SHEETS)
    active = sheet_param if sheet_param in sheets else sheets[0]
    _, t4 = _cached_tier3_and_tier4(report_date, manual_grid_mwh)
    d = t4[active]
    tables = []
    if active == "Daily EII":
        tables.append(_format_table("T4-EII-SUM", "Daily EII Summary", "Daily EII!G2:H4, G38:G41", d["summary"], overrides))
        tables.append(_format_table("T4-EII-UNITS", "Process Unit Standard Energy", "Daily EII!B6:AO26", d["units"], overrides))
        tables.append(_format_table("T4-EII-FUEL", "Fuel Break-up & Thermal Energy", "Daily EII!E28:H34", d["fuel"], overrides))
        tables.append(_format_table("T4-EII-PWR", "Power Generation & Consumption", "Daily EII!J28:M35", d["power"], overrides, key_col="Consumption"))
    elif active == "Cumm MBNEII":
        tables.append(_format_table("T4-CUMM-SUM", "Cumulative MBN / EII / F&L%", "Cumm MBNEII!K3:L12", d["summary"], overrides))
        tables.append(_format_table("T4-CUMM-LOG", "Month-to-Date Daily Log", "Cumm MBNEII!B3:I38", d["daily_log"], overrides))
    elif active == "RHQ ENCON DOR":
        tables.append(_format_table("T4-RHQ-KPI", "ENCON Parameters", "RHQ ENCON DOR!B18:D22", d["encon_kpis"], overrides))
        tables.append(_format_table("T4-RHQ-FURN", "Furnace Performance", "RHQ ENCON DOR!B4:O16", d["furnace_performance"], overrides))
        tables.append(_format_table("T4-RHQ-FLARE", "Flare Loss", "RHQ ENCON DOR!B24:F28", d["flare_loss"], overrides))
        tables.append(_format_table("T4-RHQ-DUAL", "Dual-Firing Oil & Gas Consumption", "RHQ ENCON DOR!B30:H43", d["dual_firing"], overrides))
        tables.append(_format_table("T4-RHQ-H2", "H2 Balance - GR", "RHQ ENCON DOR!B90:F99", d["h2_balance"], overrides))
        tables.append(_format_table("T4-RHQ-STM", "Daily Steam Balance", "RHQ ENCON DOR!B101:H132", d["steam_balance"], overrides))
        tables.append(_format_table("T4-RHQ-WHB", "Waste Heat Boilers", "RHQ ENCON DOR!B134:F140", d["whb"], overrides))
        tables.append(_format_table("T4-RHQ-PWR", "Power Balance", "RHQ ENCON DOR!B142:E148", d["power_balance"], overrides))
    elif active == "GR ENCON DOR":
        tables.append(_format_table("T4-GR-KPI", "ENCON Parameters", "GR ENCON DOR!B19:D23", d["encon_kpis"], overrides))
        tables.append(_format_table("T4-GR-FURN", "Furnace Performance", "GR ENCON DOR!B4:P17", d["furnace_performance"], overrides))
        tables.append(_format_table("T4-GR-FUEL", "Fuel Break-up", "GR ENCON DOR!B25:C30", d["fuel_breakup"], overrides))
        tables.append(_format_table("T4-GR-PWR", "Power Break", "GR ENCON DOR!B32:E38", d["power_break"], overrides))
        tables.append(_format_table("T4-GR-FLARE", "Flare Loss", "GR ENCON DOR!B41:D45", d["flare_loss"], overrides))
        tables.append(_format_table("T4-GR-DUAL", "Dual-Firing Oil & Gas Consumption", "GR ENCON DOR!B47:D63", d["dual_firing"], overrides))
        tables.append(_format_table("T4-GR-H2", "H2 Balance - GR", "GR ENCON DOR!B103:F112", d["h2_balance"], overrides))
        tables.append(_format_table("T4-GR-STM", "Daily Steam Balance", "GR ENCON DOR!B114:H145", d["steam_balance"], overrides))
        tables.append(_format_table("T4-GR-COND", "Condensate Balance", "GR ENCON DOR!B161:D172", d["condensate_balance"], overrides))
        tables.append(_format_table("T4-GR-AIR", "Compressed Air Balance", "GR ENCON DOR!B178:D183", d["air_balance"], overrides))
        tables.append(_format_table("T4-GR-IAIR", "Instrument Air Balance", "GR ENCON DOR!B185:D199", d["instrument_air_balance"], overrides))
    elif active == "TPS DOR":
        tables.append(_format_table("T4-TPS-BLR", "TPS Boilers", "TPS DOR!B2:J10", d["boilers"], overrides))
        tables.append(_format_table("T4-TPS-PWR", "TPS STGs & Grid Power", "TPS DOR!B11:L19", d["power"], overrides))
    else:  # Day Wise T'put, MBN, FL, EII
        tables.append(_format_table("T4-DAYWISE", "Day Wise T'put, MBN, FL, EII", "Day Wise T'put, MBN, FL, EII!B3:J7", d["rows"], overrides))

    return {"tier": 4, "tier_title": "Tier 4 – Final Reports (6 Reports)", "sheets": sheets, "active_sheet": active, "tables": tables}
