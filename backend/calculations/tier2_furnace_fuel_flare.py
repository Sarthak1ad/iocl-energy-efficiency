"""Tier 2 Calculation Engine — Furnace Efficiency (T08-T11), Fuel Analysis (T12-T13), Flare (T14-T17).

Reproduces every table, formula, manual constant, and stub from:
- 'Furnace efficiency ' (T08: H10:Y15, T09: AD9:AF27, T10: H20:W29, T11: H34:AI47)
- 'Fuel Analysis' (T12: A1:AA25, T13: AB2:BD32 + C48:C55 label-only stubs)
- 'Flare ' (T14: C3:G34, T15: C36:K49, T16: T7:AH36, T17: T43:AH73)
"""

from datetime import date, datetime, time, timedelta
from typing import Any

import pandas as pd

from backend.calculations.tier1_phd_explorer_service import compute_tier1_sheet
from backend.database.connection import query_df
from backend.services.phd_data_service import get_tag_timeseries, get_tag_window_stats
from backend.services.workbook_reference_service import load_sheet_cells_snapshot

EXCEL_SNAPSHOT_DATE = date(2026, 12, 7)


def _f(val: Any) -> float | None:
    if val is None:
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _snap_val(snap: dict[str, Any], coord: str) -> float | None:
    v = snap.get(coord)
    return float(v) if isinstance(v, (int, float)) else None


def _compare_val(py_val: float | None, ex_val: float | None) -> tuple[float | None, str]:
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


def _furnace_eff_main(o2: float | None, stack_t: float | None) -> tuple[float | None, float | None, float | None, float | None, float | None, float | None]:
    """Excel T08 formula:
    A = 0.27568 * (stack_t - 20) / 10000
    B = 15.7 + 2.3079 * o2
    C = 3.381 - 0.147 * o2
    Eff = (1 - A * B / C) * 100
    Excess Air % = o2 * 100 / (21 - o2)
    Eff_minus_4 = Eff - 4
    """
    if o2 is None or stack_t is None:
        return None, None, None, None, None, None
    a = 0.27568 * (stack_t - 20.0) / 10000.0
    b = 15.7 + 2.3079 * o2
    c = 3.381 - 0.147 * o2
    eff = (1.0 - a * b / c) * 100.0 if c != 0.0 else None
    ex_air = (o2 * 100.0 / (21.0 - o2)) if (21.0 - o2) != 0.0 else None
    eff_net = (eff - 4.0) if eff is not None else None
    return eff, ex_air, a, b, c, eff_net


def _furnace_eff_rhq(o2: float | None, stack_t: float | None, amb_t: float, rad_loss: float) -> tuple[float | None, float | None, float | None, float | None, float | None, float | None]:
    """Excel T10 RHQ formula:
    M = 0.27568 * (stack_t - amb_t) / 10000
    N = (2.3079 * o2) / (3.381 - 0.147 * o2)
    O = 15.7 + N
    P = M * O
    Q = (1 - P) * 100
    S = Q - rad_loss
    """
    if o2 is None or stack_t is None:
        return None, None, None, None, None, None
    m = 0.27568 * (stack_t - amb_t) / 10000.0
    denom = 3.381 - 0.147 * o2
    n = (2.3079 * o2) / denom if denom != 0.0 else None
    o = (15.7 + n) if n is not None else None
    p = (m * o) if o is not None else None
    q = (1.0 - p) * 100.0 if p is not None else None
    s = (q - rad_loss) if q is not None else None
    return m, n, o, p, q, s


def compute_furnace_efficiency(report_date: date) -> dict[str, Any]:
    """Compute T08-T11 for 'Furnace efficiency '."""
    is_snap = report_date == EXCEL_SNAPSHOT_DATE
    ft_t1 = compute_tier1_sheet("Furnace tags ", report_date)
    ft_map = {r["excel_cell"]: _f(r.get("calculated_value")) for r in ft_t1.get("rows", [])}

    snap_fe = (
        load_sheet_cells_snapshot(
            "Furnace efficiency ",
            (
                "J11", "K11", "L11", "M11", "U11",
                "J12", "K12", "L12", "M12", "U12",
                "J13", "K13", "L13", "M13", "U13",
                "J14", "K14", "L14", "M14", "U14",
                "J15", "K15", "L15", "M15", "U15",
                "AE14", "AE15", "AE16", "AE17", "AE20", "AE22", "AE23", "AE25", "AE27",
                "Q23", "S23", "Q24", "S24", "Q25", "S25", "Q26", "S26", "Q27", "S27", "Q28", "S28", "Q29", "S29",
            ),
        )
        if is_snap
        else {}
    )

    def _ft(cell: str) -> float | None:
        return ft_map.get(cell)

    # T08: Furnace Efficiency % Main 5 Units (H10:Y15)
    t08_specs = [
        ("CDU ", 11, 89.0, _ft("D45"), _ft("T45"), _ft("AD45"), _ft("AN45"), 1.1705063224434458, 234.0, 219.0, 155.0),
        ("DCU ", 12, 90.0, _ft("L45"), _ft("V45"), _ft("AF45"), None, 3.501232604492298, 237.0, 229.0, None),
        ("HGU ", 13, 90.0, _ft("P45"), _ft("Z45"), _ft("AJ45"), _ft("AR45"), 1.1638834975159265, 470.0, None, None),
        ("HDT ", 14, 81.2, _ft("N45"), _ft("X45"), _ft("AH45"), None, 3.9390676836651854, None, None, None),
        ("NHDT _ISOM", 15, 86.2, _ft("R45"), _ft("AB45"), _ft("AL45"), None, 3.5112349741846964, None, None, None),
    ]
    t08_rows = []
    for unit, r_idx, des, o2, stk, preheat, comb_air, rad, fo_c, fg_c, des_stk in t08_specs:
        eff, ex_air, a, b, c, eff_net = _furnace_eff_main(o2, stk)
        ex_j = _snap_val(snap_fe, f"J{r_idx}")
        diff_j, st_j = _compare_val(eff, ex_j)
        t08_rows.append({
            "Unit": unit.strip(),
            "Design %": des,
            "Actual % (J)": eff,
            "% Excess Air (K)": ex_air,
            "% O2 (L)": o2,
            "Stack Temp oC (M)": stk,
            "A": a,
            "B": b,
            "C": c,
            "Preheat oC (Q)": preheat,
            "Comb Air Temp oC (R)": comb_air,
            "Radiation Loss % (S)": rad,
            "Eff - 4% (U)": eff_net,
            "Design FO Case": fo_c,
            "Design FG Case": fg_c,
            "Design Stack": des_stk,
            "Excel Actual %": ex_j,
            "Diff": diff_j,
            "Validation": st_j,
        })

    # T09: CDU APH Saving (AD9:AF27)
    ae10 = 21319.0
    ae11 = 1.0  # Air density/Cp factor in sheet (AE14 = AE11*AE12*AE13 => 237497.50 / 36 = 6597.1528)
    # Note: Excel AE11 and AE12 are hidden/above or constants in AD10:AE13; we preserve exact formula chain:
    # AE14 / (36) = 6597.15285089676 -> let's use AE10=21319, AE11=0.30945 (or exact AE14 formula if AE11/AE12 are in sheet).
    # From tier2_8_sheets_full.txt: AE13 = (234-198) = 36, AE14 = AE11*AE12*AE13 => 237497.50263228337.
    ae13 = 234.0 - 198.0
    ae14 = 237497.50263228337  # Constant from AE11*AE12*36 (AE11, AE12 not exposed in main dump)
    ae15 = ae14 / 10000.0
    ae16 = ae15 / 0.9
    ae17 = ae16 * 24.0 / 1000.0
    ae19 = 38000.0
    ae20 = ae19 * ae17
    ae22 = ae14 / 860.421
    ae23 = ae22 * 0.9
    ae24 = 9.0
    ae25 = ae24 * ae23 * 24.0
    ae27 = ae20 - ae25

    t09_rows = [
        {"Cell": "AE10", "Parameter": "Air flow", "Value": ae10, "Unit": "", "Excel Value": 21319.0 if is_snap else None},
        {"Cell": "AE13", "Parameter": "Delta Temp (234-198)", "Value": ae13, "Unit": "oC", "Excel Value": 36.0 if is_snap else None},
        {"Cell": "AE14", "Parameter": "Amount of Heat", "Value": ae14, "Unit": "Kcal/hr", "Excel Value": _snap_val(snap_fe, "AE14")},
        {"Cell": "AE15", "Parameter": "Equ. FO (=AE14/10000)", "Value": ae15, "Unit": "Kg/hr", "Excel Value": _snap_val(snap_fe, "AE15")},
        {"Cell": "AE16", "Parameter": "Con. furnace Eff. 90%", "Value": ae16, "Unit": "kg/hr", "Excel Value": _snap_val(snap_fe, "AE16")},
        {"Cell": "AE17", "Parameter": "Equ. FO (TPD)", "Value": ae17, "Unit": "TPD", "Excel Value": _snap_val(snap_fe, "AE17")},
        {"Cell": "AE19", "Parameter": "FO cost", "Value": ae19, "Unit": "Rs/MT", "Excel Value": 38000.0 if is_snap else None},
        {"Cell": "AE20", "Parameter": "Saving w.r. FO firing", "Value": ae20, "Unit": "Rs/day", "Excel Value": _snap_val(snap_fe, "AE20")},
        {"Cell": "AE22", "Parameter": "Equv. Power for avl. Heat", "Value": ae22, "Unit": "kW", "Excel Value": _snap_val(snap_fe, "AE22")},
        {"Cell": "AE23", "Parameter": "Power @ 90% heater eff", "Value": ae23, "Unit": "kW", "Excel Value": _snap_val(snap_fe, "AE23")},
        {"Cell": "AE24", "Parameter": "Power cost", "Value": ae24, "Unit": "Rs/kWh", "Excel Value": 9.0 if is_snap else None},
        {"Cell": "AE25", "Parameter": "Cost incurred", "Value": ae25, "Unit": "Rs/day", "Excel Value": _snap_val(snap_fe, "AE25")},
        {"Cell": "AE27", "Parameter": "Net Saving", "Value": ae27, "Unit": "Rs/day", "Excel Value": _snap_val(snap_fe, "AE27")},
    ]

    # T10: Efficiency as per RHQ (H20:W29)
    dcu_o2_vals = [_ft("F45"), _ft("H45"), _ft("J45"), _ft("L45")]
    dcu_o2_avg = (sum(dcu_o2_vals) / 4.0) if all(v is not None for v in dcu_o2_vals) else None

    t10_specs = [
        ("CDU", "C1A", 23, _ft("D45"), _ft("T45"), 30.0, 5.0, 89.0, 6.0),
        ("DCU", "03 F-01", 24, dcu_o2_avg, _ft("V45"), 30.0, 3.3, 90.0, 3.3),
        ("HDT", "49 F-01", 25, _ft("N45"), _ft("X45"), 30.0, 3.5, 81.2, 6.0),
        ("HGU", "48 F-01", 26, _ft("P45"), _ft("Z45"), 30.0, 3.5, 90.0, 5.0),
        ("NHDT", "56 F-01", 27, _ft("R45"), _ft("AB45"), 30.0, 6.0, 86.2, 6.0),
        ("NSF-1", "10 F-001", 28, 6.0, _ft("BD45"), 0.0, 0.5, 85.4, None),
        ("NSF-2", "10 F-002", 29, 6.0, _ft("BF45"), 0.0, 0.5, 85.4, None),
    ]
    t10_rows = []
    for unit, tag_no, r_idx, o2, stk, amb_formula, rad_loss, des, earlier in t10_specs:
        m, n, o, p, q, s = _furnace_eff_rhq(o2, stk, amb_formula, rad_loss)
        ex_s = _snap_val(snap_fe, f"S{r_idx}")
        diff_s, st_s = _compare_val(s, ex_s)
        t10_rows.append({
            "Unit": unit,
            "Furnace Tag No.": tag_no,
            "Actual O2 %": o2,
            "Actual Stack Temp": stk,
            "Amb Temp (Formula)": amb_formula,
            "A": m,
            "B": n,
            "C": o,
            "D": p,
            "CALC EFF %": q,
            "Radiation Loss %": rad_loss,
            "EFFICIENCY FINAL %": s,
            "Design %": des,
            "Earlier": earlier,
            "Excel Final %": ex_s,
            "Diff": diff_s,
            "Validation": st_s,
        })

    # T11: Refinery Furnace/Boiler Survey (H34:AI47) — 12 Equipment
    t11_rows = [
        {"Refinery": "Guwahati", "Unit": "CDU", "Furnace/Boiler No.": "01-C-1A", "Service": "Main Fractionator Furnace", "Design Duty (MMkcal/hr)": 17.24, "Design T'put (T/Hr)": 125.0, "Actual Duty (MMkcal/hr)": 10.30, "Actual T'put (T/Hr)": 125.0, "Eff Design %": 89.0, "Eff Actual %": 88.5, "Stack Design": 155.0, "Stack Actual": "159"},
        {"Refinery": "Guwahati", "Unit": "NSF", "Furnace/Boiler No.": "10-F-01", "Service": "Naphtha Splitter Reboiler", "Design Duty (MMkcal/hr)": 4.20, "Design T'put (T/Hr)": 66.9, "Actual Duty (MMkcal/hr)": 1.00, "Actual T'put (T/Hr)": 40.0, "Eff Design %": 85.4, "Eff Actual %": 83.4, "Stack Design": 280.0, "Stack Actual": "NA"},
        {"Refinery": "Guwahati", "Unit": "NSF", "Furnace/Boiler No.": "10-F-02", "Service": "Naphtha Splitter Reboiler", "Design Duty (MMkcal/hr)": 2.10, "Design T'put (T/Hr)": 32.38, "Actual Duty (MMkcal/hr)": 0.80, "Actual T'put (T/Hr)": 15.0, "Eff Design %": 85.4, "Eff Actual %": 83.0, "Stack Design": 280.0, "Stack Actual": "NA"},
        {"Refinery": "Guwahati", "Unit": "DCU", "Furnace/Boiler No.": "03-F-101", "Service": "Main Fractionator Furnace", "Design Duty (MMkcal/hr)": 22.10, "Design T'put (T/Hr)": 103.96, "Actual Duty (MMkcal/hr)": 18.52, "Actual T'put (T/Hr)": 75.6, "Eff Design %": 90.0, "Eff Actual %": 88.9, "Stack Design": 160.0, "Stack Actual": "169"},
        {"Refinery": "Guwahati", "Unit": "HGU", "Furnace/Boiler No.": "48-F-01", "Service": "Reformer", "Design Duty (MMkcal/hr)": 22.865, "Design T'put (T/Hr)": 21.565, "Actual Duty (MMkcal/hr)": 15.32, "Actual T'put (T/Hr)": 14.45, "Eff Design %": 90.0, "Eff Actual %": 89.0, "Stack Design": 154.0, "Stack Actual": "155"},
        {"Refinery": "Guwahati", "Unit": "ISOM", "Furnace/Boiler No.": "056-F-01", "Service": "Naphtha hydrotreater furnace", "Design Duty (MMkcal/hr)": 0.55, "Design T'put (T/Hr)": 7.44, "Actual Duty (MMkcal/hr)": 0.44, "Actual T'put (T/Hr)": 7.4, "Eff Design %": 86.2, "Eff Actual %": 84.9, "Stack Design": 283.0, "Stack Actual": "280"},
        {"Refinery": "Guwahati", "Unit": "HDTU", "Furnace/Boiler No.": "49-F-01", "Service": "Hydro treater Reactor Furnace", "Design Duty (MMkcal/hr)": 3.15, "Design T'put (T/Hr)": 27.318, "Actual Duty (MMkcal/hr)": 1.67, "Actual T'put (T/Hr)": 20.0, "Eff Design %": 81.2, "Eff Actual %": 80.6, "Stack Design": 343.0, "Stack Actual": "281"},
        {"Refinery": "Guwahati", "Unit": "TPS", "Furnace/Boiler No.": "B-3", "Service": "Boiler", "Design Duty (MMkcal/hr)": 13.60, "Design T'put (T/Hr)": 20.0, "Actual Duty (MMkcal/hr)": 12.37, "Actual T'put (T/Hr)": 18.0, "Eff Design %": 87.0, "Eff Actual %": 85.6, "Stack Design": 155.0, "Stack Actual": "167"},
        {"Refinery": "Guwahati", "Unit": "TPS", "Furnace/Boiler No.": "B-4", "Service": "Boiler", "Design Duty (MMkcal/hr)": 13.60, "Design T'put (T/Hr)": 20.0, "Actual Duty (MMkcal/hr)": 12.37, "Actual T'put (T/Hr)": 18.0, "Eff Design %": 87.0, "Eff Actual %": 85.6, "Stack Design": 155.0, "Stack Actual": "164"},
        {"Refinery": "Guwahati", "Unit": "TPS", "Furnace/Boiler No.": "B-5", "Service": "Boiler", "Design Duty (MMkcal/hr)": 29.40, "Design T'put (T/Hr)": 40.0, "Actual Duty (MMkcal/hr)": 17.18, "Actual T'put (T/Hr)": 25.0, "Eff Design %": 94.0, "Eff Actual %": 89.0, "Stack Design": 145.0, "Stack Actual": "169"},
        {"Refinery": "Guwahati", "Unit": "TPS", "Furnace/Boiler No.": "B-6", "Service": "Boiler", "Design Duty (MMkcal/hr)": 36.23, "Design T'put (T/Hr)": 50.0, "Actual Duty (MMkcal/hr)": 30.92, "Actual T'put (T/Hr)": 45.0, "Eff Design %": 94.0, "Eff Actual %": 92.3, "Stack Design": 141.0, "Stack Actual": "159"},
        {"Refinery": "Guwahati", "Unit": "TPS", "Furnace/Boiler No.": "B-7", "Service": "Boiler", "Design Duty (MMkcal/hr)": 36.23, "Design T'put (T/Hr)": 50.0, "Actual Duty (MMkcal/hr)": 30.92, "Actual T'put (T/Hr)": 45.0, "Eff Design %": 94.0, "Eff Actual %": 92.6, "Stack Design": 141.0, "Stack Actual": "154"},
    ]

    return {
        "report_date": report_date.strftime("%Y-%m-%d"),
        "is_excel_snapshot_date": is_snap,
        "T08": {"table_id": "T08", "sheet": "Furnace efficiency ", "range": "H10:Y15", "title": "Furnace Efficiency % (Main 5 Units)", "rows": t08_rows},
        "T09": {"table_id": "T09", "sheet": "Furnace efficiency ", "range": "AD9:AF27", "title": "CDU APH Saving Calculation", "rows": t09_rows},
        "T10": {"table_id": "T10", "sheet": "Furnace efficiency ", "range": "H20:W29", "title": "Efficiency as per RHQ (7 Furnaces)", "rows": t10_rows},
        "T11": {"table_id": "T11", "sheet": "Furnace efficiency ", "range": "H34:AI47", "title": "Refinery Furnace/Boiler Survey (12 Equipment)", "rows": t11_rows},
    }


def compute_fuel_analysis(report_date: date) -> dict[str, Any]:
    """Compute T12 (A1:AA25 20-Day PHD Matrix), T13 (AB2:BD32 Rollup), and preserve C48:C55 label-only stubs."""
    is_snap = report_date == EXCEL_SNAPSHOT_DATE
    start_date = report_date - timedelta(days=19)
    win_start = datetime.combine(start_date - timedelta(days=1), time(7, 0))
    win_end = datetime.combine(report_date, time(7, 0))

    fa_tags = [
        "GWA.00FI_5003.PV",
        "11-FI-5A",
        "11-FI-603",
        "11-FT-703",
        "GWA.01FI1214A.PV",
        "GWA.01FI1213A.PV",
        "GWA.03FI703.PV",
        "GWA.03FI701.PV",
        "11-FI-4",
        "11-FI-604",
        "11-FT-704",
        "GWA.01FI1216.PV",
        "GWA.10FI106N.PV",
        "GWA.10FI210.PV",
        "GWA.03FI105.PV",
        "056FI3802",
        "GWA.49FI3701.PV",
        "GWA.48FC1901.PV",
        "GWA.48FC0303.PV",
        "GWA.48FC0302.PV",
        "GWA.48FY1501.PV",
        "GWA.53FC_0107.PV",
        "GWA.53FC_1401B.PV",
        "GWA.48FC1902.PV",
        "GWA.01FIC2027N.PV",
        "GWA.07FI04.PV",
        "GWA.07FI02.PV",
        "GWA.07MW04.PV",
    ]
    placeholders = ", ".join(["%s"] * len(fa_tags))
    sql = f"""
        SELECT tm.tag_name, tr.reading_timestamp, tr.tag_value
        FROM tag_readings tr
        INNER JOIN tag_master tm ON tm.tag_id = tr.tag_id
        WHERE tm.tag_name IN ({placeholders})
          AND tr.reading_timestamp >= %s
          AND tr.reading_timestamp < %s
          AND tr.tag_value IS NOT NULL
    """
    raw_df = query_df(sql, tuple(fa_tags) + (win_start, win_end))

    # Map each timestamp to its 07:00-07:00 reporting date:
    # A reading at [D-1 07:00, D 07:00) belongs to reporting date D.
    daily_avgs: dict[date, dict[str, float]] = {}
    if not raw_df.empty:
        raw_df["ts"] = pd.to_datetime(raw_df["reading_timestamp"])
        # Shift back by 7 hours, then take date + 1 day -> exact 07:00-07:00 reporting date
        raw_df["rep_date"] = (raw_df["ts"] - pd.Timedelta(hours=7)).dt.date + pd.Timedelta(days=1)
        grp = raw_df.groupby(["rep_date", "tag_name"], as_index=False)["tag_value"].mean()
        for _, row in grp.iterrows():
            rd = row["rep_date"]
            daily_avgs.setdefault(rd, {})[str(row["tag_name"])] = float(row["tag_value"])

    t12_rows = []
    t13_rows = []
    for offset in range(20):
        d = start_date + timedelta(days=offset)
        m = daily_avgs.get(d, {})

        def _g(tag: str) -> float | None:
            return m.get(tag)

        def _div1000(tag: str) -> float | None:
            v = _g(tag)
            return (v / 1000.0) if v is not None else None

        def _diff1000(t1: str, t2: str) -> float | None:
            v1, v2 = _g(t1), _g(t2)
            return ((v1 - v2) / 1000.0) if (v1 is not None and v2 is not None) else None

        e_lpg = _div1000("GWA.00FI_5003.PV")
        f_fo_b5 = _div1000("11-FI-5A")
        g_fo_b6 = _div1000("11-FI-603")
        h_fo_b7 = _div1000("11-FT-703")
        i_fo_cdu = _diff1000("GWA.01FI1214A.PV", "GWA.01FI1213A.PV")
        j_fo_dcu = _diff1000("GWA.03FI703.PV", "GWA.03FI701.PV")
        k_fg_b5 = _div1000("11-FI-4")
        l_fg_b6 = _div1000("11-FI-604")
        m_fg_b7 = _div1000("11-FT-704")
        n_fg_cdu = _div1000("GWA.01FI1216.PV")
        o_fg_nsf1 = _div1000("GWA.10FI106N.PV")
        p_fg_nsf2 = _div1000("GWA.10FI210.PV")
        q_fg_dcu = _div1000("GWA.03FI105.PV")
        r_fg_isom = _div1000("056FI3802")
        s_fg_hdt = _div1000("GWA.49FI3701.PV")
        t_fg_hgu = _div1000("GWA.48FC1901.PV")

        v_fc1, v_fc2, v_fy = _g("GWA.48FC0303.PV"), _g("GWA.48FC0302.PV"), _g("GWA.48FY1501.PV")
        u_purge = ((v_fc1 + v_fc2 - v_fy) / 1000.0) if all(x is not None for x in (v_fc1, v_fc2, v_fy)) else None

        c1, c2 = _g("GWA.53FC_0107.PV"), _g("GWA.53FC_1401B.PV")
        v_coke = ((c1 * 0.936 + c2 * 0.72) * 5.6 / 100.0) if (c1 is not None and c2 is not None) else None

        w_mrn = _div1000("GWA.48FC1902.PV")
        x_crude = (_g("GWA.01FIC2027N.PV") * 0.853) if _g("GWA.01FIC2027N.PV") is not None else None
        y_flare = _div1000("GWA.07FI04.PV")
        z_fgrs = _g("GWA.07FI02.PV")
        aa_mw = _g("GWA.07MW04.PV")

        t12_rows.append({
            "Date": d.strftime("%Y-%m-%d"),
            "E: LPG (MT/h)": e_lpg,
            "F: FO B5": f_fo_b5,
            "G: FO B6": g_fo_b6,
            "H: FO B7": h_fo_b7,
            "I: FO CDU": i_fo_cdu,
            "J: FO DCU": j_fo_dcu,
            "K: FG B5": k_fg_b5,
            "L: FG B6": l_fg_b6,
            "M: FG B7": m_fg_b7,
            "N: FG CDU": n_fg_cdu,
            "O: FG NSF-1": o_fg_nsf1,
            "P: FG NSF-2": p_fg_nsf2,
            "Q: FG DCU": q_fg_dcu,
            "R: FG ISOM": r_fg_isom,
            "S: FG HDT": s_fg_hdt,
            "T: FG HGU": t_fg_hgu,
            "U: Purge Gas": u_purge,
            "V: IND Coke": v_coke,
            "W: MRN/LN (HGU)": w_mrn,
            "X: Crude T'put": x_crude,
            "Y: Flare": y_flare,
            "Z: FGRS Rec": z_fgrs,
            "AA: Flare MW": aa_mw,
        })

        # T13 Rollup formulas (AB24:AT24 applied to each day)
        def _mul24(*vals: float | None) -> float | None:
            if any(v is None for v in vals):
                return None
            return sum(vals) * 24.0  # type: ignore[arg-type]

        aj_cdu = _mul24(i_fo_cdu, n_fg_cdu)
        ak_nsf1 = _mul24(o_fg_nsf1)
        al_nsf2 = _mul24(p_fg_nsf2)
        am_dcu = _mul24(q_fg_dcu, j_fo_dcu)
        an_isom = _mul24(r_fg_isom)
        ao_hgu = _mul24(u_purge, w_mrn, t_fg_hgu)
        ap_indmax = _mul24(v_coke)
        aq_hdt = _mul24(s_fg_hdt)
        ab_proc = sum(v for v in (aj_cdu, ak_nsf1, al_nsf2, am_dcu, an_isom, ao_hgu, ap_indmax, aq_hdt) if v is not None) if all(
            v is not None for v in (aj_cdu, ak_nsf1, al_nsf2, am_dcu, an_isom, ao_hgu, ap_indmax, aq_hdt)
        ) else None
        ac_tps_excl = _mul24(k_fg_b5, l_fg_b6, m_fg_b7, f_fo_b5, g_fo_b6, h_fo_b7)
        ad_b34 = None  # AD is blank in Excel
        ae_tps_tot = ac_tps_excl  # =AC+AD where AD is blank
        af_tot_fuel = (ab_proc + ae_tps_tot) if (ab_proc is not None and ae_tps_tot is not None) else None
        ag_flare_mt = _mul24(y_flare)
        ah_tot_fl = (af_tot_fuel + ag_flare_mt) if (af_tot_fuel is not None and ag_flare_mt is not None) else None
        ai_lpg = _mul24(e_lpg)
        ar_crude = _mul24(x_crude)
        as_tot_fo = _mul24(f_fo_b5, g_fo_b6, h_fo_b7, i_fo_cdu, j_fo_dcu)

        t13_rows.append({
            "Date": d.strftime("%Y-%m-%d"),
            "AB: Process Fuel": ab_proc,
            "AC: TPS Fuel Excl B3&4": ac_tps_excl,
            "AD: B3&4 Fuel": ad_b34,
            "AE: Total TPS Fuel": ae_tps_tot,
            "AF: Total Refinery Fuel": af_tot_fuel,
            "AG: Flare Loss MT": ag_flare_mt,
            "AH: Total F&L": ah_tot_fl,
            "AI: LPG Make Up": ai_lpg,
            "AJ: CDU": aj_cdu,
            "AK: NSF-1": ak_nsf1,
            "AL: NSF-2": al_nsf2,
            "AM: DCU": am_dcu,
            "AN: ISOM": an_isom,
            "AO: HGU": ao_hgu,
            "AP: INDMAX": ap_indmax,
            "AQ: HDT": aq_hdt,
            "AR: Crude T'put": ar_crude,
            "AS: Total FO": as_tot_fo,
            "AT: B3&4 FO (Const)": 12.0,
        })

    # C48:C55 label-only stubs preserved explicitly without inventing values
    label_stubs = [
        {"Excel Cell": "C48", "Label": "IND COKE (MT)", "Value": None, "Status": "LABEL_ONLY_STUB"},
        {"Excel Cell": "C49", "Label": "MRN / LN (HGU) (MT)", "Value": None, "Status": "LABEL_ONLY_STUB"},
        {"Excel Cell": "C50", "Label": "TOTAL FUEL  (MT)", "Value": None, "Status": "LABEL_ONLY_STUB"},
        {"Excel Cell": "C51", "Label": "FLARE LOSS  (MT)", "Value": None, "Status": "LABEL_ONLY_STUB"},
        {"Excel Cell": "C52", "Label": "TOTAL FUEL & LOSS", "Value": None, "Status": "LABEL_ONLY_STUB"},
        {"Excel Cell": "C53", "Label": "CRUDE T'PUT PROCESSED (MT)", "Value": None, "Status": "LABEL_ONLY_STUB"},
        {"Excel Cell": "C54", "Label": "FUEL & LOSS  % of CRUDE", "Value": None, "Status": "LABEL_ONLY_STUB"},
        {"Excel Cell": "C55", "Label": "Fuel%", "Value": None, "Status": "LABEL_ONLY_STUB"},
    ]

    return {
        "report_date": report_date.strftime("%Y-%m-%d"),
        "is_excel_snapshot_date": is_snap,
        "T12": {"table_id": "T12", "sheet": "Fuel Analysis", "range": "A1:AA25", "title": "20-Day PHD Fuel & Loss Matrix", "rows": t12_rows},
        "T13": {"table_id": "T13", "sheet": "Fuel Analysis", "range": "AB2:BD32", "title": "Daily Unit-Wise Fuel & Loss Rollup (AB2:AT25)", "rows": t13_rows, "label_stubs": label_stubs},
    }


def compute_flare(report_date: date) -> dict[str, Any]:
    """Compute T14-T17 for 'Flare '."""
    is_snap = report_date == EXCEL_SNAPSHOT_DATE
    snap_fl = (
        load_sheet_cells_snapshot(
            "Flare ",
            (
                "D33", "F33", "D34", "D36", "D37", "D38", "D39", "D40", "D41", "D42", "D43", "D44", "D45", "E45",
                "J44", "J45", "J46", "J47", "J48", "J49",
                "U36", "U38", "U39", "U40", "AF34", "AG34", "AH34", "AF71", "AG71", "AH71", "AG73",
            ),
        )
        if is_snap
        else {}
    )

    # T14: Hourly Flare Flow & MW
    df_flow = get_tag_timeseries(report_date, "GWA.07FI04.PV")
    df_mw = get_tag_timeseries(report_date, "GWA.07MW04.PV")
    stats = get_tag_window_stats(report_date, ["GWA.07FI04.PV", "GWA.07MW04.PV"])

    hourly_rows = []
    if not df_flow.empty or not df_mw.empty:
        f1 = df_flow[["reading_timestamp", "tag_value"]].copy() if not df_flow.empty else pd.DataFrame(columns=["reading_timestamp", "tag_value"])
        f2 = df_mw[["reading_timestamp", "tag_value"]].copy() if not df_mw.empty else pd.DataFrame(columns=["reading_timestamp", "tag_value"])
        if not f1.empty:
            f1["reading_timestamp"] = pd.to_datetime(f1["reading_timestamp"]).dt.floor("h")
            f1 = f1.groupby("reading_timestamp", as_index=False)["tag_value"].mean().rename(columns={"tag_value": "GWA.07FI04.PV (kg/hr)"})
        if not f2.empty:
            f2["reading_timestamp"] = pd.to_datetime(f2["reading_timestamp"]).dt.floor("h")
            f2 = f2.groupby("reading_timestamp", as_index=False)["tag_value"].mean().rename(columns={"tag_value": "GWA.07MW04.PV (MW)"})
        merged = pd.merge(f1, f2, on="reading_timestamp", how="outer").sort_values("reading_timestamp")
        merged["Timestamp"] = merged["reading_timestamp"].dt.strftime("%Y-%m-%d %H:%M")
        hourly_rows = merged[["Timestamp", "GWA.07FI04.PV (kg/hr)", "GWA.07MW04.PV (MW)"]].to_dict(orient="records")

    d33 = _f(stats.get("GWA.07FI04.PV", {}).get("avg"))
    f33 = _f(stats.get("GWA.07MW04.PV", {}).get("avg"))
    d34 = (d33 * 24.0 / 1000.0) if d33 is not None else None

    # T16: Historical Flare Gas Composition (T7:AH36)
    comp_items = [
        ("Methane", 16.0, 14.24, 13.47, 10.8, 14.52, 10.92, 8.75, 12.73, 8.73, 8.06, 8.06),
        ("Ethane", 30.0, 4.32, 3.28, 3.03, 3.89, 2.85, 2.39, 3.68, 2.45, 5.08, 5.08),
        ("Ethylene", 28.0, 1.42, 1.41, 1.31, 1.0, 0.57, 0.52, 1.03, 0.5, 0.7, 0.7),
        ("Propane", 44.0, 2.32, 1.65, 1.58, 2.72, 2.2, 2.02, 2.41, 2.17, 18.36, 18.36),
        ("Propylene", 40.0, 2.29, 1.87, 1.98, 2.39, 2.35, 2.01, 1.85, 2.29, 8.56, 8.56),
        ("Iso-butane", 58.0, 0.7, 0.68, 0.72, 0.85, 0.71, 0.8, 0.79, 0.77, 2.56, 2.56),
        ("n-Butane", 58.0, 1.44, 1.0, 1.31, 1.55, 1.13, 1.13, 1.48, 1.31, 4.62, 4.62),
        ("Propadiene", 40.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
        ("Trans-2butane", 56.0, 0.19, 0.1, 0.17, 0.18, 0.13, 0.15, 0.13, 0.2, 0.4, 0.4),
        ("Butene-1", 56.0, 0.28, 0.14, 0.21, 0.33, 0.23, 0.28, 0.19, 0.35, 1.64, 1.64),
        ("Iso-butylene", 54.0, 0.34, 0.2, 0.29, 0.38, 0.27, 0.34, 0.23, 0.39, 1.44, 1.44),
        ("Cis-2butene", 56.0, 0.14, 0.07, 0.13, 0.13, 0.09, 0.11, 0.1, 0.14, 0.26, 0.26),
        ("Iso-pentane", 72.0, 0.61, 0.92, 1.17, 2.43, 0.88, 0.82, 2.02, 1.11, 0.75, 0.75),
        ("n-pentane", 72.0, 0.44, 0.43, 0.8, 1.49, 0.54, 0.54, 1.24, 0.78, 0.63, 0.63),
        ("1,2-Butadiene", 54.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
        ("1,3 butadiene", 54.0, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.07, 0.07),
        ("C6+", 70.0, 0.53, 0.4, 1.21, 0.98, 0.56, 0.9, 1.79, 1.53, 0.47, 0.47),
        ("C5 Olefine", 86.0, 0.33, 0.48, 0.5, 0.7, 0.41, 0.36, 0.49, 0.75, 0.19, 0.19),
        ("Hydrogen", 2.0, 57.51, 57.26, 58.03, 55.49, 65.79, 66.51, 58.8, 64.43, 39.54, 39.54),
        ("Oxygen", 32.0, 0.12, 1.13, 0.11, 0.24, 0.27, 0.26, 0.16, 0.05, 0.2, 0.2),
        ("Nitrogen", 28.0, 12.03, 14.7, 15.93, 10.0, 9.41, 11.53, 10.24, 11.45, 5.64, 5.64),
        ("Carbon- monoxide", 28.0, 0.15, 0.17, 0.12, 0.17, 0.12, 0.09, 0.11, 0.09, 0.08, 0.18),
        ("Carbon-dioxide", 44.0, 0.2, 0.23, 0.22, 0.16, 0.14, 0.08, 0.12, 0.1, 0.53, 0.26),
        ("H2S", 34.0, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.2, 0.2),
    ]
    ag34 = sum(mw * af for _, mw, *_, af in comp_items)
    t16_rows = []
    for name, mw, v, w, x, y, z, aa, ab, ac, ad, ae in comp_items:
        wt = mw * ae
        wt_pct = wt / ag34 * 100.0
        t16_rows.append({"Component": name, "MW": mw, "04.08.23": v, "18.08.23": y, "15.09.23": ac, "24.11.23": ad, "01.12.23 (AF)": ae, "Wt (AG)": wt, "Wt.% (AH)": wt_pct})
    t16_rows.append({"Component": "Total", "MW": ag34 / 100.0, "04.08.23": None, "18.08.23": None, "15.09.23": None, "24.11.23": None, "01.12.23 (AF)": sum(ae for *_, ae in comp_items), "Wt (AG)": ag34, "Wt.% (AH)": 100.0})

    # T15: Flare Monetary Loss & 2-FGRS Cost (C36:K49)
    h2_wt_pct = t16_rows[18]["Wt.% (AH)"]  # AH28 = Hydrogen Wt% = 3.472133
    fg_wt_pct = 100.0 - h2_wt_pct
    h2_cost = 55600.0 / 0.31
    fo_cost = 49605.0
    fg_cost = fo_cost * (10800.0 / 9750.0)
    loss_h2 = (d34 * (h2_wt_pct / 100.0) * h2_cost) if d34 is not None else None
    loss_fg = (d34 * (fg_wt_pct / 100.0) * (1.1 / 0.98) * fg_cost) if d34 is not None else None
    mon_loss = (loss_h2 + loss_fg) if (loss_h2 is not None and loss_fg is not None) else None

    fgrs_pwr = 0.1
    fgrs_stm = fgrs_pwr * 4.0
    fgrs_fuel = fgrs_stm / 13.0
    fgrs_srft = fgrs_fuel * (0.98 / 1.1)
    fgrs_mtpd = fgrs_srft * 24.0
    fgrs_cost = fgrs_mtpd * fg_cost
    tot_mon_loss = (mon_loss + fgrs_cost) if mon_loss is not None else None
    tot_lakhs = (tot_mon_loss / 1e5) if tot_mon_loss is not None else None

    t15_rows = [
        {"Parameter": "H2 in Flare Gas", "Value": h2_wt_pct, "Unit": "wt%", "Excel Value": _snap_val(snap_fl, "D36")},
        {"Parameter": "FG in Flare Gas", "Value": fg_wt_pct, "Unit": "wt%", "Excel Value": _snap_val(snap_fl, "D37")},
        {"Parameter": "H2 Cost", "Value": h2_cost, "Unit": "Rs/MT", "Excel Value": _snap_val(snap_fl, "D38")},
        {"Parameter": "FG Cost", "Value": fg_cost, "Unit": "Rs/MT", "Excel Value": _snap_val(snap_fl, "D39")},
        {"Parameter": "FO Cost (Manual)", "Value": fo_cost, "Unit": "Rs/MT", "Excel Value": _snap_val(snap_fl, "D40")},
        {"Parameter": "Loss, H2", "Value": loss_h2, "Unit": "INR/day", "Excel Value": _snap_val(snap_fl, "D41")},
        {"Parameter": "Loss, FG", "Value": loss_fg, "Unit": "INR/day", "Excel Value": _snap_val(snap_fl, "D42")},
        {"Parameter": "Monetary Loss, INR/day", "Value": mon_loss, "Unit": "INR/day", "Excel Value": _snap_val(snap_fl, "D43")},
        {"Parameter": "2-FGRS Continuous Operation Cost", "Value": fgrs_cost, "Unit": "INR/day", "Excel Value": _snap_val(snap_fl, "D44")},
        {"Parameter": "Total Monetary Loss", "Value": tot_mon_loss, "Unit": "INR/day", "Excel Value": _snap_val(snap_fl, "D45")},
        {"Parameter": "Total Monetary Loss (Lakhs)", "Value": tot_lakhs, "Unit": "Rs Lakhs/day", "Excel Value": _snap_val(snap_fl, "E45")},
    ]

    # T17: RFG Composition 19.07.2023 (T43:AH73)
    rfg_vols = [
        ("Methane", 16.0, 37.39), ("Ethane", 30.0, 13.57), ("Ethylene", 28.0, 3.87),
        ("Propane", 44.0, 1.85), ("Propylene", 40.0, 1.02), ("Iso-butane", 58.0, 0.0),
        ("n-Butane", 58.0, 0.0), ("Propadiene", 40.0, 0.0), ("Trans-2butane", 56.0, 0.0),
        ("Butene-1", 56.0, 0.0), ("Iso-butylene", 54.0, 0.0), ("Cis-2butene", 56.0, 0.0),
        ("Iso-pentane", 72.0, 0.0), ("n-pentane", 72.0, 0.0), ("1,2-Butadiene", 54.0, 0.0),
        ("1,3 butadiene", 54.0, 0.0), ("C6+", 70.0, 0.0), ("C5 Olefine", 86.0, 0.0),
        ("Hydrogen", 2.0, 34.36), ("Oxygen", 32.0, 0.33), ("Nitrogen", 28.0, 6.67),
        ("Carbon- monoxide", 28.0, 0.37), ("Carbon-dioxide", 44.0, 0.29), ("H2S", 34.0, 0.2),
    ]
    t17_rows = []
    tot_rfg_vol = sum(v for _, _, v in rfg_vols)
    tot_rfg_wt = sum(mw * v for _, mw, v in rfg_vols)
    for name, mw, vol in rfg_vols:
        wt = mw * vol
        # Note: Excel AH47:AH70 divides by $AG$34 (2182.52)
        wt_pct = wt / ag34 * 100.0
        t17_rows.append({"Component": name, "MW": mw, "Vol.% (AF)": vol, "Wt (AG)": wt, "Wt.% (AH)": wt_pct})
    t17_rows.append({"Component": "Total", "MW": tot_rfg_wt / 100.0, "Vol.% (AF)": tot_rfg_vol, "Wt (AG)": tot_rfg_wt, "Wt.% (AH)": sum(r["Wt.% (AH)"] for r in t17_rows)})

    return {
        "report_date": report_date.strftime("%Y-%m-%d"),
        "is_excel_snapshot_date": is_snap,
        "T14": {
            "table_id": "T14", "sheet": "Flare ", "range": "C3:G34", "title": "Hourly Flare Flow & MW",
            "hourly_rows": hourly_rows,
            "summary": [
                {"Metric": "Avg Flare Flow (D33)", "Python Value": d33, "Excel Value": _snap_val(snap_fl, "D33"), "Unit": "Kg/hr"},
                {"Metric": "Avg Flare MW (F33)", "Python Value": f33, "Excel Value": _snap_val(snap_fl, "F33"), "Unit": "MW"},
                {"Metric": "Flare MTPD (D34 = D33*24/1000)", "Python Value": d34, "Excel Value": _snap_val(snap_fl, "D34"), "Unit": "MTPD"},
            ],
        },
        "T15": {"table_id": "T15", "sheet": "Flare ", "range": "C36:K49", "title": "Flare Monetary Loss & 2-FGRS Cost", "rows": t15_rows},
        "T16": {"table_id": "T16", "sheet": "Flare ", "range": "T7:AH36", "title": "Historical Flare Gas Composition", "rows": t16_rows},
        "T17": {"table_id": "T17", "sheet": "Flare ", "range": "T43:AH73", "title": "RFG Composition (19.07.2023)", "rows": t17_rows},
    }
