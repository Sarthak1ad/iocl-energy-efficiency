"""Python calculation engine for Module 01: Daily E&L Report.

Preserves the exact Excel calculation order, unit conversions, and
source-to-destination traceability from 'Energy and Loss report Master 2026.xlsm'.
"""

from datetime import date
from typing import Any

from backend.services.phd_data_service import get_simultaneous_sum_peak, get_tag_window_stats
from backend.services.workbook_reference_service import load_daily_el_excel_snapshot

# All physical/expression PHD tags referenced by Daily E&L report (directly or via intermediate sheets)
DAILY_EL_TAGS = [
    # Fuel & Flare
    "GWA.01FI1214A.PV", "GWA.01FI1213A.PV",
    "GWA.03FI703.PV", "GWA.03FI701.PV",
    "GWA.01FI1216.PV", "GWA.03FI105.PV", "gwa.49fi3701.pv",
    "GWA.48FC1902.PV", "GWA.48FC1901.PV",
    "056FI3802", "GWA.51AFC_1401.PV", "GWA.53FI_5405.PV",
    "GWA.10FI106N.PV", "GWA.10FI210.PV",
    "11-FI-5A", "11-FI-603", "11-FT-703",
    "11-FI-4", "11-FI-604", "11-FT-704",
    "GWA.07FI04.PV", "GWA.07MW04.PV", "GWA.07FI02.PV", "GWA.00FI_5003.PV",
    # NG & HGU Purge Gas tags
    "GWA.48FC0302.PV", "GWA.48FC0303.PV", "GWA.48FY1501.PV",
    # Utilities (Boilers & STGs)
    "11-FI-1", "11-FT-601", "11-FT-701", "TG5-GEN-MW",
    # Air
    "GWA.13FI_0101.PV", "GWA.13FI_0103.PV", "GWA.13FI_0102.PV",
    "057FT5103", "GWA.00FI_3001.PV", "056FI4001", "GWA.53FI_5401.PV",
    "GWA.48FI0108.PV", "GWA.49FI0102.PV", "GWA.03FI066.PV", "GWA.01FI504.PV",
    # Furnace Draft & Venting
    "GWA.01PIC2058.PV", "GWA.03PIC605.PV", "GWA.49PI_3712A.PV",
    "GWA.48PC0702.PV", "056PIC5210.PV",
    "11-HIC-601_1", "11-HIC-601_2",
]

NHV_CONSTANTS = {
    "Fuel Oil": 9800.0,
    "Fuel Gas": 10800.0,
    "Naphtha HGU": 10500.0,
    "Purge Gas": 3600.0,
    "Coke Indmax": 9500.0,
    "NG-HGU": 11700.0,
}


def _avg(tags: dict[str, dict], name: str) -> float | None:
    rec = tags.get(name)
    return rec["avg"] if rec else None


def _max(tags: dict[str, dict], name: str) -> float | None:
    rec = tags.get(name)
    return rec["max"] if rec else None


def _mtpd_from_kgh(val: float | None) -> float | None:
    return (val * 24.0 / 1000.0) if val is not None else None


def _item(
    section: str,
    label: str,
    uom: str,
    target: Any,
    python_val: Any,
    excel_cell: str,
    source_sheet: str,
    source_cell: str,
    phd_tags: str,
    formula: str,
    steps: str,
    input_type: str,
    cum_month: Any = None,
    remarks: str = "",
) -> dict:
    return {
        "section": section,
        "label": label,
        "uom": uom,
        "target": target,
        "python_value": python_val,
        "cum_month": cum_month,
        "excel_cell": excel_cell,
        "source_sheet": source_sheet,
        "source_cell": source_cell,
        "phd_tags": phd_tags,
        "original_formula": formula,
        "calculation_steps": steps,
        "input_type": input_type,
        "remarks": remarks,
    }


def compute_daily_el_report(
    report_date: date,
    manual_overrides: dict[str, float] | None = None,
    apply_excel_manual_overrides: bool = True,
) -> dict:
    """Compute all Daily E&L Report sections for `report_date` from MySQL tag_readings."""
    tags = get_tag_window_stats(report_date, DAILY_EL_TAGS)
    snap = load_daily_el_excel_snapshot()
    is_snapshot_date = snap.get("available") and snap.get("report_date") == report_date.strftime("%Y-%m-%d")
    xc = snap.get("cells", {}) if is_snapshot_date else {}
    ov = manual_overrides or {}

    # Manual / Reference inputs (explicitly sourced from workbook on 2026-12-07 or user override; else None)
    crude_tput = ov.get("crude_tput_mt", xc.get("E6"))
    coke_indmax_mt = ov.get("coke_indmax_mt", xc.get("O11"))
    grid_import_mwh_raw = ov.get("grid_import_mwh", xc.get("I46"))
    grid_peak_mw = ov.get("grid_peak_mw", xc.get("E46"))
    nrgf_const = ov.get("nrgf", xc.get("O22", 6.2))
    eii_mbn_factor = ov.get("eii_mbn_factor", xc.get("H12", 1.26))
    ng_makeup_rfg = ov.get("ng_makeup_rfg", xc.get("D30"))

    rows: list[dict] = []

    # ------------------------------------------------------------------
    # 1. Flare Loss & FGRS (needed before Loss % and Fuel & Loss)
    # ------------------------------------------------------------------
    flare_kgh_phd = _avg(tags, "GWA.07FI04.PV")
    flare_mt_day = _mtpd_from_kgh(flare_kgh_phd)
    flare_kgh = (flare_mt_day / 24.0 * 1000.0) if flare_mt_day is not None else None
    flare_monetary_inr = ((flare_mt_day - 1.13) * 1.15 * 45000.0) if flare_mt_day is not None else None

    fgrs_flow = _avg(tags, "GWA.07FI02.PV")
    flare_mw = _avg(tags, "GWA.07MW04.PV")
    fgrs_rec_mtd = ((fgrs_flow * flare_mw / 22.4) * 24.0 / 1000.0) if (fgrs_flow is not None and flare_mw is not None) else None
    lpg_kgh = _avg(tags, "GWA.00FI_5003.PV")
    lpg_mtd = _mtpd_from_kgh(lpg_kgh)

    # ------------------------------------------------------------------
    # 2. Fuel Break-up (matching Fuel and Flare tags!F56:J63 & Summary!D4:E9)
    # ------------------------------------------------------------------
    # Process IFO: CDU (1214A - 1213A) + DCU (703 - 701; Excel F58 overrides to 4.8 MT)
    cdu_ifo = ((_avg(tags, "GWA.01FI1214A.PV") or 0.0) - (_avg(tags, "GWA.01FI1213A.PV") or 0.0)) * 24.0 / 1000.0 if _avg(tags, "GWA.01FI1214A.PV") is not None else None
    dcu_ifo_phd = ((_avg(tags, "GWA.03FI703.PV") or 0.0) - (_avg(tags, "GWA.03FI701.PV") or 0.0)) * 24.0 / 1000.0 if _avg(tags, "GWA.03FI703.PV") is not None else None
    dcu_ifo = 4.8 if (is_snapshot_date and apply_excel_manual_overrides) else dcu_ifo_phd

    # TPS IFO: Summary!E6 multiplies Boiler 5 FO by 0 (offline); Boiler 6 + Boiler 7 active
    b6_ifo = _mtpd_from_kgh(_avg(tags, "11-FI-603"))
    b7_ifo = _mtpd_from_kgh(_avg(tags, "11-FT-703"))
    tps_ifo = sum(v for v in (b6_ifo, b7_ifo) if v is not None) if any(v is not None for v in (b6_ifo, b7_ifo)) else None
    proc_ifo = (cdu_ifo + dcu_ifo) if (cdu_ifo is not None and dcu_ifo is not None) else None
    total_ifo = (proc_ifo + tps_ifo) if (proc_ifo is not None and tps_ifo is not None) else None

    # Fuel Gas: Process (NSF, CDU, DCU, HDT, ISOM — matching Fuel and Flare tags!G56:G61) + TPS (B6 + B7; Summary!D6=0, Summary!D8 overrides B7 FG to 1.2*24=28.8)
    fg_proc_tags = ["GWA.10FI106N.PV", "GWA.10FI210.PV", "GWA.01FI1216.PV", "GWA.03FI105.PV", "gwa.49fi3701.pv", "056FI3802"]
    fg_proc_vals = [_mtpd_from_kgh(_avg(tags, t)) for t in fg_proc_tags]
    proc_fg = sum(v for v in fg_proc_vals if v is not None) if any(v is not None for v in fg_proc_vals) else None
    b6_fg = _mtpd_from_kgh(_avg(tags, "11-FI-604"))
    b7_fg_phd = _mtpd_from_kgh(_avg(tags, "11-FT-704"))
    b7_fg = (1.2 * 24.0) if (is_snapshot_date and apply_excel_manual_overrides) else b7_fg_phd
    tps_fg = sum(v for v in (b6_fg, b7_fg) if v is not None) if any(v is not None for v in (b6_fg, b7_fg)) else None
    total_fg = (proc_fg + tps_fg) if (proc_fg is not None and tps_fg is not None) else None

    naphtha_hgu = _mtpd_from_kgh(_avg(tags, "GWA.48FC1902.PV"))
    ng_hgu_fuel = _mtpd_from_kgh(_avg(tags, "GWA.48FC1901.PV"))
    ng_hgu_feed = _mtpd_from_kgh(_avg(tags, "GWA.48FC0302.PV"))
    ng_total = (
        (ng_hgu_feed or 0.0) + (ng_makeup_rfg or 0.0) + (ng_hgu_fuel or 0.0)
        if (ng_hgu_feed is not None or ng_hgu_fuel is not None)
        else None
    )

    # Purge Gas: Fuel and Flare tags!I60 = AL51 (Naphtha Feed) + AX51 (NG Feed) - AN51 (Product H2)
    hgu_naph_feed = _mtpd_from_kgh(_avg(tags, "GWA.48FC0303.PV"))
    hgu_prod_h2 = _mtpd_from_kgh(_avg(tags, "GWA.48FY1501.PV"))
    purge_gas = (
        (hgu_naph_feed + ng_hgu_feed - hgu_prod_h2)
        if all(v is not None for v in (hgu_naph_feed, ng_hgu_feed, hgu_prod_h2))
        else None
    )

    breakup_items = [
        ("Fuel Oil", total_ifo, NHV_CONSTANTS["Fuel Oil"], "O7", "'Fuel and Flare tags '!F63", "GWA.01FI1214A/1213A, GWA.03FI703/701, 11-FI-603/703"),
        ("Fuel Gas", total_fg, NHV_CONSTANTS["Fuel Gas"], "O8", "'Fuel and Flare tags '!G63", ", ".join(fg_proc_tags + ["11-FI-604", "11-FT-704"])),
        ("Naphtha HGU", naphtha_hgu, NHV_CONSTANTS["Naphtha HGU"], "O9", "'Fuel and Flare tags '!H63", "GWA.48FC1902.PV"),
        ("Purge Gas", purge_gas, NHV_CONSTANTS["Purge Gas"], "O10", "'Fuel and Flare tags '!I63", "GWA.48FC0303.PV, GWA.48FC0302.PV, GWA.48FY1501.PV"),
        ("Coke Indmax", coke_indmax_mt, NHV_CONSTANTS["Coke Indmax"], "O11", "Manual Input", "Manual / FCC Coke"),
        ("NG-HGU", ng_hgu_fuel, NHV_CONSTANTS["NG-HGU"], "O12", "'Fuel and Flare tags '!J60", "GWA.48FC1901.PV"),
    ]
    breakup_total_mt = sum(v for _, v, _, _, _, _ in breakup_items if v is not None) if all(v is not None for _, v, _, _, _, _ in breakup_items) else None
    breakup_srft = sum(v * nhv / 10000.0 for _, v, nhv, _, _, _ in breakup_items if v is not None) if breakup_total_mt is not None else None

    # ------------------------------------------------------------------
    # 3. Energy Parameters, MBN & EII
    # ------------------------------------------------------------------
    fuel_mt = (breakup_total_mt - 4.0) if breakup_total_mt is not None else None
    fuel_pct = (fuel_mt * 100.0 / crude_tput) if (fuel_mt is not None and crude_tput) else None
    loss_pct = (flare_mt_day * 100.0 / crude_tput) if (flare_mt_day is not None and crude_tput) else None
    fuel_and_loss_mt = (fuel_mt + flare_mt_day) if (fuel_mt is not None and flare_mt_day is not None) else None
    fuel_and_loss_pct = (fuel_pct + loss_pct) if (fuel_pct is not None and loss_pct is not None) else None

    # MBN & EII (K19..O23)
    grid_avg_mw = (grid_import_mwh_raw / 24.0) if grid_import_mwh_raw is not None else None
    weighted_nhv_factor = (breakup_srft / breakup_total_mt) if (breakup_srft is not None and breakup_total_mt) else None
    mbn = None
    eii = None
    if all(x is not None for x in (crude_tput, fuel_and_loss_pct, weighted_nhv_factor, grid_avg_mw, nrgf_const, eii_mbn_factor)):
        fl_mt_l18 = crude_tput * fuel_and_loss_pct / 100.0
        fl_srft_l19 = fl_mt_l18 * weighted_nhv_factor
        fuel_mmbtu_l20 = fl_srft_l19 * 39.6825396825397
        grid_mwh_n18 = (grid_avg_mw - 4.0) * 24.0
        grid_srft_n19 = grid_mwh_n18 * 9.0 * 0.0252
        grid_mmbtu_n20 = grid_srft_n19 * 39.6825396825397
        total_mmbtu_l21 = fuel_mmbtu_l20 + grid_mmbtu_n20
        crude_kbbl_l22 = crude_tput / 0.159 / 0.854 / 1000.0
        mbn = total_mmbtu_l21 / crude_kbbl_l22 / nrgf_const
        eii = mbn * eii_mbn_factor

    # Primary Utilities (Steam & Power from Boiler/STG tags)
    b5_stm = _avg(tags, "11-FI-1")
    b6_stm = _avg(tags, "11-FT-601")
    b7_stm = _avg(tags, "11-FT-701")
    steam_avg_tph = sum(v for v in (b6_stm, b7_stm) if v is not None) if (b6_stm is not None or b7_stm is not None) else None
    steam_peak_tph = get_simultaneous_sum_peak(report_date, ["11-FI-1", "11-FT-601", "11-FT-701"])
    power_avg_mw = _avg(tags, "TG5-GEN-MW")
    power_peak_mw = _max(tags, "TG5-GEN-MW")
    tps_fuel_total = (tps_ifo + tps_fg) if (tps_ifo is not None and tps_fg is not None) else None
    tps_fuel_on_crude = (100.0 * tps_fuel_total / crude_tput) if (tps_fuel_total is not None and crude_tput) else None

    # ------------------------------------------------------------------
    # Build Structured Traceable Rows across all Sections
    # ------------------------------------------------------------------
    rows.append(_item("Energy Parameters", "Crude T'put", "MT", xc.get("D6", 3600), crude_tput, "E6", "Daily E&L report", "E6", "Manual / Crude Feed", "Manual daily input", f"Crude T'put = {crude_tput}", "MANUAL_INPUT"))
    rows.append(_item("Energy Parameters", "Fuel", "MT", None, fuel_mt, "E7", "Fuel and Flare tags ", "O13-4", "Multi-tag Fuel Breakup", "=O13-4", f"Total Breakup ({breakup_total_mt}) - 4 = {fuel_mt}" if fuel_mt is not None else "Pending breakup inputs", "MULTI_STAGE_CALC"))
    rows.append(_item("Energy Parameters", "Fuel (% on crude)", "% on crude", None, fuel_pct, "E8", "Daily E&L report", "E7, E6", "Derived", "=E7*100/E6", f"{fuel_mt} * 100 / {crude_tput}" if fuel_pct is not None else "Pending", "MULTI_STAGE_CALC"))
    rows.append(_item("Energy Parameters", "Loss (% on crude)", "% on crude", None, loss_pct, "E9", "Flare ", "E20, E6", "GWA.07FI04.PV", "=E20*100/E6", f"{flare_mt_day} * 100 / {crude_tput}" if loss_pct is not None else "Pending", "MULTI_STAGE_CALC"))
    rows.append(_item("Energy Parameters", "Fuel & loss", "MT", None, fuel_and_loss_mt, "E10", "Daily E&L report", "E7, E20", "Multi-tag + Flare", "=E7+E20", f"{fuel_mt} + {flare_mt_day}" if fuel_and_loss_mt is not None else "Pending", "MULTI_STAGE_CALC"))
    rows.append(_item("Energy Parameters", "Fuel & loss (% on crude)", "% on crude", xc.get("D11", 11.69), fuel_and_loss_pct, "E11", "Daily E&L report", "E8, E9", "Derived", "=E8+E9", f"{fuel_pct} + {loss_pct}" if fuel_and_loss_pct is not None else "Pending", "MULTI_STAGE_CALC", cum_month=xc.get("F11")))
    rows.append(_item("Energy Parameters", "MBN", "-", xc.get("D12", 103.9), mbn, "E12", "Daily E&L report", "L23", "Fuel + Grid + Crude", "=L21/L22/O22", "Total MMBTU / Crude kbbl / NRGF(6.2)", "MULTI_STAGE_CALC", cum_month=xc.get("F12")))
    rows.append(_item("Energy Parameters", "EII", "-", xc.get("D13", 142.7), eii, "E13", "Daily E&L report", "H13", "Derived from MBN", "=E12*H12", f"MBN ({mbn}) * 1.26" if eii is not None else "Pending", "MULTI_STAGE_CALC", cum_month=xc.get("F13")))
    rows.append(_item("Energy Parameters", "OA", "%", xc.get("D14", 100), xc.get("E14") if is_snapshot_date else None, "E14", "Daily E&L report", "E14", "Manual", "Manual input", "Operational Availability %", "MANUAL_INPUT", cum_month=xc.get("F14")))

    # Flare Loss
    rows.append(_item("Flare Loss", "Flare loss for the day, kg/h", "kg/h", xc.get("D19", 47), flare_kgh, "E19", "Flare ", "D34", "GWA.07FI04.PV", "=E20/24*1000", f"24h Avg GWA.07FI04.PV = {flare_kgh_phd}", "INTERMEDIATE_CALC"))
    rows.append(_item("Flare Loss", "Total flare loss , MT/day", "MT/day", xc.get("D20", 1.128), flare_mt_day, "E20", "Flare ", "D34", "GWA.07FI04.PV", "=+'Flare '!D34", f"{flare_kgh_phd} * 24 / 1000" if flare_mt_day is not None else "Pending", "INTERMEDIATE_CALC"))
    rows.append(_item("Flare Loss", "Monetary Loss , INR /day", "INR/day", "-", flare_monetary_inr, "E21", "Daily E&L report", "E20", "GWA.07FI04.PV", "=(E20-1.13)*1.15*45000", f"({flare_mt_day} - 1.13) * 1.15 * 45000" if flare_monetary_inr is not None else "Pending", "MULTI_STAGE_CALC"))
    rows.append(_item("Flare Loss", "FGRS recovery", "MT/day", "-", fgrs_rec_mtd, "E24", "Fuel and Flare tags ", "AF51", "GWA.07FI02.PV, GWA.07MW04.PV", "=FI02*MW04/22.4*24/1000", f"FI02={fgrs_flow}, MW={flare_mw}" if fgrs_rec_mtd is not None else "Pending", "INTERMEDIATE_CALC"))
    rows.append(_item("Flare Loss", "Flare gas mol. Wt", "g/mol", None, flare_mw, "E25", "Fuel and Flare tags ", "AH50", "GWA.07MW04.PV", "24h Average", f"AVG(GWA.07MW04.PV) = {flare_mw}", "PHD_DIRECT"))
    rows.append(_item("Flare Loss", "LPG make up", "MT/day", xc.get("D26", 0), lpg_mtd, "E26", "Fuel and Flare tags ", "AJ50*24", "GWA.00FI_5003.PV", "='Fuel and Flare tags '!AJ50*24", f"AVG(GWA.00FI_5003.PV)={lpg_kgh} * 24 / 1000" if lpg_mtd is not None else "Pending", "PHD_DIRECT"))

    # NG Break-up
    rows.append(_item("NG Break-up", "NG as HGU Feed", "MT/day", None, ng_hgu_feed, "D29", "NG Tags", "D38", "GWA.48FC0302.PV", "='NG Tags'!D38", f"AVG(GWA.48FC0302.PV) * 24 / 1000 = {ng_hgu_feed}", "PHD_DIRECT"))
    rows.append(_item("NG Break-up", "NG Make-up to RFG", "MT/day", None, ng_makeup_rfg, "D30", "Daily E&L report", "D30", "Manual", "=7.5-5", "Manual balance entry", "MANUAL_INPUT"))
    rows.append(_item("NG Break-up", "NG as HGU Fuel", "MT/day", None, ng_hgu_fuel, "D31", "NG Tags", "H38", "GWA.48FC1901.PV", "='NG Tags'!H38", f"AVG(GWA.48FC1901.PV) * 24 / 1000 = {ng_hgu_fuel}", "PHD_DIRECT"))
    rows.append(_item("NG Break-up", "NG Total", "MT/day", None, ng_total, "D32", "Daily E&L report", "D29:D31", "GWA.48FC0302.PV, GWA.48FC1901.PV", "=SUM(D29:D31)", f"Sum of NG streams = {ng_total}", "MULTI_STAGE_CALC"))

    # Fuel Break-up
    for name, val, nhv, cell, src_sh, ptags in breakup_items:
        rows.append(_item("Fuel Break-up & NHV", name, "MT", f"NHV {int(nhv)}", val, cell, src_sh, cell, ptags, "Sum of unit fuel tags * 24 / 1000", f"Qty={val} MT, SRFT={val*nhv/10000:.4f}" if val is not None else "Pending", "INTERMEDIATE_CALC" if name != "Coke Indmax" else "MANUAL_INPUT"))

    # Primary Utility Demand
    rows.append(_item("Primary Utility Demand", "Steam (Average)", "TPH", None, steam_avg_tph, "D44", "Summary ", "C9", "11-FT-601, 11-FT-701", "=+'Summary '!C9", f"B6({b6_stm}) + B7({b7_stm})" if steam_avg_tph is not None else "Pending", "INTERMEDIATE_CALC"))
    rows.append(_item("Primary Utility Demand", "Steam (Peak)", "TPH", None, steam_peak_tph, "E44", "Summary ", "C10", "11-FT-601, 11-FT-701", "Peak sum", f"Max(B6)+Max(B7) = {steam_peak_tph}", "INTERMEDIATE_CALC"))
    rows.append(_item("Primary Utility Demand", "Power (Average)", "MW", None, power_avg_mw, "D45", "Summary ", "B17", "TG5-GEN-MW", "='Summary '!B17", f"AVG(TG5-GEN-MW) = {power_avg_mw}", "PHD_DIRECT"))
    rows.append(_item("Primary Utility Demand", "Power (Peak)", "MW", None, power_peak_mw, "E45", "Summary ", "B18", "TG5-GEN-MW", "=+'Summary '!B18", f"MAX(TG5-GEN-MW) = {power_peak_mw}", "PHD_DIRECT"))
    rows.append(_item("Primary Utility Demand", "132 KV grid power", "MW", None, grid_avg_mw, "D46", "Daily E&L report", "I46/24", "Manual MWh", "=I46/24", f"{grid_import_mwh_raw} / 24" if grid_avg_mw is not None else "Pending", "MANUAL_INPUT"))
    rows.append(_item("Primary Utility Demand", "TPS fuel on crude", "% on crude", None, tps_fuel_on_crude, "D47", "Daily E&L report", "S13/E6*100", "Boiler 5/6/7 FO+FG", "=100*S13/E6", f"100 * {tps_fuel_total} / {crude_tput}" if tps_fuel_on_crude is not None else "Pending", "MULTI_STAGE_CALC"))

    # Air Balance
    air_n2 = _avg(tags, "GWA.13FI_0101.PV")
    air_plant = _avg(tags, "GWA.13FI_0103.PV")
    air_inst = _avg(tags, "GWA.13FI_0102.PV")
    air_total = (air_n2 + air_plant + air_inst) if all(v is not None for v in (air_n2, air_plant, air_inst)) else None
    rows.append(_item("Air Balance", "Total Compressed air", "Nm3/hr", None, air_total, "D142", "Air tags", "D143:D145", "GWA.13FI_0101/02/03.PV", "=SUM(D143:D145)", "Sum of N2 + Plant + Instrument air", "MULTI_STAGE_CALC"))
    rows.append(_item("Air Balance", "Comp air to Nitrogen plant", "Nm3/hr", None, air_n2, "D143", "Air tags", "G32", "GWA.13FI_0101.PV", "='Air tags'!G32", f"AVG = {air_n2}", "PHD_DIRECT"))
    rows.append(_item("Air Balance", "Plant air", "Nm3/hr", None, air_plant, "D144", "Air tags", "I32", "GWA.13FI_0103.PV", "='Air tags'!I32", f"AVG = {air_plant}", "PHD_DIRECT"))
    rows.append(_item("Air Balance", "Instrument air", "Nm3/hr", None, air_inst, "D145", "Air tags", "K32", "GWA.13FI_0102.PV", "='Air tags'!K32", f"AVG = {air_inst}", "PHD_DIRECT"))

    # Furnace Draft (PHD-backed)
    for fname, tag_n, cell_n in [
        ("CDU C1A Draft", "GWA.01PIC2058.PV", "E128"),
        ("HDT 49 F-01 Draft", "GWA.49PI_3712A.PV", "E130"),
        ("HGU 48 F-01 Draft", "GWA.48PC0702.PV", "E131"),
    ]:
        val = _avg(tags, tag_n)
        rows.append(_item("Furnace Performance (Draft)", fname, "mmH2O", None, val, cell_n, "FURNACE DRAFT", cell_n, tag_n, "24h Average", f"AVG({tag_n}) = {val}", "PHD_DIRECT"))

    return {
        "report_date": report_date.strftime("%Y-%m-%d"),
        "is_excel_snapshot_date": is_snapshot_date,
        "rows": rows,
        "tag_stats": tags,
        "summary_kpis": {
            "crude_tput_mt": crude_tput,
            "fuel_mt": fuel_mt,
            "fuel_pct_crude": fuel_pct,
            "loss_pct_crude": loss_pct,
            "fuel_and_loss_mt": fuel_and_loss_mt,
            "fuel_and_loss_pct": fuel_and_loss_pct,
            "mbn": mbn,
            "eii": eii,
            "flare_loss_mtd": flare_mt_day,
            "steam_avg_tph": steam_avg_tph,
            "power_avg_mw": power_avg_mw,
            "grid_avg_mw": grid_avg_mw,
        },
    }
