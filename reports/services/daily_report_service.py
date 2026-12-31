"""Formats Daily E&L and Final Reports into clean Excel-like tables for Django templates.

Strips all Excel-vs-Python / Excel-vs-Original comparison columns so the user-facing
interface stays strictly operational while keeping backend tests intact.
"""

from datetime import date
from typing import Any

from reports.services.calculation_service import (
    get_daily_el_section_order,
    run_daily_el_calculations,
    run_final_reports_calculations,
)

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
    "Diff",
    "Validation",
}


def _fmt_cell(val: Any) -> str:
    if val is None:
        return "—"
    if isinstance(val, float):
        return f"{val:,.4f}".rstrip("0").rstrip(".") if abs(val) < 1000 else f"{val:,.2f}"
    return str(val)


def _to_excel_table(title: str, excel_range: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    if not rows:
        return {"title": title, "range": excel_range, "columns": [], "rows": []}
    columns = [c for c in rows[0].keys() if c not in _COMPARISON_COLS]
    formatted_rows = [[_fmt_cell(r.get(c)) for c in columns] for r in rows]
    return {
        "title": title,
        "range": excel_range,
        "columns": columns,
        "rows": formatted_rows,
    }


def build_daily_report_context(report_date: date, manual_grid_mwh: float | None = 237.4) -> dict[str, Any]:
    """Build clean Excel-like tables for 7 December 2026 without comparison columns."""
    t3 = run_daily_el_calculations(report_date, manual_grid_mwh=manual_grid_mwh)["sections"]
    t4 = run_final_reports_calculations(report_date, manual_grid_mwh=manual_grid_mwh)

    daily_el_tables = []
    for sec_id, rng, title in get_daily_el_section_order():
        sec = t3[sec_id]
        tbl = _to_excel_table(f"{sec_id} — {title}", f"Daily E&L report!{rng}", sec["rows"])
        tbl["id"] = sec_id
        daily_el_tables.append(tbl)

    # Extract top-level KPI cards from D3-02 (without Excel comparison)
    d3_02_map = {r["Parameter"]: r.get("Actual") for r in t3["D3-02"]["rows"]}
    kpi_cards = [
        {"label": "Crude Throughput", "value": _fmt_cell(d3_02_map.get("Crude T'put")), "uom": "MT"},
        {"label": "Total Fuel", "value": _fmt_cell(d3_02_map.get("Fuel")), "uom": "MT"},
        {"label": "Fuel & Loss", "value": _fmt_cell(d3_02_map.get("Fuel & loss")), "uom": "MT"},
        {"label": "Fuel & Loss %", "value": _fmt_cell(d3_02_map.get("Fuel & loss (% on crude)")), "uom": "% on crude"},
        {"label": "MBN", "value": _fmt_cell(d3_02_map.get("MBN")), "uom": "Index"},
        {"label": "EII", "value": _fmt_cell(d3_02_map.get("EII")), "uom": "Index"},
    ]

    final_report_tabs = [
        {
            "key": "daily_eii",
            "label": "Daily EII",
            "tables": [
                _to_excel_table("Daily EII Summary", "Daily EII!G2:H4", t4["Daily EII"]["summary"]),
                _to_excel_table("Process Unit Standard Energy", "Daily EII!B6:AO26", t4["Daily EII"]["units"]),
                _to_excel_table("Fuel Break-up & Thermal Energy", "Daily EII!E28:H34", t4["Daily EII"]["fuel"]),
                _to_excel_table("Power Generation & Consumption", "Daily EII!J28:M35", t4["Daily EII"]["power"]),
            ],
        },
        {
            "key": "cumm_mbneii",
            "label": "Cumm MBNEII",
            "tables": [
                _to_excel_table("Cumulative MBN / EII / F&L%", "Cumm MBNEII!K3:L12", t4["Cumm MBNEII"]["summary"]),
                _to_excel_table("Month-to-Date Daily Log", "Cumm MBNEII!B3:I38", t4["Cumm MBNEII"]["daily_log"]),
            ],
        },
        {
            "key": "rhq_encon",
            "label": "RHQ ENCON DOR",
            "tables": [
                _to_excel_table("ENCON Parameters", "RHQ ENCON DOR!B18:D22", t4["RHQ ENCON DOR"]["encon_kpis"]),
                _to_excel_table("Furnace Performance", "RHQ ENCON DOR!B4:O16", t4["RHQ ENCON DOR"]["furnace_performance"]),
                _to_excel_table("Dual-Firing Fuel Consumption", "RHQ ENCON DOR!B30:H43", t4["RHQ ENCON DOR"]["dual_firing"]),
                _to_excel_table("H2 Balance - GR", "RHQ ENCON DOR!B90:F99", t4["RHQ ENCON DOR"]["h2_balance"]),
            ],
        },
        {
            "key": "gr_encon",
            "label": "GR ENCON DOR",
            "tables": [
                _to_excel_table("ENCON Parameters", "GR ENCON DOR!B19:D23", t4["GR ENCON DOR"]["encon_kpis"]),
                _to_excel_table("Fuel Break-up", "GR ENCON DOR!B25:C30", t4["GR ENCON DOR"]["fuel_breakup"]),
                _to_excel_table("Power Break", "GR ENCON DOR!B32:E38", t4["GR ENCON DOR"]["power_break"]),
            ],
        },
        {
            "key": "tps_dor",
            "label": "TPS DOR",
            "tables": [
                _to_excel_table("TPS Boilers", "TPS DOR!B2:J10", t4["TPS DOR"]["boilers"]),
                _to_excel_table("TPS STGs & Grid Power", "TPS DOR!B11:L19", t4["TPS DOR"]["power"]),
            ],
        },
    ]

    return {
        "report_date": report_date,
        "kpi_cards": kpi_cards,
        "daily_el_tables": daily_el_tables,
        "final_report_tabs": final_report_tabs,
    }
