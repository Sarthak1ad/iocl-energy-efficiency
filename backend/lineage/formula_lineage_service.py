"""Common Formula Lineage & Backward/Forward Tracing Engine (Tier 1 -> Tier 4).

Provides:
- Unified node/edge registry spanning Tier 4 -> Tier 3 -> Tier 2 -> Tier 1 -> PHD Tag -> MySQL
- Backward tracing (with live MySQL tag_id/stats and separate manual inputs)
- Forward impact tracing from any PHD tag or intermediate cell
- Cycle detection (and comparison against original Excel circularity)
- Interactive Plotly layered dependency graph
"""

from datetime import date, datetime, time, timedelta
from typing import Any

import plotly.graph_objects as go

from backend.services.phd_data_service import get_tag_window_stats

# Node schema:
# node_id -> {tier, sheet, cell, label, formula, python_fn, uom, source_type, phd_tag, inputs}
LINEAGE_NODES: dict[str, dict[str, Any]] = {
    # --- PHD Tags (MySQL TAG_MASTER / TAG_READINGS) ---
    "PHD:GWA.01FIC2027N.PV": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "Crude + Slop Vol Flow", "formula": "AVG(tag_value) [07:00-07:00]", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "m3/h", "source_type": "PHD", "phd_tag": "GWA.01FIC2027N.PV", "inputs": []},
    "PHD:GWA.01FI1214A.PV": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "CDU FO Supply", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "kg/h", "source_type": "PHD", "phd_tag": "GWA.01FI1214A.PV", "inputs": []},
    "PHD:GWA.01FI1213A.PV": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "CDU FO Return", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "kg/h", "source_type": "PHD", "phd_tag": "GWA.01FI1213A.PV", "inputs": []},
    "PHD:GWA.01FI1216.PV": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "CDU Fuel Gas", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "kg/h", "source_type": "PHD", "phd_tag": "GWA.01FI1216.PV", "inputs": []},
    "PHD:11-FT-601": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "Boiler-6 Steam Flow", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "TPH", "source_type": "PHD", "phd_tag": "11-FT-601", "inputs": []},
    "PHD:11-FT-701": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "Boiler-7 Steam Flow", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "TPH", "source_type": "PHD", "phd_tag": "11-FT-701", "inputs": []},
    "PHD:11-FI-603": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "Boiler-6 FO Flow", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "kg/h", "source_type": "PHD", "phd_tag": "11-FI-603", "inputs": []},
    "PHD:11-FT-703": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "Boiler-7 FO Flow", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "kg/h", "source_type": "PHD", "phd_tag": "11-FT-703", "inputs": []},
    "PHD:11-FI-604": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "Boiler-6 FG Flow", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "kg/h", "source_type": "PHD", "phd_tag": "11-FI-604", "inputs": []},
    "PHD:TG5-GEN-MW": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "STG-5 Power Output", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "MW", "source_type": "PHD", "phd_tag": "TG5-GEN-MW", "inputs": []},
    "PHD:TG5-FI-5151": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "STG-5 HP Steam In", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "TPH", "source_type": "PHD", "phd_tag": "TG5-FI-5151", "inputs": []},
    "PHD:GWA.07FI04.PV": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "Main Flare Flow", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "kg/h", "source_type": "PHD", "phd_tag": "GWA.07FI04.PV", "inputs": []},
    "PHD:GWA.48FY1501.PV": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "HGU H2 Generation", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "kg/h", "source_type": "PHD", "phd_tag": "GWA.48FY1501.PV", "inputs": []},
    "PHD:GWA.49FI1901A.PV": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "HDT H2 Header Flow", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "Nm3/h", "source_type": "PHD", "phd_tag": "GWA.49FI1901A.PV", "inputs": []},
    "PHD:GWA.01AI001.PV": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "CDU Furnace O2", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "%", "source_type": "PHD", "phd_tag": "GWA.01AI001.PV", "inputs": []},
    "PHD:GWA.01TAH1509.PV": {"tier": "PHD Tag", "sheet": "MySQL", "cell": "tag_readings", "label": "CDU Stack Temp", "formula": "AVG(tag_value)", "python_fn": "phd_data_service.get_tag_window_stats", "uom": "oC", "source_type": "PHD", "phd_tag": "GWA.01TAH1509.PV", "inputs": []},

    # --- Manual Constants ---
    "MANUAL:B7_FG": {"tier": "Manual", "sheet": "Summary ", "cell": "D8", "label": "Boiler 7 FG Override (1.2*24=28.8)", "formula": "='Boilers Tag '!T1467*0+1.2*24", "python_fn": "tier2_summary_steam_boilers", "uom": "MT", "source_type": "MANUAL_CONSTANT", "phd_tag": None, "inputs": []},
    "MANUAL:COKE_INDMAX": {"tier": "Manual", "sheet": "Daily E&L report", "cell": "O11", "label": "Indmax Coke (26.16 MT)", "formula": "26.16 (Manual)", "python_fn": "tier3_daily_el_service", "uom": "MT", "source_type": "MANUAL_CONSTANT", "phd_tag": None, "inputs": []},
    "MANUAL:GRID_I46": {"tier": "Manual", "sheet": "Daily E&L report", "cell": "I46", "label": "132 KV Grid Import (237.4 MWh/day)", "formula": "237.4 (Manual)", "python_fn": "tier3_daily_el_service", "uom": "MWh/day", "source_type": "MANUAL_CONSTANT", "phd_tag": None, "inputs": []},
    "MANUAL:NRGF_O22": {"tier": "Manual", "sheet": "Daily E&L report", "cell": "O22", "label": "Refinery Complexity Factor (6.2)", "formula": "6.2 (Manual)", "python_fn": "tier3_daily_el_service", "uom": "-", "source_type": "MANUAL_CONSTANT", "phd_tag": None, "inputs": []},
    "MANUAL:EII_FACTOR": {"tier": "Manual", "sheet": "Daily E&L report", "cell": "H12", "label": "MBN-to-EII Factor (1.26)", "formula": "1.26 (Manual)", "python_fn": "tier3_daily_el_service", "uom": "-", "source_type": "MANUAL_CONSTANT", "phd_tag": None, "inputs": []},

    # --- Tier 1 ---
    "T'puts!H3": {"tier": "Tier 1", "sheet": "T'puts", "cell": "H3", "label": "Crude+Slop Throughput (m3/day)", "formula": "=GWA.01FIC2027N.PV*24", "python_fn": "tier1_phd_explorer_service.compute_tier1_sheet", "uom": "m3/day", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:GWA.01FIC2027N.PV"]},
    "Fuel and Flare tags !R51": {"tier": "Tier 1", "sheet": "Fuel and Flare tags ", "cell": "R51", "label": "CDU Net IFO (MT/day)", "formula": "=(R50-T50)*24/1000", "python_fn": "fuel_flare_tags_service.compute_fuel_and_flare_tags", "uom": "MT/day", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:GWA.01FI1214A.PV", "PHD:GWA.01FI1213A.PV"]},
    "Fuel and Flare tags !H51": {"tier": "Tier 1", "sheet": "Fuel and Flare tags ", "cell": "H51", "label": "CDU Fuel Gas (MT/day)", "formula": "=H50*0.024*G6", "python_fn": "fuel_flare_tags_service.compute_fuel_and_flare_tags", "uom": "MT/day", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:GWA.01FI1216.PV"]},
    "Boilers Tag !F1467": {"tier": "Tier 1", "sheet": "Boilers Tag ", "cell": "F1467", "label": "Boiler-6 Steam Load", "formula": "=AVERAGE(11-FT-601)", "python_fn": "tier1_phd_explorer_service.compute_tier1_sheet", "uom": "TPH", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:11-FT-601"]},
    "Boilers Tag !H1467": {"tier": "Tier 1", "sheet": "Boilers Tag ", "cell": "H1467", "label": "Boiler-7 Steam Load", "formula": "=AVERAGE(11-FT-701)", "python_fn": "tier1_phd_explorer_service.compute_tier1_sheet", "uom": "TPH", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:11-FT-701"]},
    "Boilers Tag !L1467": {"tier": "Tier 1", "sheet": "Boilers Tag ", "cell": "L1467", "label": "Boiler-6 FO Flow", "formula": "=AVERAGE(11-FI-603)", "python_fn": "tier1_phd_explorer_service.compute_tier1_sheet", "uom": "kg/h", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:11-FI-603"]},
    "Boilers Tag !N1467": {"tier": "Tier 1", "sheet": "Boilers Tag ", "cell": "N1467", "label": "Boiler-7 FO Flow", "formula": "=AVERAGE(11-FT-703)", "python_fn": "tier1_phd_explorer_service.compute_tier1_sheet", "uom": "kg/h", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:11-FT-703"]},
    "Boilers Tag !R1467": {"tier": "Tier 1", "sheet": "Boilers Tag ", "cell": "R1467", "label": "Boiler-6 FG Flow", "formula": "=AVERAGE(11-FI-604)", "python_fn": "tier1_phd_explorer_service.compute_tier1_sheet", "uom": "kg/h", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:11-FI-604"]},
    "STGs tag !H1457": {"tier": "Tier 1", "sheet": "STGs tag ", "cell": "H1457", "label": "STG-5 Power Output", "formula": "=AVERAGE(TG5-GEN-MW)", "python_fn": "tier1_phd_explorer_service.compute_tier1_sheet", "uom": "MW", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:TG5-GEN-MW"]},
    "STEAm TAGS BL!N28": {"tier": "Tier 1", "sheet": "STEAm TAGS BL", "cell": "N28", "label": "STG-5 HP Steam Cons", "formula": "=AVERAGE(TG5-FI-5151)", "python_fn": "tier1_phd_explorer_service.compute_tier1_sheet", "uom": "TPH", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:TG5-FI-5151"]},
    "Furnace tags !D45": {"tier": "Tier 1", "sheet": "Furnace tags ", "cell": "D45", "label": "CDU Furnace O2", "formula": "=AVERAGE(GWA.01AI001.PV)", "python_fn": "tier1_phd_explorer_service.compute_tier1_sheet", "uom": "%", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:GWA.01AI001.PV"]},
    "Furnace tags !T45": {"tier": "Tier 1", "sheet": "Furnace tags ", "cell": "T45", "label": "CDU Stack Temp", "formula": "=AVERAGE(GWA.01TAH1509.PV)", "python_fn": "tier1_phd_explorer_service.compute_tier1_sheet", "uom": "oC", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:GWA.01TAH1509.PV"]},

    # --- Tier 2 ---
    "Summary !C9": {"tier": "Tier 2", "sheet": "Summary ", "cell": "C9", "label": "Total Corrected Steam Load (T01)", "formula": "=SUM(C4:C8)", "python_fn": "tier2_summary_steam_boilers.compute_summary_and_boilers_efficiency", "uom": "TPH", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Boilers Tag !F1467", "Boilers Tag !H1467"]},
    "Summary !D9": {"tier": "Tier 2", "sheet": "Summary ", "cell": "D9", "label": "TPS Total Fuel Gas (T01)", "formula": "=SUM(D4:D8)", "python_fn": "tier2_summary_steam_boilers.compute_summary_and_boilers_efficiency", "uom": "MT", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Boilers Tag !R1467", "MANUAL:B7_FG"]},
    "Summary !E9": {"tier": "Tier 2", "sheet": "Summary ", "cell": "E9", "label": "TPS Total Fuel Oil (T01)", "formula": "=SUM(E4:E8)", "python_fn": "tier2_summary_steam_boilers.compute_summary_and_boilers_efficiency", "uom": "MT", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Boilers Tag !L1467", "Boilers Tag !N1467"]},
    "Summary !B17": {"tier": "Tier 2", "sheet": "Summary ", "cell": "B17", "label": "Total STG Power (T02)", "formula": "=SUM(B14:B16)", "python_fn": "tier2_summary_steam_boilers.compute_summary_and_boilers_efficiency", "uom": "MW", "source_type": "FORMULA", "phd_tag": None, "inputs": ["STGs tag !H1457"]},
    "Daily Steam Balance!K16": {"tier": "Tier 2", "sheet": "Daily Steam Balance", "cell": "K16", "label": "STG-5 HP Steam Cons (T06)", "formula": "=+'STEAm TAGS BL'!N28", "python_fn": "tier2_summary_steam_boilers.compute_daily_steam_balance", "uom": "TPH", "source_type": "FORMULA", "phd_tag": None, "inputs": ["STEAm TAGS BL!N28"]},
    "Boilers Efficiency !N8": {"tier": "Tier 2", "sheet": "Boilers Efficiency ", "cell": "N8", "label": "Boiler-6 Thermal Efficiency (T07)", "formula": "=L8*100/M8", "python_fn": "tier2_summary_steam_boilers.compute_summary_and_boilers_efficiency", "uom": "%", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Boilers Tag !F1467", "Boilers Tag !L1467", "Boilers Tag !R1467"]},
    "Furnace efficiency !S23": {"tier": "Tier 2", "sheet": "Furnace efficiency ", "cell": "S23", "label": "CDU Furnace RHQ Efficiency (T10)", "formula": "=Q23-R23", "python_fn": "tier2_furnace_fuel_flare.compute_furnace_efficiency", "uom": "%", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Furnace tags !D45", "Furnace tags !T45"]},
    "Flare !D34": {"tier": "Tier 2", "sheet": "Flare ", "cell": "D34", "label": "Total Flare Loss (T14)", "formula": "=D33*24/1000", "python_fn": "tier2_furnace_fuel_flare.compute_flare", "uom": "MT/day", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:GWA.07FI04.PV"]},
    "Hydrogen balance!K50": {"tier": "Tier 2", "sheet": "Hydrogen balance", "cell": "K50", "label": "H2 Loss for the Day (T21)", "formula": "=K49*24", "python_fn": "tier2_hydrogen_crs.compute_hydrogen_balance", "uom": "kg/day", "source_type": "FORMULA", "phd_tag": None, "inputs": ["PHD:GWA.48FY1501.PV", "PHD:GWA.49FI1901A.PV"]},

    # --- Tier 3 (Daily E&L report) ---
    "Daily E&L report!E6": {"tier": "Tier 3", "sheet": "Daily E&L report", "cell": "E6", "label": "Crude Throughput (D3-02)", "formula": "='T''puts'!H3*0.853", "python_fn": "tier3_daily_el_service.compute_tier3_daily_el", "uom": "MT", "source_type": "FORMULA", "phd_tag": None, "inputs": ["T'puts!H3"]},
    "Daily E&L report!O13": {"tier": "Tier 3", "sheet": "Daily E&L report", "cell": "O13", "label": "Gross Refinery Fuel (D3-03)", "formula": "=SUM(O7:O12)", "python_fn": "tier3_daily_el_service.compute_tier3_daily_el", "uom": "MT", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Fuel and Flare tags !R51", "Fuel and Flare tags !H51", "Summary !D9", "Summary !E9", "MANUAL:COKE_INDMAX"]},
    "Daily E&L report!E7": {"tier": "Tier 3", "sheet": "Daily E&L report", "cell": "E7", "label": "Net Fuel Consumption (D3-02)", "formula": "=O13-4", "python_fn": "tier3_daily_el_service.compute_tier3_daily_el", "uom": "MT", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Daily E&L report!O13"]},
    "Daily E&L report!E10": {"tier": "Tier 3", "sheet": "Daily E&L report", "cell": "E10", "label": "Total Fuel & Loss (D3-02)", "formula": "=E7+E20", "python_fn": "tier3_daily_el_service.compute_tier3_daily_el", "uom": "MT", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Daily E&L report!E7", "Flare !D34"]},
    "Daily E&L report!E11": {"tier": "Tier 3", "sheet": "Daily E&L report", "cell": "E11", "label": "Fuel & Loss % on Crude (D3-02)", "formula": "=E8+E9", "python_fn": "tier3_daily_el_service.compute_tier3_daily_el", "uom": "%", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Daily E&L report!E6", "Daily E&L report!E10"]},
    "Daily E&L report!D46": {"tier": "Tier 3", "sheet": "Daily E&L report", "cell": "D46", "label": "132 KV Grid Power Avg (D3-09)", "formula": "=I46/24", "python_fn": "tier3_daily_el_service.compute_tier3_daily_el", "uom": "MW", "source_type": "FORMULA", "phd_tag": None, "inputs": ["MANUAL:GRID_I46"]},
    "Daily E&L report!E12": {"tier": "Tier 3", "sheet": "Daily E&L report", "cell": "E12", "label": "Daily MBN (D3-02 / D3-04)", "formula": "=+L23", "python_fn": "tier3_daily_el_service.compute_tier3_daily_el", "uom": "-", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Daily E&L report!E6", "Daily E&L report!E11", "Daily E&L report!O13", "Daily E&L report!D46", "MANUAL:NRGF_O22"]},
    "Daily E&L report!E13": {"tier": "Tier 3", "sheet": "Daily E&L report", "cell": "E13", "label": "Daily EII (D3-02)", "formula": "=E12*H12", "python_fn": "tier3_daily_el_service.compute_tier3_daily_el", "uom": "-", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Daily E&L report!E12", "MANUAL:EII_FACTOR"]},

    # --- Tier 4 (Final Reports) ---
    "Daily EII!H4": {"tier": "Tier 4", "sheet": "Daily EII", "cell": "H4", "label": "Daily EII (Standard vs Actual)", "formula": "=H3*100/H2", "python_fn": "tier4_final_reports_service.compute_daily_eii", "uom": "-", "source_type": "FORMULA", "phd_tag": None, "inputs": ["T'puts!H3", "Daily E&L report!E7", "Summary !B17", "Daily E&L report!D46"]},
    "Cumm MBNEII!L10": {"tier": "Tier 4", "sheet": "Cumm MBNEII", "cell": "L10", "label": "Cumulative MBN", "formula": "=M5/L7", "python_fn": "tier4_final_reports_service.compute_cumm_mbneii", "uom": "-", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Daily E&L report!E6", "Daily E&L report!E10", "Daily E&L report!D46"]},
    "Cumm MBNEII!L11": {"tier": "Tier 4", "sheet": "Cumm MBNEII", "cell": "L11", "label": "Cumulative EII", "formula": "=L10*1.26", "python_fn": "tier4_final_reports_service.compute_cumm_mbneii", "uom": "-", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Cumm MBNEII!L10", "MANUAL:EII_FACTOR"]},
    "RHQ ENCON DOR!C22": {"tier": "Tier 4", "sheet": "RHQ ENCON DOR", "cell": "C22", "label": "RHQ ENCON Day's EII", "formula": "=+'Daily E&L report'!E13", "python_fn": "tier4_final_reports_service.compute_rhq_encon_dor", "uom": "-", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Daily E&L report!E13", "Furnace efficiency !S23", "Boilers Efficiency !N8"]},
    "GR ENCON DOR!C23": {"tier": "Tier 4", "sheet": "GR ENCON DOR", "cell": "C23", "label": "GR ENCON Day's EII", "formula": "=+'Daily E&L report'!E13", "python_fn": "tier4_final_reports_service.compute_gr_encon_dor", "uom": "-", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Daily E&L report!E13", "Daily E&L report!E7", "Summary !B17", "Daily E&L report!D46"]},
    "TPS DOR!D9": {"tier": "Tier 4", "sheet": "TPS DOR", "cell": "D9", "label": "TPS DOR Total Steam Gen", "formula": "=SUM(D4:D8)", "python_fn": "tier4_final_reports_service.compute_tps_dor", "uom": "TPH", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Summary !C9", "Summary !B17", "Daily E&L report!D46"]},
    "Day Wise T'put, MBN, FL, EII!J3": {"tier": "Tier 4", "sheet": "Day Wise T'put, MBN, FL, EII", "cell": "J3", "label": "Day-Wise Summary EII", "formula": "=+'Daily E&L report'!E13", "python_fn": "tier4_final_reports_service.compute_day_wise_summary", "uom": "-", "source_type": "FORMULA", "phd_tag": None, "inputs": ["Daily E&L report!E6", "Daily E&L report!E7", "Daily E&L report!E11", "Daily E&L report!E12", "Daily E&L report!E13"]},
}


def list_lineage_nodes(tier_filter: str | None = None) -> list[str]:
    """Return sorted node IDs, optionally filtered by tier."""
    nodes = [k for k, v in LINEAGE_NODES.items() if tier_filter is None or v["tier"] == tier_filter]
    return sorted(nodes)


def detect_cycles() -> list[list[str]]:
    """Detect any circular dependencies in LINEAGE_NODES (returns [] when DAG is clean)."""
    cycles: list[list[str]] = []
    visited: set[str] = set()
    stack: list[str] = []
    in_stack: set[str] = set()

    def _dfs(nid: str) -> None:
        visited.add(nid)
        in_stack.add(nid)
        stack.append(nid)
        for up in LINEAGE_NODES.get(nid, {}).get("inputs", []):
            if up not in LINEAGE_NODES:
                continue
            if up in in_stack:
                idx = stack.index(up)
                cycles.append(stack[idx:] + [up])
            elif up not in visited:
                _dfs(up)
        stack.pop()
        in_stack.remove(nid)

    for node_id in LINEAGE_NODES:
        if node_id not in visited:
            _dfs(node_id)
    return cycles


def trace_backward(node_id: str, report_date: date) -> dict[str, Any]:
    """Trace backward from any Tier 4/3/2/1 node to PHD tags, MySQL readings, and Manual inputs."""
    if node_id not in LINEAGE_NODES:
        raise ValueError(f"Unknown lineage node: {node_id!r}")

    visited: set[str] = set()
    chain: list[dict[str, Any]] = []
    edges: list[tuple[str, str]] = []
    phd_tags: list[str] = []
    manual_inputs: list[dict[str, Any]] = []

    def _walk(nid: str, depth: int) -> None:
        node = LINEAGE_NODES.get(nid)
        if not node:
            return
        if nid not in visited:
            visited.add(nid)
            chain.append({"depth": depth, "node_id": nid, **node})
            if node["source_type"] == "PHD" and node["phd_tag"]:
                phd_tags.append(node["phd_tag"])
            if node["source_type"] == "MANUAL_CONSTANT":
                manual_inputs.append({"node_id": nid, "sheet": node["sheet"], "cell": node["cell"], "label": node["label"], "formula": node["formula"]})
        for up in node.get("inputs", []):
            edges.append((up, nid))
            _walk(up, depth + 1)

    _walk(node_id, 0)

    win_start = datetime.combine(report_date - timedelta(days=1), time(7, 0)).strftime("%Y-%m-%d %H:%M")
    win_end = datetime.combine(report_date, time(7, 0)).strftime("%Y-%m-%d %H:%M")
    phd_stats = get_tag_window_stats(report_date, phd_tags) if phd_tags else {}
    phd_details = []
    for tag in sorted(set(phd_tags)):
        st = phd_stats.get(tag, {})
        phd_details.append({
            "phd_tag": tag,
            "tag_id": st.get("tag_id"),
            "window": f"{win_start} to {win_end}",
            "sample_count": st.get("sample_count", 0),
            "avg": st.get("avg"),
            "min": st.get("min"),
            "max": st.get("max"),
            "confidence": st.get("confidence"),
        })

    return {
        "root_node": node_id,
        "report_date": report_date.strftime("%Y-%m-%d"),
        "chain": chain,
        "edges": sorted(set(edges)),
        "phd_details": phd_details,
        "manual_inputs": manual_inputs,
        "cycles_detected": detect_cycles(),
    }


def trace_forward(node_id: str) -> dict[str, Any]:
    """Trace forward from any PHD tag or Tier 1/2/3 node to all dependent downstream outputs."""
    if node_id not in LINEAGE_NODES:
        raise ValueError(f"Unknown lineage node: {node_id!r}")

    rev_adj: dict[str, list[str]] = {k: [] for k in LINEAGE_NODES}
    for dst, meta in LINEAGE_NODES.items():
        for src in meta.get("inputs", []):
            if src in rev_adj:
                rev_adj[src].append(dst)

    visited: set[str] = set()
    downstream: list[dict[str, Any]] = []
    edges: list[tuple[str, str]] = []

    def _walk(nid: str, depth: int) -> None:
        if nid not in visited:
            visited.add(nid)
            meta = LINEAGE_NODES[nid]
            downstream.append({"depth": depth, "node_id": nid, **meta})
        for nxt in rev_adj.get(nid, []):
            edges.append((nid, nxt))
            _walk(nxt, depth + 1)

    _walk(node_id, 0)
    return {
        "source_node": node_id,
        "downstream": downstream,
        "edges": sorted(set(edges)),
    }


def build_lineage_figure(chain_nodes: list[dict[str, Any]], edges: list[tuple[str, str]], title: str) -> go.Figure:
    """Build an interactive Plotly layered dependency graph."""
    tier_x = {"PHD Tag": 0.0, "Manual": 0.0, "Tier 1": 1.0, "Tier 2": 2.0, "Tier 3": 3.0, "Tier 4": 4.0}
    tier_color = {"PHD Tag": "#0F766E", "Manual": "#B45309", "Tier 1": "#1D4ED8", "Tier 2": "#4338CA", "Tier 3": "#0B2545", "Tier 4": "#7C2D12"}

    by_tier: dict[float, list[dict[str, Any]]] = {}
    for n in chain_nodes:
        x = tier_x.get(n["tier"], 2.0)
        by_tier.setdefault(x, []).append(n)

    pos: dict[str, tuple[float, float]] = {}
    for x, group in by_tier.items():
        for idx, n in enumerate(group):
            y = -(idx - (len(group) - 1) / 2.0)
            pos[n["node_id"]] = (x, y)

    edge_x, edge_y = [], []
    for src, dst in edges:
        if src in pos and dst in pos:
            x0, y0 = pos[src]
            x1, y1 = pos[dst]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

    fig = go.Figure()
    if edge_x:
        fig.add_trace(go.Scatter(x=edge_x, y=edge_y, mode="lines", line=dict(width=1.5, color="#94A3B8"), hoverinfo="none", showlegend=False))

    for t_name, x_val in [("PHD Tag", 0.0), ("Manual", 0.0), ("Tier 1", 1.0), ("Tier 2", 2.0), ("Tier 3", 3.0), ("Tier 4", 4.0)]:
        subset = [n for n in chain_nodes if n["tier"] == t_name]
        if not subset:
            continue
        fig.add_trace(
            go.Scatter(
                x=[pos[n["node_id"]][0] for n in subset],
                y=[pos[n["node_id"]][1] for n in subset],
                mode="markers+text",
                name=t_name,
                text=[n["node_id"].split("!")[-1] for n in subset],
                textposition="top center",
                hovertext=[f"<b>{n['node_id']}</b><br>{n['label']}<br>Formula: {n['formula']}<br>UOM: {n['uom']}" for n in subset],
                hoverinfo="text",
                marker=dict(size=14, color=tier_color[t_name], line=dict(width=1.5, color="#FFFFFF")),
            )
        )

    fig.update_layout(
        title=title,
        height=420,
        margin=dict(l=20, r=20, t=45, b=20),
        xaxis=dict(tickvals=[0, 1, 2, 3, 4], ticktext=["PHD / Manual", "Tier 1", "Tier 2", "Tier 3", "Tier 4"], showgrid=False, zeroline=False),
        yaxis=dict(showticklabels=False, showgrid=False, zeroline=False),
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#FFFFFF",
    )
    return fig
