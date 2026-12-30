"""Tier 3 Calculation Engine — Daily E&L Report (all 20 sections D3-01 to D3-20).

Consumes verified Tier 1 (PHD Tag Data Explorer) and Tier 2 (Intermediate Calculations)
outputs without circular dependencies. Preserves NULL/None when readings are unavailable.
"""

from datetime import date
from typing import Any

from backend.calculations.fuel_flare_tags_service import compute_fuel_and_flare_tags
from backend.calculations.tier1_phd_explorer_service import compute_tier1_sheet
from backend.calculations.tier2_intermediate_service import compute_all_tier2
from backend.services.phd_data_service import get_tag_window_stats
from backend.services.workbook_reference_service import load_sheet_cells_snapshot

EXCEL_SNAPSHOT_DATE = date(2026, 12, 7)

TIER3_INVENTORY = [
    ("D3-01", "B2:E3", "Report Header & Reporting Date"),
    ("D3-02", "B4:G14", "Energy Parameters (Main KPI Table)"),
    ("D3-03", "L6:S13", "Breakup of Fuel & SRFT"),
    ("D3-04", "L15:O23", "MBN / EII Calculation Block"),
    ("D3-05", "B18:F26", "Flare Loss & FGRS Summary"),
    ("D3-06", "B28:G32", "NG Break-up"),
    ("D3-07", "I30:J36", "Financial Impact / Fuel Reference Block"),
    ("D3-08", "B34:C40", "Fuel Break-up"),
    ("D3-09", "B43:M48", "Primary Utility Demand & Grid Import"),
    ("D3-10", "B50:M56", "Waste Heat Boilers / Exchanger & Tag Ref"),
    ("D3-11", "B59:K92", "Daily Steam Balance Sheet (Tier 3 View)"),
    ("D3-12", "B93:E97", "Slop [HIDDEN in Workbook]"),
    ("D3-13", "B99:F101", "Preheat Temperature"),
    ("D3-14", "B104:F107", "DM Water Preheat"),
    ("D3-15", "B109:E118", "Condensate Balance"),
    ("D3-16", "B120:E122", "Stripped Water"),
    ("D3-17", "B125:Q139", "Furnace Performance"),
    ("D3-18", "B141:E146", "Air Balance"),
    ("D3-19", "B148:D159", "Instrument Air Balance"),
    ("D3-20", "B162:D168", "HP Steam Venting"),
]


def _f(val: Any) -> float | None:
    if val is None:
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _sum_list(vals: list[float | None]) -> float | None:
    valid = [v for v in vals if v is not None]
    return sum(valid) if valid else None


def _snap_val(snap: dict[str, Any], coord: str) -> float | None:
    v = snap.get(coord)
    return float(v) if isinstance(v, (int, float)) else None


def _compare(py_val: float | None, ex_val: float | None) -> tuple[float | None, str]:
    if ex_val is None and py_val is None:
        return None, "NO_DATA"
    if ex_val is None:
        return None, "NO_EXCEL_CACHED"
    if py_val is None:
        return None, "NO_PYTHON_DATA"
    diff = py_val - ex_val
    pct = abs(diff) / abs(ex_val) * 100.0 if ex_val != 0 else 0.0
    if abs(diff) <= 0.05 or pct <= 1.0:
        return diff, "VERIFIED_MATCH"
    return diff, "SAMPLING_OR_INPUT_DELTA"


def compute_tier3_daily_el(report_date: date, manual_grid_mwh: float | None = None) -> dict[str, Any]:
    """Compute all 20 sections (D3-01 to D3-20) of 'Daily E&L report'."""
    is_snap = report_date == EXCEL_SNAPSHOT_DATE

    # Tier 1 sources
    fft = compute_fuel_and_flare_tags(report_date)
    steam_t1 = {r["excel_cell"]: _f(r.get("calculated_value")) for r in compute_tier1_sheet("STEAm TAGS BL", report_date).get("rows", [])}
    ng_t1 = {r["excel_cell"]: _f(r.get("calculated_value")) for r in compute_tier1_sheet("NG Tags", report_date).get("rows", [])}
    air_t1 = {r["excel_cell"]: _f(r.get("calculated_value")) for r in compute_tier1_sheet("Air tags", report_date).get("rows", [])}
    draft_t1 = {r["excel_cell"]: _f(r.get("calculated_value")) for r in compute_tier1_sheet("FURNACE DRAFT", report_date).get("rows", [])}
    vent_t1 = {r["excel_cell"]: _f(r.get("calculated_value")) for r in compute_tier1_sheet("vent & damper bypass", report_date).get("rows", [])}
    boilers_t1 = {r["excel_cell"]: _f(r.get("calculated_value")) for r in compute_tier1_sheet("Boilers Tag ", report_date).get("rows", [])}
    furnace_t1 = {r["excel_cell"]: _f(r.get("calculated_value")) for r in compute_tier1_sheet("Furnace tags ", report_date).get("rows", [])}
    tputs_t1 = {r["excel_cell"]: _f(r.get("calculated_value")) for r in compute_tier1_sheet("T'puts", report_date).get("rows", [])}

    extra_stats = get_tag_window_stats(report_date, ["GWA.00EI_102.PV", "GWA.01FIC2027N.PV"])

    # Tier 2 sources
    t2 = compute_all_tier2(report_date)["tables"]

    snap = (
        load_sheet_cells_snapshot(
            "Daily E&L report",
            (
                "E6", "E7", "E8", "E9", "E10", "E11", "E12", "E13", "E14",
                "O7", "O8", "O9", "O10", "O11", "O12", "O13",
                "Q7", "Q8", "Q9", "Q10", "Q11", "Q12", "Q13", "R13", "S13",
                "L16", "L17", "L18", "K19", "L19", "L20", "N18", "N19", "N20", "L21", "L22", "L23", "H13",
                "E19", "E20", "E21", "E24", "E25", "E26",
                "D29", "D30", "D31", "D32", "C35", "C36", "C37", "C38", "C39", "C40",
                "D44", "E44", "D45", "E45", "D46", "D47", "D48",
                "C68", "D72", "E72", "F72", "C91", "D91", "E91", "F91", "G91", "H91",
                "E100", "D101", "E106", "E107", "D110", "D111", "D112", "D121",
                "D142", "D143", "D144", "D145", "D146", "D157", "D158", "D159", "D164", "D165",
            ),
        )
        if is_snap
        else {}
    )

    # --- D3-01: Header ---
    d3_01 = [{"Field": "Report Title", "Value": "Energy & Loss Report"}, {"Field": "Reporting Window", "Value": f"{report_date} (07:00 prev day to 07:00)"}]

    # --- D3-03: Breakup of Fuel & SRFT (L6:S13) ---
    um_by_unit = {u["unit"].strip(): u for u in fft.get("unit_matrix", [])}
    t01_rows = {r["Boiler"]: r for r in t2["T01"]["rows"]}
    b3_fo = _f(t01_rows["Boilers 3"]["Fuel Oil (MT)"]) or 0.0
    b4_fo = _f(t01_rows["Boilers 4"]["Fuel Oil (MT)"]) or 0.0
    b3_fg = _f(t01_rows["Boilers 3"]["Fuel gas (MT)"]) or 0.0
    b4_fg = _f(t01_rows["Boilers 4"]["Fuel gas (MT)"]) or 0.0

    proc_fo = _sum_list([um_by_unit["CDU"].get("ifo_mtpd"), um_by_unit["DCU"].get("ifo_mtpd")])
    tps_fo = _f(t01_rows["Total"]["Fuel Oil (MT)"])
    tot_fo = (proc_fo + tps_fo) if (proc_fo is not None and tps_fo is not None) else None

    proc_fg = _sum_list([
        um_by_unit["CDU"].get("fg_mtpd"),
        um_by_unit["NSF"].get("fg_mtpd"),
        um_by_unit["DCU"].get("fg_mtpd"),
        um_by_unit["HDT"].get("fg_mtpd"),
        um_by_unit["ISOM"].get("fg_mtpd"),
    ])
    tps_fg = _f(t01_rows["Total"]["Fuel gas (MT)"])
    tot_fg = (proc_fg + tps_fg) if (proc_fg is not None and tps_fg is not None) else None

    nap_hgu = um_by_unit["HGU"].get("ln_mtpd")
    purge_gas = um_by_unit["HGU"].get("pg_mtpd")
    coke_indmax = 26.16  # Manual constant in O11
    ng_hgu = um_by_unit["HGU"].get("ng_mtpd")

    fuel_breakup_specs = [
        ("Fuel Oil", 9800.0, tot_fo, b3_fo + b4_fo, proc_fo, tps_fo, "O7"),
        ("Fuel Gas", 10800.0, tot_fg, b3_fg + b4_fg, proc_fg, tps_fg, "O8"),
        ("Naphtha HGU", 10500.0, nap_hgu, None, nap_hgu, None, "O9"),
        ("Purge Gas", 3600.0, purge_gas, None, purge_gas, None, "O10"),
        ("Coke Indmax", 9500.0, coke_indmax, None, coke_indmax, None, "O11"),
        ("NG-HGU", 11700.0, ng_hgu, None, ng_hgu, 0.0, "O12"),
    ]
    d3_03_rows = []
    for name, nhv, mt_val, b34, proc_v, tps_v, o_cell in fuel_breakup_specs:
        srft_v = (mt_val * nhv / 10000.0) if mt_val is not None else None
        d3_03_rows.append({
            "Fuel Type": name,
            "UOM": "MT",
            "NHV (Kcal/kg)": nhv,
            "Actual (O)": mt_val,
            "Boiler 3/4 (P)": b34,
            "SRFT (Q)": srft_v,
            "Process (R)": proc_v,
            "TPS (S)": tps_v,
            "Excel Actual (O)": _snap_val(snap, o_cell),
        })
    o13_tot = _sum_list([r["Actual (O)"] for r in d3_03_rows])
    q13_tot = _sum_list([r["SRFT (Q)"] for r in d3_03_rows])
    r13_tot = _sum_list([r["Process (R)"] for r in d3_03_rows])
    s13_tot = _sum_list([r["TPS (S)"] for r in d3_03_rows])
    d3_03_rows.append({
        "Fuel Type": "Total",
        "UOM": "MT",
        "NHV (Kcal/kg)": None,
        "Actual (O)": o13_tot,
        "Boiler 3/4 (P)": None,
        "SRFT (Q)": q13_tot,
        "Process (R)": r13_tot,
        "TPS (S)": s13_tot,
        "Excel Actual (O)": _snap_val(snap, "O13"),
    })

    # --- D3-05: Flare Loss & FGRS Summary (B18:F26) ---
    t14_sum = {r["Metric"]: r["Python Value"] for r in t2["T14"]["summary"]}
    e20_flare_mtpd = _f(t14_sum.get("Flare MTPD (D34 = D33*24/1000)"))
    e19_flare_kghr = (e20_flare_mtpd / 24.0 * 1000.0) if e20_flare_mtpd is not None else None
    e21_mon_loss = ((e20_flare_mtpd - 1.13) * 1.15 * 45000.0) if e20_flare_mtpd is not None else None
    fgrs_rec = _f(fft.get("by_col", {}).get("AF", {}).get("total_mtpd"))
    flare_mw = _f(fft.get("by_col", {}).get("AH", {}).get("avg_value"))
    lpg_raw = _f(fft.get("by_col", {}).get("AJ", {}).get("avg_value"))
    lpg_mtpd = (lpg_raw * 24.0) if lpg_raw is not None else None

    d3_05_rows = [
        {"Parameter": "Flare loss for the day, kg/h", "UOM": "kg/h", "Target": 47.0, "Actual": e19_flare_kghr, "Excel Actual": _snap_val(snap, "E19")},
        {"Parameter": "Total flare loss, MT/day", "UOM": "MT/day", "Target": 47.0 * 24.0 / 1000.0, "Actual": e20_flare_mtpd, "Excel Actual": _snap_val(snap, "E20")},
        {"Parameter": "Monetary Loss, INR/day", "UOM": "INR/day", "Target": None, "Actual": e21_mon_loss, "Excel Actual": _snap_val(snap, "E21")},
        {"Parameter": "H2S in FG", "UOM": "ppm", "Target": None, "Actual": None, "Excel Actual": None},
        {"Parameter": "FGRS compressors in line", "UOM": "nos.", "Target": 1.0, "Actual": 1.0, "Excel Actual": 1.0 if is_snap else None},
        {"Parameter": "FGRS recovery", "UOM": "MT/day", "Target": None, "Actual": fgrs_rec, "Excel Actual": _snap_val(snap, "E24")},
        {"Parameter": "Flare gas mol. Wt", "UOM": "g/mol", "Target": None, "Actual": flare_mw, "Excel Actual": _snap_val(snap, "E25")},
        {"Parameter": "LPG make up", "UOM": "MT/day", "Target": 0.0, "Actual": lpg_mtpd, "Excel Actual": _snap_val(snap, "E26")},
    ]

    # --- D3-09: Grid & Utility Demand (computed before MBN because D46 feeds N18) ---
    t02_rows = {r["Unit"]: r for r in t2["T02"]["rows"]}
    stm_avg = _f(t01_rows["Total"]["Steam load Corr (TPH)"])
    stm_peak = _f(t01_rows["Peak"]["Steam load Corr (TPH)"])
    pwr_avg = _f(t02_rows["Total (STGs)"]["Power output (MW)"])
    pwr_peak = _f(t02_rows["Peak (STGs)"]["Power output (MW)"])
    grid_raw = _f(extra_stats.get("GWA.00EI_102.PV", {}).get("avg"))
    if manual_grid_mwh is not None:
        grid_avg = manual_grid_mwh / 24.0
    elif grid_raw is not None:
        grid_avg = (grid_raw / 24.0) if grid_raw > 50.0 else grid_raw
    else:
        grid_avg = None
    grid_peak = 12.17  # Manual constant in E46

    # --- D3-02 & D3-04: Energy Parameters + MBN / EII ---
    crude_m3_day = tputs_t1.get("H3")
    crude_mt = (crude_m3_day * 0.853) if crude_m3_day is not None else None
    e7_fuel = (o13_tot - 4.0) if o13_tot is not None else None
    e8_fuel_pct = (e7_fuel * 100.0 / crude_mt) if (e7_fuel is not None and crude_mt not in (None, 0.0)) else None
    e9_loss_pct = (e20_flare_mtpd * 100.0 / crude_mt) if (e20_flare_mtpd is not None and crude_mt is not None and crude_mt != 0.0) else None
    e10_fl = (e7_fuel + e20_flare_mtpd) if (e7_fuel is not None and e20_flare_mtpd is not None) else None
    e11_fl_pct = (e8_fuel_pct + e9_loss_pct) if (e8_fuel_pct is not None and e9_loss_pct is not None) else None

    l16 = crude_mt
    l17 = e11_fl_pct
    l18 = (l16 * l17 / 100.0) if (l16 is not None and l17 is not None) else None
    k19 = (q13_tot / o13_tot) if (q13_tot is not None and o13_tot not in (None, 0.0)) else None
    l19 = (l18 * k19) if (l18 is not None and k19 is not None) else None
    l20 = (l19 * 39.6825396825397) if l19 is not None else None
    n18 = ((grid_avg - 4.0) * 24.0) if grid_avg is not None else None
    n19 = (n18 * 9.0 * 0.0252) if n18 is not None else None
    n20 = (n19 * 39.6825396825397) if n19 is not None else None
    l21 = (l20 + n20) if (l20 is not None and n20 is not None) else None
    l22 = (l16 / 0.159 / 0.854 / 1000.0) if l16 is not None else None
    o22 = 6.2  # Cummulative/Ref Complexity Factor
    l23_mbn = (l21 / l22 / o22) if (l21 is not None and l22 not in (None, 0.0)) else None
    h12_factor = 1.26
    e13_eii = (l23_mbn * h12_factor) if l23_mbn is not None else None

    d3_02_rows = [
        {"Parameter": "Crude T'put", "UOM": "MT", "STGT": 3600.0, "Actual": crude_mt, "Excel Actual": _snap_val(snap, "E6"), "Diff": _compare(crude_mt, _snap_val(snap, "E6"))[0], "Validation": _compare(crude_mt, _snap_val(snap, "E6"))[1]},
        {"Parameter": "Fuel", "UOM": "MT", "STGT": None, "Actual": e7_fuel, "Excel Actual": _snap_val(snap, "E7"), "Diff": _compare(e7_fuel, _snap_val(snap, "E7"))[0], "Validation": _compare(e7_fuel, _snap_val(snap, "E7"))[1]},
        {"Parameter": "Fuel (% on crude)", "UOM": "% on crude", "STGT": None, "Actual": e8_fuel_pct, "Excel Actual": _snap_val(snap, "E8"), "Diff": _compare(e8_fuel_pct, _snap_val(snap, "E8"))[0], "Validation": _compare(e8_fuel_pct, _snap_val(snap, "E8"))[1]},
        {"Parameter": "Loss (% on crude)", "UOM": "% on crude", "STGT": None, "Actual": e9_loss_pct, "Excel Actual": _snap_val(snap, "E9"), "Diff": _compare(e9_loss_pct, _snap_val(snap, "E9"))[0], "Validation": _compare(e9_loss_pct, _snap_val(snap, "E9"))[1]},
        {"Parameter": "Fuel & loss", "UOM": "MT", "STGT": None, "Actual": e10_fl, "Excel Actual": _snap_val(snap, "E10"), "Diff": _compare(e10_fl, _snap_val(snap, "E10"))[0], "Validation": _compare(e10_fl, _snap_val(snap, "E10"))[1]},
        {"Parameter": "Fuel & loss (% on crude)", "UOM": "% on crude", "STGT": 11.69, "Actual": e11_fl_pct, "Excel Actual": _snap_val(snap, "E11"), "Diff": _compare(e11_fl_pct, _snap_val(snap, "E11"))[0], "Validation": _compare(e11_fl_pct, _snap_val(snap, "E11"))[1]},
        {"Parameter": "MBN", "UOM": "-", "STGT": 103.9, "Actual": l23_mbn, "Excel Actual": _snap_val(snap, "E12"), "Diff": _compare(l23_mbn, _snap_val(snap, "E12"))[0], "Validation": _compare(l23_mbn, _snap_val(snap, "E12"))[1]},
        {"Parameter": "EII", "UOM": "-", "STGT": 142.7, "Actual": e13_eii, "Excel Actual": _snap_val(snap, "E13"), "Diff": _compare(e13_eii, _snap_val(snap, "E13"))[0], "Validation": _compare(e13_eii, _snap_val(snap, "E13"))[1]},
        {"Parameter": "OA", "UOM": "%", "STGT": 100.0, "Actual": 100.0, "Excel Actual": _snap_val(snap, "E14"), "Diff": _compare(100.0, _snap_val(snap, "E14"))[0], "Validation": _compare(100.0, _snap_val(snap, "E14"))[1]},
    ]

    d3_04_rows = [
        {"Cell": "L16", "Step": "Crude T'put (MT)", "Value": l16, "Excel": _snap_val(snap, "L16")},
        {"Cell": "L17", "Step": "F&L % on crude", "Value": l17, "Excel": _snap_val(snap, "L17")},
        {"Cell": "L18", "Step": "Total F&L (L16*L17/100)", "Value": l18, "Excel": _snap_val(snap, "L18")},
        {"Cell": "K19", "Step": "Weighted SRFT/MT (Q13/O13)", "Value": k19, "Excel": _snap_val(snap, "K19")},
        {"Cell": "L19", "Step": "SRFT Fuel+Loss (L18*K19)", "Value": l19, "Excel": _snap_val(snap, "L19")},
        {"Cell": "L20", "Step": "Fuel MMBTU (L19*39.6825)", "Value": l20, "Excel": _snap_val(snap, "L20")},
        {"Cell": "N18", "Step": "Grid Net MWh ((D46-4)*24)", "Value": n18, "Excel": _snap_val(snap, "N18")},
        {"Cell": "N19", "Step": "Grid SRFT (N18*9*0.0252)", "Value": n19, "Excel": _snap_val(snap, "N19")},
        {"Cell": "N20", "Step": "Grid MMBTU (N19*39.6825)", "Value": n20, "Excel": _snap_val(snap, "N20")},
        {"Cell": "L21", "Step": "Total MMBTU (L20+N20)", "Value": l21, "Excel": _snap_val(snap, "L21")},
        {"Cell": "L22", "Step": "Crude KBBL (L16/0.159/0.854/1000)", "Value": l22, "Excel": _snap_val(snap, "L22")},
        {"Cell": "O22", "Step": "Complexity Factor (Manual)", "Value": o22, "Excel": 6.2 if is_snap else None},
        {"Cell": "L23", "Step": "MBN (L21/L22/O22)", "Value": l23_mbn, "Excel": _snap_val(snap, "L23")},
        {"Cell": "H13", "Step": "EII (E12*1.26)", "Value": e13_eii, "Excel": _snap_val(snap, "H13")},
    ]

    # --- D3-06: NG Break-up (B28:G32) ---
    ng_feed = ng_t1.get("D38")
    ng_makeup = 7.5 - 5.0
    ng_fuel = ng_t1.get("H38")
    ng_tot = _sum_list([ng_feed, ng_makeup, ng_fuel])
    d3_06_rows = [
        {"Parameter": "NG as HGU Feed", "UOM": "MT/day", "Value": ng_feed, "Excel Value": _snap_val(snap, "D29")},
        {"Parameter": "NG Make-up to RFG", "UOM": "MT/day", "Value": ng_makeup, "Excel Value": _snap_val(snap, "D30")},
        {"Parameter": "NG as HGU Fuel", "UOM": "MT/day", "Value": ng_fuel, "Excel Value": _snap_val(snap, "D31")},
        {"Parameter": "NG Total", "UOM": "MT/day", "Value": ng_tot, "Excel Value": _snap_val(snap, "D32")},
    ]

    # --- D3-07: Financial Impact / Fuel Reference Block (I30:J36) ---
    d3_07_rows = [
        {"Fuel": "IFO (MT)", "Reference Value": 82.74630215400626},
        {"Fuel": "RFG (MT)", "Reference Value": 134.05296158168574},
        {"Fuel": "LN HGU (MT)", "Reference Value": 6.90927},
        {"Fuel": "Purge Gas (MT)", "Reference Value": 55.877880000000005},
        {"Fuel": "IND Coke (MT)", "Reference Value": 26.16},
        {"Fuel": "NG", "Reference Value": 5.999269999999999},
    ]

    # --- D3-08: Fuel Break-up (B34:C40) ---
    c36 = tot_fg
    c37 = nap_hgu
    c38 = purge_gas
    c39 = coke_indmax
    c40 = ng_hgu
    c35 = (e7_fuel - (c36 + c37 + c38 + c39 + c40)) if all(v is not None for v in (e7_fuel, c36, c37, c38, c39, c40)) else None
    d3_08_rows = [
        {"Fuel": "IFO (MT)", "Value": c35, "Excel Value": _snap_val(snap, "C35")},
        {"Fuel": "RFG (MT)", "Value": c36, "Excel Value": _snap_val(snap, "C36")},
        {"Fuel": "LN HGU (MT)", "Value": c37, "Excel Value": _snap_val(snap, "C37")},
        {"Fuel": "Purge Gas (MT)", "Value": c38, "Excel Value": _snap_val(snap, "C38")},
        {"Fuel": "IND Coke (MT)", "Value": c39, "Excel Value": _snap_val(snap, "C39")},
        {"Fuel": "NG", "Value": c40, "Excel Value": _snap_val(snap, "C40")},
    ]

    # --- D3-09: Primary Utility Demand & Grid Import (B43:M48) ---
    tps_fuel_crude = (100.0 * s13_tot / crude_mt) if (s13_tot is not None and crude_mt not in (None, 0.0)) else None
    tot_power = (pwr_avg + grid_avg) if (pwr_avg is not None and grid_avg is not None) else None
    d3_09_rows = [
        {"Parameter": "Steam", "UOM": "TPH", "Average": stm_avg, "Peak": stm_peak, "Excel Avg": _snap_val(snap, "D44")},
        {"Parameter": "Power (STGs)", "UOM": "MW", "Average": pwr_avg, "Peak": pwr_peak, "Excel Avg": _snap_val(snap, "D45")},
        {"Parameter": "132 KV grid power", "UOM": "MW", "Average": grid_avg, "Peak": grid_peak, "Excel Avg": _snap_val(snap, "D46")},
        {"Parameter": "Total Power (STGs + Grid)", "UOM": "MW", "Average": tot_power, "Peak": None, "Excel Avg": _snap_val(snap, "D48")},
        {"Parameter": "TPS fuel on crude", "UOM": "%", "Average": tps_fuel_crude, "Peak": None, "Excel Avg": _snap_val(snap, "D47")},
    ]

    # --- D3-10: Waste Heat Boilers / Exchanger (B50:M56) ---
    t06_by_row = {r["Row"]: r for r in t2["T06"]["rows"]}
    d3_10_rows = [
        {"Unit": "INDMAX", "Equipment Tag": "053-V-21", "Design": 2.4, "Actual": t06_by_row[23]["Gen HPS"], "Remarks": "HP"},
        {"Unit": "HGU", "Equipment Tag": "48-E-04", "Design": 21.5, "Actual": (steam_t1.get("N48") / 1000.0) if steam_t1.get("N48") is not None else None, "Remarks": "HP"},
        {"Unit": "SRU", "Equipment Tag": "51A-E-01", "Design": 0.5, "Actual": 0.5, "Remarks": "LP"},
        {"Unit": "SRU", "Equipment Tag": "51A-E-02/03/04", "Design": 0.11, "Actual": 0.0, "Remarks": ""},
        {"Unit": "DCU", "Equipment Tag": "03-S-14 A/B/C", "Design": 2.5, "Actual": t06_by_row[22]["Gen MPS"], "Remarks": "MP"},
    ]

    # --- D3-11: Daily Steam Balance Sheet — Tier 3 View (B59:K92) ---
    # Reproduces Daily E&L report!B63:H91 using Summary!C4:C8 and Daily Steam Balance!T06 + Tier 3 adjustments
    b3_s = _f(t01_rows["Boilers 3"]["Steam load Corr (TPH)"])
    b4_s = _f(t01_rows["Boilers 4"]["Steam load Corr (TPH)"])
    b5_s = _f(t01_rows["Boilers 5"]["Steam load Corr (TPH)"])
    b6_s = _f(t01_rows["Boilers 6"]["Steam load Corr (TPH)"])
    b7_s = _f(t01_rows["Boiler 7"]["Steam load Corr (TPH)"])
    sub_blr = _sum_list([b3_s, b4_s, b5_s, b6_s, b7_s])

    stg3_hp = _f(t06_by_row[14]["Con HPS"])
    stg4_mp = _f(t06_by_row[15]["Gen MPS"])
    stg4_hp = _f(t06_by_row[15]["Con HPS"])
    stg5_mp = _f(t06_by_row[16]["Gen MPS"])
    stg5_lp = _f(t06_by_row[16]["Gen LPS"])
    stg5_hp_raw = _f(t06_by_row[16]["Con HPS"])
    stg5_hp = (stg5_hp_raw + 2.0) if stg5_hp_raw is not None else None  # =+'Daily Steam Balance'!K16+1+0.5+0.5

    sub_stg_mp = _sum_list([0.0, stg4_mp, stg5_mp])
    sub_stg_lp = _sum_list([0.0, 0.0, stg5_lp])
    sub_stg_hp = _sum_list([stg3_hp, stg4_hp, stg5_hp])

    prds_hp_mp = _f(t06_by_row[18]["Gen MPS"])
    d3_11_rows = [
        {"Unit": "BOILER 3", "Gen HPS": b3_s, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": None, "Con LPS": None},
        {"Unit": "BOILER 4", "Gen HPS": b4_s, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": None, "Con LPS": None},
        {"Unit": "BOILER 5", "Gen HPS": b5_s, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": None, "Con LPS": None},
        {"Unit": "BOILER 6", "Gen HPS": b6_s, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": None, "Con LPS": None},
        {"Unit": "BOILER 7", "Gen HPS": b7_s, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": None, "Con LPS": None},
        {"Unit": "Sub-total (Boilers)", "Gen HPS": sub_blr, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": None, "Con LPS": None},
        {"Unit": "STG 3", "Gen HPS": None, "Gen MPS": 0.0, "Gen LPS": 0.0, "Con HPS": stg3_hp, "Con MPS": None, "Con LPS": None},
        {"Unit": "STG 4", "Gen HPS": None, "Gen MPS": stg4_mp, "Gen LPS": 0.0, "Con HPS": stg4_hp, "Con MPS": None, "Con LPS": None},
        {"Unit": "STG 5", "Gen HPS": None, "Gen MPS": stg5_mp, "Gen LPS": stg5_lp, "Con HPS": stg5_hp, "Con MPS": None, "Con LPS": None},
        {"Unit": "Sub-total (STGs)", "Gen HPS": None, "Gen MPS": sub_stg_mp, "Gen LPS": sub_stg_lp, "Con HPS": sub_stg_hp, "Con MPS": None, "Con LPS": None},
        {"Unit": "HP to MP PRDS#", "Gen HPS": None, "Gen MPS": prds_hp_mp, "Gen LPS": None, "Con HPS": prds_hp_mp, "Con MPS": None, "Con LPS": None},
        {"Unit": "MP to LP PRDS", "Gen HPS": None, "Gen MPS": None, "Gen LPS": 1.5, "Con HPS": None, "Con MPS": 1.5, "Con LPS": None},
        {"Unit": "LP Ex-MP Condensate Vessel", "Gen HPS": None, "Gen MPS": None, "Gen LPS": 0.0, "Con HPS": None, "Con MPS": None, "Con LPS": None},
        {"Unit": "CDU+NSF", "Gen HPS": None, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": t06_by_row[21]["Con MPS"], "Con LPS": None},
        {"Unit": "DCU", "Gen HPS": None, "Gen MPS": t06_by_row[22]["Gen MPS"], "Gen LPS": None, "Con HPS": None, "Con MPS": t06_by_row[22]["Con MPS"], "Con LPS": None},
        {"Unit": "INDMAX (incl 3-CUT)", "Gen HPS": t06_by_row[23]["Gen HPS"], "Gen MPS": None, "Gen LPS": None, "Con HPS": 0.0, "Con MPS": t06_by_row[23]["Con MPS"], "Con LPS": None},
        {"Unit": "HDT", "Gen HPS": None, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": t06_by_row[24]["Con MPS"], "Con LPS": t06_by_row[24]["Con LPS"]},
        {"Unit": "HGU", "Gen HPS": t06_by_row[25]["Gen HPS"], "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": t06_by_row[25]["Con MPS"], "Con LPS": t06_by_row[25]["Con LPS"]},
        {"Unit": "MSQ", "Gen HPS": None, "Gen MPS": None, "Gen LPS": 0.0, "Con HPS": t06_by_row[26]["Con HPS"], "Con MPS": 0.6, "Con LPS": None},
        {"Unit": "SRU (SWS+ARU)", "Gen HPS": None, "Gen MPS": None, "Gen LPS": 0.5, "Con HPS": t06_by_row[27]["Con HPS"], "Con MPS": 4.5, "Con LPS": None},
        {"Unit": "ETP", "Gen HPS": None, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": 1.0, "Con LPS": None},
        {"Unit": "OM&S", "Gen HPS": None, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": 0.5, "Con LPS": 6.2},
        {"Unit": "STG-HP heating/Steam Losses", "Gen HPS": None, "Gen MPS": None, "Gen LPS": None, "Con HPS": 0.3, "Con MPS": 0.0, "Con LPS": None},
        {"Unit": "TPS AUXILIARY", "Gen HPS": None, "Gen MPS": None, "Gen LPS": None, "Con HPS": 1.0, "Con MPS": t06_by_row[31]["Con MPS"], "Con LPS": 1.0},
        {"Unit": "IndadeptG", "Gen HPS": None, "Gen MPS": None, "Gen LPS": None, "Con HPS": 0.0, "Con MPS": t06_by_row[32]["Con MPS"], "Con LPS": None},
        {"Unit": "INDSLECT", "Gen HPS": None, "Gen MPS": None, "Gen LPS": None, "Con HPS": t06_by_row[33]["Con HPS"], "Con MPS": t06_by_row[33]["Con MPS"], "Con LPS": None},
        {"Unit": "Steam Tracing", "Gen HPS": None, "Gen MPS": None, "Gen LPS": None, "Con HPS": None, "Con MPS": 6.5, "Con LPS": None},
    ]
    c91 = _sum_list([r["Gen HPS"] for r in d3_11_rows if not r["Unit"].startswith("BOILER")])
    d91 = _sum_list([r["Gen MPS"] for r in d3_11_rows if not r["Unit"].startswith("STG ")])
    e91 = _sum_list([r["Gen LPS"] for r in d3_11_rows if not r["Unit"].startswith("STG ")])
    f_known = _sum_list([r["Con HPS"] for r in d3_11_rows if not r["Unit"].startswith("STG ")])
    g_known = _sum_list([r["Con MPS"] for r in d3_11_rows])
    h_known = _sum_list([r["Con LPS"] for r in d3_11_rows])
    imb_f = (c91 - f_known) if (c91 is not None and f_known is not None) else None
    imb_g = (d91 - g_known) if (d91 is not None and g_known is not None) else None
    imb_h = (e91 - h_known) if (e91 is not None and h_known is not None) else None
    d3_11_rows.append({"Unit": "Imbalance (Losses, Projects etc)", "Gen HPS": None, "Gen MPS": None, "Gen LPS": None, "Con HPS": imb_f, "Con MPS": imb_g, "Con LPS": imb_h})
    d3_11_rows.append({"Unit": "Total", "Gen HPS": c91, "Gen MPS": d91, "Gen LPS": e91, "Con HPS": (f_known + imb_f) if imb_f is not None else None, "Con MPS": (g_known + imb_g) if imb_g is not None else None, "Con LPS": (h_known + imb_h) if imb_h is not None else None})

    # --- D3-12: Slop [HIDDEN] (B93:E97) ---
    d3_12_rows = [
        {"Parameter": "Slop stock", "UOM": "MT", "Value": 1925.0, "Remarks": "Hidden row in Excel"},
        {"Parameter": "Slop generated ex DCU", "UOM": "MTPD", "Value": 25.0, "Remarks": "Hidden row in Excel"},
        {"Parameter": "Slop processed", "UOM": "MTPD", "Value": 76.0, "Remarks": "Hidden row in Excel"},
        {"Parameter": "Slop tank in line", "UOM": "Tank", "Value": "17 & 18", "Remarks": "Hidden row in Excel"},
    ]

    # --- D3-13: Preheat Temperature (B99:F101) ---
    crude_preheat = furnace_t1.get("AD45")
    preheat_loss = (crude_mt * 1000.0 * (258.0 - crude_preheat) * 0.55 / 1e7) if (crude_mt is not None and crude_preheat is not None) else None
    d3_13_rows = [
        {"Parameter": "Crude preheat", "UOM": "oC", "Design": 258.0, "Actual": crude_preheat, "Excel": _snap_val(snap, "E100")},
        {"Parameter": "Loss", "UOM": "SRFT/day", "Design": preheat_loss, "Actual": None, "Excel": _snap_val(snap, "D101")},
    ]

    # --- D3-14: DM Water Preheat (B104:F107) ---
    d3_14_rows = [
        {"Parameter": "DM Water to TPS", "UOM": "TPH", "Design": "100", "Actual": 177.21528, "Source": "RHQ ENCON DOR!D81"},
        {"Parameter": "DMW ex S2C/D", "UOM": "oC", "Design": ">75", "Actual": boilers_t1.get("BB1467"), "Source": "Boilers Tag!BB1467"},
        {"Parameter": "Steam to TPS Deaerator", "UOM": "TPH", "Design": "NA", "Actual": t06_by_row[31]["Con MPS"], "Source": "D3-11!G86"},
    ]

    # --- D3-15: Condensate Balance (B109:E118) ---
    t24_by_row = {r["Row"]: r for r in t2["T24"]["rows"]}
    t25_by_row = {r["Row"]: r for r in t2["T25"]["rows"]}
    c_new = _f(t25_by_row[52]["Curr Day"])
    c_des = _f(t24_by_row[36]["Curr Day"])
    c_dcu = _f(t24_by_row[37]["Curr Day"])
    c_cl02 = _f(t24_by_row[38]["Curr Day"])
    c_afc = _f(t24_by_row[39]["Curr Day"])
    c_wgc2 = _f(t24_by_row[41]["Curr Day"])
    c_dm = 0.0
    c_crs = (c_des + c_dcu + c_cl02 + c_afc + c_wgc2 + c_dm - c_new) if all(v is not None for v in (c_des, c_dcu, c_cl02, c_afc, c_wgc2, c_new)) else None
    c_tot = (c_new + c_crs) if (c_new is not None and c_crs is not None) else None
    d3_15_rows = [
        {"Parameter": "Condensate Recovery (ex new units)", "UOM": "MT/h", "Value": c_new, "Excel": _snap_val(snap, "D110")},
        {"Parameter": "Recovery from CRS 1,2,3,4", "UOM": "MT/h", "Value": c_crs, "Excel": _snap_val(snap, "D111")},
        {"Parameter": "Total Recovery", "UOM": "MT/h", "Value": c_tot, "Excel": _snap_val(snap, "D112")},
        {"Parameter": "Desalter wash water", "UOM": "MT/h", "Value": c_des, "Excel": None},
        {"Parameter": "DCU steam generation", "UOM": "MT/h", "Value": c_dcu, "Excel": None},
        {"Parameter": "To CL-02 OVHD Wash Water", "UOM": "MT/h", "Value": c_cl02, "Excel": None},
        {"Parameter": "To INDMAX AFC", "UOM": "MT/h", "Value": c_afc, "Excel": None},
        {"Parameter": "To INDMAX WGC", "UOM": "MT/h", "Value": c_wgc2, "Excel": None},
        {"Parameter": "Process condensate to DM Plant", "UOM": "MT/h", "Value": c_dm, "Excel": None},
    ]

    # --- D3-16: Stripped Water (B120:E122) ---
    d3_16_rows = [
        {"Parameter": "Stripped water generation", "UOM": "MT/h", "Value": boilers_t1.get("BV1467"), "Excel": _snap_val(snap, "D121")},
        {"Parameter": "Utilization in CDU Desalter", "UOM": "MT/h", "Value": 0.0, "Excel": 0.0 if is_snap else None},
    ]

    # --- D3-17: Furnace Performance (B125:Q139) ---
    t10_by_u = {r["Unit"]: r for r in t2["T10"]["rows"]}
    t07_by_b = {r["Boiler"]: r for r in t2["T07"]["rows"]}
    d3_17_rows = [
        {"Unit": "CDU C1A", "Draft (mmH2O)": draft_t1.get("F33"), "O2 (%)": furnace_t1.get("D45"), "Stack (oC)": furnace_t1.get("T45"), "APH Bypass (%)": vent_t1.get("J970"), "Preheat (oC)": furnace_t1.get("AD45"), "Comb Air (oC)": furnace_t1.get("AN45"), "Design Eff (%)": 89.0, "Actual Eff (%)": t10_by_u["CDU"]["EFFICIENCY FINAL %"]},
        {"Unit": "DCU 03 F001", "Draft (mmH2O)": draft_t1.get("G33"), "O2 (%)": t10_by_u["DCU"]["Actual O2 %"], "Stack (oC)": furnace_t1.get("V45"), "APH Bypass (%)": vent_t1.get("H970"), "Preheat (oC)": furnace_t1.get("AF45"), "Comb Air (oC)": None, "Design Eff (%)": 90.0, "Actual Eff (%)": t10_by_u["DCU"]["EFFICIENCY FINAL %"]},
        {"Unit": "HDT 49 F-01", "Draft (mmH2O)": draft_t1.get("H33"), "O2 (%)": furnace_t1.get("N45"), "Stack (oC)": furnace_t1.get("X45"), "APH Bypass (%)": None, "Preheat (oC)": furnace_t1.get("AH45"), "Comb Air (oC)": None, "Design Eff (%)": 81.2, "Actual Eff (%)": t10_by_u["HDT"]["EFFICIENCY FINAL %"]},
        {"Unit": "HGU 48 F-01", "Draft (mmH2O)": draft_t1.get("I33"), "O2 (%)": furnace_t1.get("P45"), "Stack (oC)": furnace_t1.get("Z45"), "APH Bypass (%)": None, "Preheat (oC)": furnace_t1.get("AJ45"), "Comb Air (oC)": furnace_t1.get("AR45"), "Design Eff (%)": 90.0, "Actual Eff (%)": t10_by_u["HGU"]["EFFICIENCY FINAL %"]},
        {"Unit": "Boiler 3", "Draft (mmH2O)": None, "O2 (%)": 4.7, "Stack (oC)": 175.0, "APH Bypass (%)": None, "Preheat (oC)": 104.1, "Comb Air (oC)": None, "Design Eff (%)": 87.0, "Actual Eff (%)": t07_by_b["Boiler 3"]["Efficiency Steam (%)"]},
        {"Unit": "Boiler 4", "Draft (mmH2O)": None, "O2 (%)": None, "Stack (oC)": 141.0, "APH Bypass (%)": None, "Preheat (oC)": None, "Comb Air (oC)": None, "Design Eff (%)": 87.0, "Actual Eff (%)": t07_by_b["Boiler 4"]["Efficiency Steam (%)"]},
        {"Unit": "Boiler 5", "Draft (mmH2O)": draft_t1.get("M33"), "O2 (%)": None, "Stack (oC)": 0.0, "APH Bypass (%)": None, "Preheat (oC)": 0.0, "Comb Air (oC)": 0.0, "Design Eff (%)": 90.1, "Actual Eff (%)": t07_by_b["Boiler 5"]["Efficiency Steam (%)"]},
        {"Unit": "Boiler 6", "Draft (mmH2O)": draft_t1.get("N33"), "O2 (%)": boilers_t1.get("AD1467"), "Stack (oC)": boilers_t1.get("X1467"), "APH Bypass (%)": None, "Preheat (oC)": boilers_t1.get("AZ1467"), "Comb Air (oC)": None, "Design Eff (%)": 94.0, "Actual Eff (%)": t07_by_b["Boiler 6"]["Efficiency Steam (%)"]},
        {"Unit": "Boiler 7", "Draft (mmH2O)": draft_t1.get("O33"), "O2 (%)": boilers_t1.get("AF1467"), "Stack (oC)": boilers_t1.get("Z1467"), "APH Bypass (%)": None, "Preheat (oC)": boilers_t1.get("AZ1467"), "Comb Air (oC)": None, "Design Eff (%)": 94.0, "Actual Eff (%)": t07_by_b["Boiler 7"]["Efficiency Steam (%)"]},
    ]

    # --- D3-18: Air Balance (B141:E146) ---
    a_n2 = air_t1.get("G32")
    a_plt = air_t1.get("I32")
    a_inst_nm3 = air_t1.get("K32")
    a_tot = _sum_list([a_n2, a_plt, a_inst_nm3])
    a_inst_kghr = (a_inst_nm3 * 1.18) if a_inst_nm3 is not None else None
    d3_18_rows = [
        {"Parameter": "Total Compressed air", "UOM": "Nm3/hr", "Value": a_tot, "Excel": _snap_val(snap, "D142")},
        {"Parameter": "Comp air to Nitrogen plant", "UOM": "Nm3/hr", "Value": a_n2, "Excel": _snap_val(snap, "D143")},
        {"Parameter": "Plant air", "UOM": "Nm3/hr", "Value": a_plt, "Excel": _snap_val(snap, "D144")},
        {"Parameter": "Instrument air (Nm3/hr)", "UOM": "Nm3/hr", "Value": a_inst_nm3, "Excel": _snap_val(snap, "D145")},
        {"Parameter": "Instrument air (kg/hr = D145*1.18)", "UOM": "kg/hr", "Value": a_inst_kghr, "Excel": _snap_val(snap, "D146")},
    ]

    # --- D3-19: Instrument Air Balance (B148:D159) ---
    ia_units = [
        ("INDADeptG", "M32"), ("SRU", "O32"), ("MSQ", "Q32"), ("INDMAX", "S32"),
        ("HGU", "U32"), ("HDT", "W32"), ("DCU", "Y32"), ("CDU", "AA32"),
    ]
    d3_19_rows = [{"Unit": u, "UOM": "kg/hr", "Value": air_t1.get(c)} for u, c in ia_units]
    ia_sub = _sum_list([r["Value"] for r in d3_19_rows])
    ia_imb = (a_inst_kghr - ia_sub) if (a_inst_kghr is not None and ia_sub is not None) else None
    ia_tot = (ia_sub + ia_imb) if (ia_sub is not None and ia_imb is not None) else None
    d3_19_rows.append({"Unit": "Sub-total", "UOM": "kg/hr", "Value": ia_sub})
    d3_19_rows.append({"Unit": "Offsites/Imbalance", "UOM": "kg/hr", "Value": ia_imb})
    d3_19_rows.append({"Unit": "Total", "UOM": "kg/hr", "Value": ia_tot})

    # --- D3-20: HP Steam Venting (B162:D168) ---
    d3_20_rows = [
        {"Boiler": "Boiler 6", "Tag": "HIC601_1", "UOM": "%", "Value": vent_t1.get("E970"), "Excel": _snap_val(snap, "D164")},
        {"Boiler": "Boiler 6", "Tag": "HIC601_2", "UOM": "%", "Value": vent_t1.get("F970"), "Excel": _snap_val(snap, "D165")},
        {"Boiler": "Boiler 7", "Tag": "HIC701_1", "UOM": "%", "Value": None, "Excel": None},
        {"Boiler": "Boiler 7", "Tag": "HIC701_2", "UOM": "%", "Value": None, "Excel": None},
    ]

    return {
        "report_date": report_date.strftime("%Y-%m-%d"),
        "is_excel_snapshot_date": is_snap,
        "sections": {
            "D3-01": {"id": "D3-01", "range": "B2:E3", "title": "Report Header & Reporting Date", "rows": d3_01},
            "D3-02": {"id": "D3-02", "range": "B4:G14", "title": "Energy Parameters (Main KPI Table)", "rows": d3_02_rows},
            "D3-03": {"id": "D3-03", "range": "L6:S13", "title": "Breakup of Fuel & SRFT", "rows": d3_03_rows},
            "D3-04": {"id": "D3-04", "range": "L15:O23", "title": "MBN / EII Calculation Block", "rows": d3_04_rows},
            "D3-05": {"id": "D3-05", "range": "B18:F26", "title": "Flare Loss & FGRS Summary", "rows": d3_05_rows},
            "D3-06": {"id": "D3-06", "range": "B28:G32", "title": "NG Break-up", "rows": d3_06_rows},
            "D3-07": {"id": "D3-07", "range": "I30:J36", "title": "Financial Impact / Fuel Reference Block", "rows": d3_07_rows},
            "D3-08": {"id": "D3-08", "range": "B34:C40", "title": "Fuel Break-up", "rows": d3_08_rows},
            "D3-09": {"id": "D3-09", "range": "B43:M48", "title": "Primary Utility Demand & Grid Import", "rows": d3_09_rows},
            "D3-10": {"id": "D3-10", "range": "B50:M56", "title": "Waste Heat Boilers / Exchanger", "rows": d3_10_rows},
            "D3-11": {"id": "D3-11", "range": "B59:K92", "title": "Daily Steam Balance Sheet (Tier 3 View)", "rows": d3_11_rows},
            "D3-12": {"id": "D3-12", "range": "B93:E97", "title": "Slop [HIDDEN in Workbook]", "rows": d3_12_rows},
            "D3-13": {"id": "D3-13", "range": "B99:F101", "title": "Preheat Temperature", "rows": d3_13_rows},
            "D3-14": {"id": "D3-14", "range": "B104:F107", "title": "DM Water Preheat", "rows": d3_14_rows},
            "D3-15": {"id": "D3-15", "range": "B109:E118", "title": "Condensate Balance", "rows": d3_15_rows},
            "D3-16": {"id": "D3-16", "range": "B120:E122", "title": "Stripped Water", "rows": d3_16_rows},
            "D3-17": {"id": "D3-17", "range": "B125:Q139", "title": "Furnace Performance", "rows": d3_17_rows},
            "D3-18": {"id": "D3-18", "range": "B141:E146", "title": "Air Balance", "rows": d3_18_rows},
            "D3-19": {"id": "D3-19", "range": "B148:D159", "title": "Instrument Air Balance", "rows": d3_19_rows},
            "D3-20": {"id": "D3-20", "range": "B162:D168", "title": "HP Steam Venting", "rows": d3_20_rows},
        },
    }
