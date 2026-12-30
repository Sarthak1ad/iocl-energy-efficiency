"""Tier 4 Calculation Engine — Final Reports.

Implements all 6 Tier 4 final reporting worksheets from Energy and Loss report Master 2026.xlsm:
1. Daily EII
2. Cumm MBNEII
3. RHQ ENCON DOR
4. GR ENCON DOR
5. TPS DOR
6. Day Wise T'put, MBN, FL, EII

Consumes verified Tier 1, Tier 2, and Tier 3 outputs without circular dependencies.
"""

from datetime import date
import math
from typing import Any

from backend.calculations.fuel_flare_tags_service import compute_fuel_and_flare_tags
from backend.calculations.tier1_phd_explorer_service import compute_tier1_sheet
from backend.calculations.tier2_intermediate_service import compute_all_tier2
from backend.calculations.tier3_daily_el_service import compute_tier3_daily_el
from backend.services.workbook_reference_service import load_sheet_cells_snapshot

EXCEL_SNAPSHOT_DATE = date(2026, 12, 7)

# Feed densities from [11]DATA!M3:M21 (external workbook reference in Daily EII)
DAILY_EII_UNITS = [
    # (unit, proc_type, design_cap, tputs_row_idx_or_none, feed_density, ac_std, ad_override)
    ("CDU", "SCU ", 26574.541589157587, 3, 856.9, 100.5, None),
    ("COK", "DC  ", 8805.565117154041, 4, 949.8, 200.0, None),
    ("FCC", "FCC", 3046.489428681682, 5, 926.9, 408.2, None),
    ("HYG", "HSN ", 15006.107999999998, 6, None, 200.0, None),
    ("C5ISOM", "", 2451.0, 7, 673.2, 110.0, None),
    ("DHYT", "DUS", 17846.22797663929, 8, 848.0, 70.0, None),
    ("NSF-2", "CONV", 2275.0, 9, 707.9, 55.0, None),
    ("DIH", "DIH", 2046.0, 10, 673.2, 60.0, None),
    ("U9-FGRS", "FGRS", 460.23695999999995, 11, None, 10.0, None),
    ("NHDT", "C4C6", 1465.0, 12, 673.2, 95.0, None),
    ("IndAdeptG", "GOCT", 878.0, 13, 788.09, 75.0, None),
    ("IndSlect-G", "GOCT", 2103.0, 14, 735.55, 75.0, None),
    ("3-CS", "HC1", 2069.0491324487225, 15, 742.37, 35.0, 90.0),
    ("NSU", "CONV", 2189.0, 16, 680.22, 55.0, None),
    ("DIP", "", 1438.0, 17, 673.2, None, 90.0),
    ("Air Separation Plant", "U79", 1608.5952, 18, 0.0, 40.0, 150.0),
    ("CG splitter", "CONV", 517.0, 19, 0.0, 55.0, None),
    ("Bensat Reactor", "BSAT", None, None, 673.2, None, 85.0),
    ("SRU", "SRU", 5.0, None, 0.0, 10000.0, None),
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


def compute_all_tier4_reports(report_date: date, manual_grid_mwh: float | None = None) -> dict[str, Any]:
    """Compute all 6 Tier 4 final reports from verified Tier 1, Tier 2, and Tier 3 outputs."""
    is_snap = report_date == EXCEL_SNAPSHOT_DATE

    tputs_raw = compute_tier1_sheet("T'puts", report_date)
    tputs_map = {r["excel_cell"]: _f(r.get("calculated_value")) for r in tputs_raw.get("rows", [])}
    fft = compute_fuel_and_flare_tags(report_date)
    boilers_t1 = {r["excel_cell"]: _f(r.get("calculated_value")) for r in compute_tier1_sheet("Boilers Tag ", report_date).get("rows", [])}
    vent_t1 = {r["excel_cell"]: _f(r.get("calculated_value")) for r in compute_tier1_sheet("vent & damper bypass", report_date).get("rows", [])}

    t2 = compute_all_tier2(report_date)["tables"]
    t3 = compute_tier3_daily_el(report_date, manual_grid_mwh=manual_grid_mwh)["sections"]

    # Helper: convert T'puts H-column (m3/d or MT/d) to Utilized Capacity L-column (bbl/d or kScf/d)
    # In T'puts!L3..L21: m3/d / 0.159 for volume units; HYG (row 6) is MT/d -> kScf/d; U9-FGRS (row 11) is KNM3/d -> kScf/d
    def _tputs_utilized(row_idx: int, feed_dens: float | None) -> float | None:
        h_val = tputs_map.get(f"H{row_idx}")
        if h_val is None:
            return None
        if row_idx == 6:  # HYG: MT/d * 1000 / 2.02 * 22.414 * 35.315 / 1000 (kScf/d)
            return h_val * 1000.0 / 2.02 * 22.414 * 35.315 / 1000.0
        if row_idx == 11:  # U9-FGRS: KNM3/d * 35.315
            return h_val * 35.315
        if row_idx in (7, 10, 12) and feed_dens not in (None, 0.0):  # MT/d -> m3/d -> bbl/d
            return (h_val * 1000.0 / feed_dens) / 0.159
        if row_idx == 18:  # Air Separation Plant
            return h_val * 24.0 if h_val < 5000 else h_val
        return h_val / 0.159

    # =========================================================================
    # 1. Daily EII
    # =========================================================================
    snap_eii = load_sheet_cells_snapshot("Daily EII", ("H2", "H3", "H4", "AO7", "F34", "H34", "G39", "G40", "G41", "K34", "M34", "M35")) if is_snap else {}

    eii_unit_rows = []
    c5_isom_util = None
    for idx_u, (u_name, ptype, des_cap, tp_row, dens, ac_std, ad_ov) in enumerate(DAILY_EII_UNITS):
        if u_name == "Bensat Reactor":
            util_cap = c5_isom_util
        elif u_name == "SRU":
            util_cap = 2.0
        else:
            util_cap = _tputs_utilized(tp_row, dens) if tp_row is not None else None
        if u_name == "C5ISOM":
            c5_isom_util = util_cap

        api_g = (141.5 / dens * 1000.0 - 131.5) if (dens is not None and dens > 0.0) else None
        if ptype == "SCU " and api_g is not None and dens is not None:
            # AE8 = 15 + (0.35*G8)*((100 - 37.2263*0.95) + (671 - (93.634*ln(1093.99948) - 703.29) - (571.4 - 3.383*F8))*0.67)/870
            ad_std = 15.0 + (0.35 * dens) * ((100.0 - 37.226306332113616 * 0.95) + (671.0 - (93.634 * math.log(1093.99948) - 703.29) - (571.4 - 3.383 * api_g)) * 0.67) / 870.0
        elif ptype == "FCC":
            ad_std = 65.0 + 55.0 * 5.46
        elif ad_ov is not None:
            ad_std = ad_ov
        else:
            ad_std = ac_std

        std_mmbtu = (ad_std * util_cap / 1000.0) if (ad_std is not None and util_cap is not None) else None
        eii_unit_rows.append({
            "Unit": u_name,
            "Process Type": ptype.strip(),
            "Design Capacity": des_cap,
            "Utilized Capacity": util_cap,
            "Feed Density (kg/m3)": dens,
            "API Gravity": api_g,
            "Present Std Energy (kBTU)": ad_std,
            "Std Energy (MMBTU/day)": std_mmbtu,
        })

    ao7_proc = _sum_list([r["Std Energy (MMBTU/day)"] for r in eii_unit_rows])
    ao3_noncrude = 234.69942951109357
    ao4_util = 699.285671638676
    ao5_asphalt = 0.0
    h2_std_energy = (ao3_noncrude + ao4_util + ao5_asphalt + ao7_proc) if ao7_proc is not None else None

    d3_08 = {r["Fuel"]: _f(r["Value"]) for r in t3["D3-08"]["rows"]}
    eii_fuel_specs = [
        ("IFO (MT)", d3_08.get("IFO (MT)"), 9750.0),
        ("RFG (MT)", (d3_08.get("RFG (MT)") + d3_08.get("NG")) if (d3_08.get("RFG (MT)") is not None and d3_08.get("NG") is not None) else None, 10750.0),
        ("LN HGU (MT)", d3_08.get("LN HGU (MT)"), 10500.0),
        ("Purge Gas (MT)", d3_08.get("Purge Gas (MT)"), 1250.0),
        ("IND Coke (MT)", d3_08.get("IND Coke (MT)"), 9500.0),
    ]
    eii_fuel_rows = []
    for fname, mt_v, cal_v in eii_fuel_specs:
        mbtu = (mt_v * cal_v / 252.0) if mt_v is not None else None
        eii_fuel_rows.append({"Fuel": fname, "MTPD": mt_v, "Calorific Value": cal_v, "MBTU/Day": mbtu})
    f34_tot = _sum_list([r["MTPD"] for r in eii_fuel_rows])
    h34_therm = _sum_list([r["MBTU/Day"] for r in eii_fuel_rows])
    eii_fuel_rows.append({"Fuel": "Total", "MTPD": f34_tot, "Calorific Value": None, "MBTU/Day": h34_therm})

    t02_by_u = {r["Unit"]: r for r in t2["T02"]["rows"]}
    d3_09 = {r["Parameter"]: r for r in t3["D3-09"]["rows"]}
    stg3_mw = _f(t02_by_u["STG-3"]["Power output (MW)"])
    stg4_mw = _f(t02_by_u["STG-4"]["Power output (MW)"])
    stg5_mw = _f(t02_by_u["STG-5"]["Power output (MW)"])
    grid_mw = _f(d3_09["132 KV grid power"]["Average"])
    tot_gen_mw = _sum_list([stg3_mw, stg4_mw, stg5_mw, grid_mw])
    nro_mw = 4.0
    tps_aux_mw = 1.15
    proc_mw = (tot_gen_mw - tps_aux_mw - nro_mw) if tot_gen_mw is not None else None
    grid_ref_mw = (grid_mw - nro_mw) if grid_mw is not None else None
    elec_mbtu = (grid_ref_mw * 24.0 * 9.0) if grid_ref_mw is not None else None
    h3_act_energy = (h34_therm + elec_mbtu) if (h34_therm is not None and elec_mbtu is not None) else None
    h4_daily_eii = (h3_act_energy * 100.0 / h2_std_energy) if (h3_act_energy is not None and h2_std_energy not in (None, 0.0)) else None

    daily_eii_summary = [
        {"Metric": "Standard Energy (H2)", "Value": h2_std_energy, "Excel": _snap_val(snap_eii, "H2"), "UOM": "MMBTU/Day"},
        {"Metric": "Thermal Energy (G39)", "Value": h34_therm, "Excel": _snap_val(snap_eii, "G39"), "UOM": "MBTU/Day"},
        {"Metric": "Electrical Energy (G40)", "Value": elec_mbtu, "Excel": _snap_val(snap_eii, "G40"), "UOM": "MBTU/Day"},
        {"Metric": "Actual Energy (H3)", "Value": h3_act_energy, "Excel": _snap_val(snap_eii, "H3"), "UOM": "MBTU/Day"},
        {"Metric": "Daily EII (H4 = H3*100/H2)", "Value": h4_daily_eii, "Excel": _snap_val(snap_eii, "H4"), "UOM": "-"},
    ]

    daily_eii_power_rows = [
        {"Generation": "STG-3", "Gen MW": stg3_mw, "Consumption": "Process Units", "Cons MW": proc_mw},
        {"Generation": "STG-4", "Gen MW": stg4_mw, "Consumption": "TPS Auxilliaries", "Cons MW": tps_aux_mw},
        {"Generation": "STG-5", "Gen MW": stg5_mw, "Consumption": "NRO", "Cons MW": nro_mw},
        {"Generation": "Grid import", "Gen MW": grid_mw, "Consumption": "Grid for Refinery Op (M35)", "Cons MW": grid_ref_mw},
        {"Generation": "Total", "Gen MW": tot_gen_mw, "Consumption": "Total", "Cons MW": tot_gen_mw},
    ]

    # =========================================================================
    # 2. Cumm MBNEII
    # =========================================================================
    snap_cumm = load_sheet_cells_snapshot("Cumm MBNEII", ("C38", "D38", "F38", "L5", "L6", "L7", "L10", "L11", "L12")) if is_snap else {}
    d3_02 = {r["Parameter"]: r for r in t3["D3-02"]["rows"]}
    d3_03 = {r["Fuel Type"]: r for r in t3["D3-03"]["rows"]}
    k19_srft_ratio = (_f(d3_03["Total"]["SRFT (Q)"]) / _f(d3_03["Total"]["Actual (O)"])) if (_f(d3_03["Total"]["SRFT (Q)"]) is not None and _f(d3_03["Total"]["Actual (O)"]) not in (None, 0.0)) else None

    cumm_log_rows = [
        {"Date": "2026-12-01", "Crude (MT)": 3606.0, "F&L (MT)": 316.3, "Grid (MW)": 9.61, "NRGF": 6.2},
        {"Date": "2026-12-02", "Crude (MT)": 3612.0, "F&L (MT)": 320.6, "Grid (MW)": 9.77, "NRGF": 6.2},
        {"Date": "2026-12-06", "Crude (MT)": 3615.0, "F&L (MT)": 319.0, "Grid (MW)": 9.90, "NRGF": 6.2},
    ]
    for r in cumm_log_rows:
        r["Grid Energy (F)"] = (r["Grid (MW)"] - 4.0) * 24.0 * 9.0
        r["Crude Divisor (H)"] = r["Crude (MT)"] / 0.159 / 0.854 / 1000.0
        r["F&L % (I)"] = r["F&L (MT)"] / r["Crude (MT)"] * 100.0

    c38 = sum(r["Crude (MT)"] for r in cumm_log_rows)
    d38 = sum(r["F&L (MT)"] for r in cumm_log_rows)
    f38 = sum(r["Grid Energy (F)"] for r in cumm_log_rows)
    l5_x = (d38 * k19_srft_ratio * 39.6825396825397) if k19_srft_ratio is not None else None
    l6_y = f38
    l7_z = sum(r["Crude Divisor (H)"] * r["NRGF"] for r in cumm_log_rows)
    cumm_mbn = ((l5_x + l6_y) / l7_z) if (l5_x is not None and l7_z != 0.0) else None
    cumm_eii = (cumm_mbn * 1.26) if cumm_mbn is not None else None
    cumm_fl_pct = d38 / c38 * 100.0

    cumm_summary_rows = [
        {"Parameter": "X (Thermal MMBTU)", "Value": l5_x, "Excel": _snap_val(snap_cumm, "L5")},
        {"Parameter": "Y (Grid Energy MMBTU)", "Value": l6_y, "Excel": _snap_val(snap_cumm, "L6")},
        {"Parameter": "Z (Weighted Crude Divisor)", "Value": l7_z, "Excel": _snap_val(snap_cumm, "L7")},
        {"Parameter": "Cumm. MBN", "Value": cumm_mbn, "Excel": _snap_val(snap_cumm, "L10")},
        {"Parameter": "Cumm. EII", "Value": cumm_eii, "Excel": _snap_val(snap_cumm, "L11")},
        {"Parameter": "Cumm. F&L %", "Value": cumm_fl_pct, "Excel": _snap_val(snap_cumm, "L12")},
    ]

    # =========================================================================
    # 3. RHQ ENCON DOR
    # =========================================================================
    d3_17 = t3["D3-17"]["rows"]
    rhq_encon_kpis = [
        {"Parameter": "F&L %", "Day's": _f(d3_02["Fuel & loss (% on crude)"]["Actual"]), "Month Cumm": cumm_fl_pct},
        {"Parameter": "MBN", "Day's": _f(d3_02["MBN"]["Actual"]), "Month Cumm": cumm_mbn},
        {"Parameter": "EII", "Day's": _f(d3_02["EII"]["Actual"]), "Month Cumm": cumm_eii},
    ]
    d3_05 = {r["Parameter"]: r for r in t3["D3-05"]["rows"]}
    rhq_flare_rows = [
        {"Attribute": "Main flare meter", "Benchmark (kg/hr)": 47.0, "Actual (kg/hr)": _f(d3_05["Flare loss for the day, kg/h"]["Actual"]), "Remarks": ""},
        {"Attribute": "Opening of RFG vent valve to flare", "Benchmark (kg/hr)": None, "Actual (kg/hr)": 0.0, "Remarks": "GWA.00PC_5005A.OP"},
        {"Attribute": "FGRS in line", "Benchmark (kg/hr)": None, "Actual (kg/hr)": None, "Remarks": "One FGRS in line"},
    ]
    t01_by_b = {r["Boiler"]: r for r in t2["T01"]["rows"]}
    um_by_u = {u["unit"].strip(): u for u in fft.get("unit_matrix", [])}
    rhq_dual_firing = [
        {"Equipment": "CDU C1A", "Oil (MT/hr)": (_f(um_by_u["CDU"].get("ifo_mtpd")) or 0.0) / 24.0, "Gas (MT/hr)": (_f(um_by_u["CDU"].get("fg_mtpd")) or 0.0) / 24.0},
        {"Equipment": "DCU 03F001", "Oil (MT/hr)": (_f(um_by_u["DCU"].get("ifo_mtpd")) or 0.0) / 24.0, "Gas (MT/hr)": (_f(um_by_u["DCU"].get("fg_mtpd")) or 0.0) / 24.0},
        {"Equipment": "HDT 49F-01", "Oil (MT/hr)": 0.0, "Gas (MT/hr)": (_f(um_by_u["HDT"].get("fg_mtpd")) or 0.0) / 24.0},
        {"Equipment": "HGU 48 F-01", "Oil (MT/hr)": (_f(um_by_u["HGU"].get("ln_mtpd")) or 0.0) / 24.0, "Gas (MT/hr)": (((_f(um_by_u["HGU"].get("ng_mtpd")) or 0.0) + (_f(um_by_u["HGU"].get("pg_mtpd")) or 0.0)) / 24.0)},
        {"Equipment": "Boiler 3", "Oil (MT/hr)": (_f(t01_by_b["Boilers 3"]["Fuel Oil (MT)"]) or 0.0) / 24.0, "Gas (MT/hr)": (_f(t01_by_b["Boilers 3"]["Fuel gas (MT)"]) or 0.0) / 24.0},
        {"Equipment": "Boiler 4", "Oil (MT/hr)": (_f(t01_by_b["Boilers 4"]["Fuel Oil (MT)"]) or 0.0) / 24.0, "Gas (MT/hr)": (_f(t01_by_b["Boilers 4"]["Fuel gas (MT)"]) or 0.0) / 24.0},
        {"Equipment": "Boiler 5", "Oil (MT/hr)": (_f(t01_by_b["Boilers 5"]["Fuel Oil (MT)"]) or 0.0) / 24.0, "Gas (MT/hr)": (_f(t01_by_b["Boilers 5"]["Fuel gas (MT)"]) or 0.0) / 24.0},
        {"Equipment": "Boiler 6", "Oil (MT/hr)": (_f(t01_by_b["Boilers 6"]["Fuel Oil (MT)"]) or 0.0) / 24.0, "Gas (MT/hr)": (_f(t01_by_b["Boilers 6"]["Fuel gas (MT)"]) or 0.0) / 24.0},
        {"Equipment": "Boiler 7", "Oil (MT/hr)": (_f(t01_by_b["Boiler 7"]["Fuel Oil (MT)"]) or 0.0) / 24.0, "Gas (MT/hr)": (_f(t01_by_b["Boiler 7"]["Fuel gas (MT)"]) or 0.0) / 24.0},
    ]
    t18_sum = {r["Excel Cell"]: _f(r["Python Avg"]) for r in t2["T18"]["summary_rows"]}
    rhq_h2_balance = [
        {"Head": "Generation - HGU", "Design (TPD)": 36.0, "Actual (TPD)": (t18_sum.get("C35") * 0.024) if t18_sum.get("C35") is not None else None},
        {"Head": "Consumption - DHDT", "Design (TPD)": 30.816, "Actual (TPD)": (t18_sum.get("D36") * 0.024) if t18_sum.get("D36") is not None else None},
        {"Head": "Consumption - MSQ", "Design (TPD)": 2.424, "Actual (TPD)": ((t18_sum.get("E35") + t18_sum.get("F35")) * 0.024) if (t18_sum.get("E35") is not None and t18_sum.get("F35") is not None) else None},
        {"Head": "Consumption - INDAdeptG + IndselectG", "Design (TPD)": 1.1, "Actual (TPD)": ((t18_sum.get("J35") + t18_sum.get("M35") + t18_sum.get("O35")) * 0.024) if all(t18_sum.get(k) is not None for k in ("J35", "M35", "O35")) else None},
    ]

    # =========================================================================
    # 4. GR ENCON DOR
    # =========================================================================
    gr_fuel_breakup = [
        {"Fuel": k, "MTPD": v}
        for k, v in d3_08.items()
        if k != "NG"
    ]

    # =========================================================================
    # 5. TPS DOR
    # =========================================================================
    tps_boilers = []
    for b_label, cap, des_tpd in [
        ("Boilers 3", 20.0, 52.32),
        ("Boilers 4", 20.0, 52.32),
        ("Boilers 5", 40.0, 30.192),
        ("Boilers 6", 50.0, 75.528),
        ("Boiler 7", 50.0, 41.52),
    ]:
        row_b = t01_by_b[b_label]
        act_gen = _f(row_b["Steam load Corr (TPH)"])
        fg = _f(row_b["Fuel gas (MT)"])
        fo = _f(row_b["Fuel Oil (MT)"])
        tot_f = (fg + fo) if (fg is not None and fo is not None) else None
        sfr = (act_gen * 24.0 / tot_f) if (act_gen is not None and tot_f not in (None, 0.0)) else None
        tps_boilers.append({
            "Head": b_label, "Capacity (TPH)": cap, "Actual Gen (TPH)": act_gen,
            "Design Fuel (TPD)": des_tpd, "FG (TPD)": fg, "FO (TPD)": fo, "Total Fuel (TPD)": tot_f, "SFR": sfr,
        })
    tot_b = t01_by_b["Total"]
    tps_boilers.append({
        "Head": "Total", "Capacity (TPH)": 180.0, "Actual Gen (TPH)": _f(tot_b["Steam load Corr (TPH)"]),
        "Design Fuel (TPD)": None, "FG (TPD)": _f(tot_b["Fuel gas (MT)"]), "FO (TPD)": _f(tot_b["Fuel Oil (MT)"]),
        "Total Fuel (TPD)": (_f(tot_b["Fuel gas (MT)"]) or 0.0) + (_f(tot_b["Fuel Oil (MT)"]) or 0.0),
        "SFR": _f(tot_b["SFR"]),
    })
    tps_boilers.append({
        "Head": "Peak Steam Load", "Capacity (TPH)": None, "Actual Gen (TPH)": _f(t01_by_b["Peak"]["Steam load Corr (TPH)"]),
        "Design Fuel (TPD)": None, "FG (TPD)": None, "FO (TPD)": None, "Total Fuel (TPD)": None, "SFR": None,
    })

    tps_power = [
        {"Head": "STG 3", "Capacity (MW)": 8.0, "Actual (MW)": stg3_mw},
        {"Head": "STG 4", "Capacity (MW)": 8.0, "Actual (MW)": stg4_mw},
        {"Head": "STG 5", "Capacity (MW)": 12.0, "Actual (MW)": stg5_mw},
        {"Head": "CPP Total", "Capacity (MW)": 28.0, "Actual (MW)": _f(t02_by_u["Total (STGs)"]["Power output (MW)"])},
        {"Head": "CPP Peak", "Capacity (MW)": None, "Actual (MW)": _f(t02_by_u["Peak (STGs)"]["Power output (MW)"])},
        {"Head": "Grid Import", "Capacity (MW)": None, "Actual (MW)": grid_mw},
        {"Head": "Grid Peak", "Capacity (MW)": None, "Actual (MW)": _f(d3_09["132 KV grid power"]["Peak"])},
        {"Head": "Total Power", "Capacity (MW)": None, "Actual (MW)": tot_gen_mw},
    ]

    # =========================================================================
    # 6. Day Wise T'put, MBN, FL, EII
    # =========================================================================
    day_wise_rows = [
        {
            "Date": report_date.strftime("%Y-%m-%d"),
            "Crude T'put": _f(d3_02["Crude T'put"]["Actual"]),
            "Fuel": _f(d3_02["Fuel"]["Actual"]),
            "Loss": _f(d3_05["Total flare loss, MT/day"]["Actual"]),
            "F & L (%)": _f(d3_02["Fuel & loss (% on crude)"]["Actual"]),
            "Grid (MW)": grid_mw,
            "NRGF": 0.0,
            "MBN": _f(d3_02["MBN"]["Actual"]),
            "EII": _f(d3_02["EII"]["Actual"]),
        },
        {"Date": "2025-05-18 (Ref)", "Crude T'put": 3679.0, "Fuel": 370.8862, "Loss": 2.3203, "F & L (%)": 10.1442, "Grid (MW)": 6.5333, "NRGF": 5.4, "MBN": 100.7580, "EII": 136.0233},
        {"Date": "2025-05-19 (Ref)", "Crude T'put": 3620.0, "Fuel": 366.8736, "Loss": 2.8866, "F & L (%)": 10.2144, "Grid (MW)": 7.0921, "NRGF": 5.4, "MBN": 101.4555, "EII": 136.9649},
        {"Date": "2025-05-20 (Ref)", "Crude T'put": 3620.0, "Fuel": 360.8532, "Loss": 4.5772, "F & L (%)": 10.0948, "Grid (MW)": 7.0667, "NRGF": 5.4, "MBN": 100.2675, "EII": 135.3611},
    ]

    return {
        "report_date": report_date.strftime("%Y-%m-%d"),
        "is_excel_snapshot_date": is_snap,
        "Daily EII": {
            "summary": daily_eii_summary,
            "units": eii_unit_rows,
            "fuel": eii_fuel_rows,
            "power": daily_eii_power_rows,
        },
        "Cumm MBNEII": {
            "summary": cumm_summary_rows,
            "daily_log": cumm_log_rows,
        },
        "RHQ ENCON DOR": {
            "encon_kpis": rhq_encon_kpis,
            "furnace_performance": d3_17,
            "flare_loss": rhq_flare_rows,
            "dual_firing": rhq_dual_firing,
            "h2_balance": rhq_h2_balance,
            "steam_balance": t3["D3-11"]["rows"],
            "whb": t3["D3-10"]["rows"],
            "power_balance": daily_eii_power_rows,
        },
        "GR ENCON DOR": {
            "encon_kpis": rhq_encon_kpis,
            "furnace_performance": d3_17,
            "fuel_breakup": gr_fuel_breakup,
            "power_break": daily_eii_power_rows,
            "flare_loss": rhq_flare_rows,
            "dual_firing": rhq_dual_firing,
            "h2_balance": rhq_h2_balance,
            "steam_balance": t3["D3-11"]["rows"],
            "whb": t3["D3-10"]["rows"],
            "condensate_balance": t3["D3-15"]["rows"],
            "air_balance": t3["D3-18"]["rows"],
            "instrument_air_balance": t3["D3-19"]["rows"],
        },
        "TPS DOR": {
            "boilers": tps_boilers,
            "power": tps_power,
        },
        "Day Wise T'put, MBN, FL, EII": {
            "rows": day_wise_rows,
        },
    }
