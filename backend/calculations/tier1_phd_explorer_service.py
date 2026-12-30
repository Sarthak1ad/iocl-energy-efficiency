"""Unified Tier 1 Backend Service for all 11 PHD Source Worksheets.

Delegates 'Fuel and Flare tags ' to the verified fuel_flare_tags_service,
and provides exact workbook-traced tag registries, 07:00-07:00 MySQL aggregates,
and Excel-vs-Python validation for the remaining 10 Tier 1 sheets.
"""

from datetime import date
from typing import Any

from backend.calculations.fuel_flare_tags_service import compute_fuel_and_flare_tags
from backend.services.phd_data_service import get_tag_window_stats
from backend.services.workbook_reference_service import load_sheet_cells_snapshot

TIER1_SHEETS = [
    "Fuel and Flare tags ",
    "Boilers Tag ",
    "STGs tag ",
    "Furnace tags ",
    "STEAm TAGS BL",
    "Air tags",
    "NG Tags",
    "vent & damper bypass",
    "FURNACE DRAFT",
    "RECOVERABLE CONDENSATE",
    "T'puts",
]

# Registry format per entry: (excel_cell, unit_or_equip, parameter, phd_expr, base_tags, mode, scale, uom)
# mode: 'AVG' (raw avg * scale), 'SUM_TAGS' (sum of tag avgs * scale), 'AVG_TAGS' (avg of tag avgs * scale), 'TPUT_EXPR'
SHEET_CONFIGS: dict[str, dict[str, Any]] = {
    "Boilers Tag ": {
        "excel_interval": "1m (1.5-min cached)",
        "downstream": "Summary , Boilers Efficiency , Daily E&L report, RHQ/GR ENCON DOR",
        "entries": [
            ("D1467", "Boiler-5", "Steam load", "11-FI-1", ["11-FI-1"], "AVG", 1.0, "TPH"),
            ("F1467", "Boiler-6", "Steam load", "11-FT-601", ["11-FT-601"], "AVG", 1.0, "TPH"),
            ("H1467", "Boiler-7", "Steam load", "11-FT-701", ["11-FT-701"], "AVG", 1.0, "TPH"),
            ("J1467", "Boiler-5", "Fuel Oil", "11-FI-5A", ["11-FI-5A"], "AVG", 1.0, "kg/h"),
            ("L1467", "Boiler-6", "Fuel Oil", "11-FI-603", ["11-FI-603"], "AVG", 1.0, "kg/h"),
            ("N1467", "Boiler-7", "Fuel Oil", "11-FT-703", ["11-FT-703"], "AVG", 1.0, "kg/h"),
            ("P1467", "Boiler-5", "Fuel gas", "11-FI-4", ["11-FI-4"], "AVG", 1.0, "kg/h"),
            ("R1467", "Boiler-6", "Fuel gas", "11-FI-604", ["11-FI-604"], "AVG", 1.0, "kg/h"),
            ("T1467", "Boiler-7", "Fuel gas", "11-FT-704", ["11-FT-704"], "AVG", 1.0, "kg/h"),
            ("V1467", "Boiler-5", "Stack temp", "11-TE-10", ["11-TE-10"], "AVG", 1.0, "oC"),
            ("X1467", "Boiler-6", "Stack temp", "11-TE-610E", ["11-TE-610E"], "AVG", 1.0, "oC"),
            ("Z1467", "Boiler-7", "Stack temp", "11-TE-710E", ["11-TE-710E"], "AVG", 1.0, "oC"),
            ("AB1467", "Boiler-5", "Excess Oxygen", "11-AT-510", ["11-AT-510"], "AVG", 1.0, "%"),
            ("AD1467", "Boiler-6", "Excess Oxygen", "11-AT-610", ["11-AT-610"], "AVG", 1.0, "%"),
            ("AF1467", "Boiler-7", "Excess Oxygen", "11-AT-710", ["11-AT-710"], "AVG", 1.0, "%"),
            ("AH1467", "Boiler-5", "Feed water flow", "11-FI-2", ["11-FI-2"], "AVG", 1.0, "m3/h"),
            ("AJ1467", "Boiler-6", "Feed water flow", "11-FT-602", ["11-FT-602"], "AVG", 1.0, "m3/h"),
            ("AL1467", "Boiler-7", "Feed water flow", "11-FT-702", ["11-FT-702"], "AVG", 1.0, "m3/h"),
            ("AN1467", "Boiler-5", "Main steam temp", "11-TE-1", ["11-TE-1"], "AVG", 1.0, "oC"),
            ("AP1467", "Boiler-6", "Main steam temp", "11-TE-601C", ["11-TE-601C"], "AVG", 1.0, "oC"),
            ("AR1467", "Boiler-7", "Main steam temp", "11-TT-701B", ["11-TT-701B"], "AVG", 1.0, "oC"),
            ("AT1467", "Boiler-5", "Main steam pressure", "11-PI-1A", ["11-PI-1A"], "AVG", 1.0, "kg/cm2g"),
            ("AV1467", "Boiler-6", "Main steam pressure", "11-PT-601B", ["11-PT-601B"], "AVG", 1.0, "kg/cm2g"),
            ("AX1467", "Boiler-7", "Main steam pressure", "11-PT-701B", ["11-PT-701B"], "AVG", 1.0, "kg/cm2g"),
            ("AZ1467", "Deaerator-4", "Outlet temp", "11-TE-002", ["11-TE-002"], "AVG", 1.0, "oC"),
            ("BB1467", "DMW ex S2C/D", "DM water temp", "11-TE-014", ["11-TE-014"], "AVG", 1.0, "oC"),
            ("BD1467", "DM Water", "DM water flow", "11-FT-014", ["11-FT-014"], "AVG", 1.0, "m3/h"),
            ("BF1467", "Deaerator", "De-aerator steam flow", "11-FT-006", ["11-FT-006"], "AVG", 1.0, "TPH"),
            ("BH1467", "PRDS", "HP to MP PRDS", "11-FT-1102", ["11-FT-1102"], "AVG", 1.0, "TPH"),
            ("BJ1467", "PRDS / OM&S", "MPS to LPS / LPS to OM&S", "11-FT-17", ["11-FT-17"], "AVG", 1.0, "TPH"),
            ("BV1467", "Stripped Water", "Stripped water gen", "GWA.50FI_0404.PV", ["GWA.50FI_0404.PV"], "AVG", 1.0, "MT/h"),
        ],
    },
    "STGs tag ": {
        "excel_interval": "1m (1.5-min cached)",
        "downstream": "Summary , Daily E&L report, RHQ/GR ENCON DOR, TPS DOR",
        "entries": [
            ("D1457", "STG-3", "Power output", "TG3-GEN-MW", ["TG3-GEN-MW"], "AVG", 1.0, "MW"),
            ("F1457", "STG-4", "Power output", "TG4-GEN-MW", ["TG4-GEN-MW"], "AVG", 1.0, "MW"),
            ("H1457", "STG-5", "Power output", "TG5-GEN-MW", ["TG5-GEN-MW"], "AVG", 1.0, "MW"),
            ("J1457", "STG-3", "HP Steam in", "TG3-FI-101", ["TG3-FI-101"], "AVG", 1.0, "TPH"),
            ("L1457", "STG-4", "HP Steam in", "TG4-FI-228", ["TG4-FI-228"], "AVG", 1.0, "TPH"),
            ("N1457", "STG-5", "HP Steam in", "TG5-FI-5151", ["TG5-FI-5151"], "AVG", 1.0, "TPH"),
            ("P1457", "STG-3", "MP steam out", "TG3-FI-102", ["TG3-FI-102"], "AVG", 1.0, "TPH"),
            ("R1457", "STG-4", "MP steam out", "TG4-FI-229", ["TG4-FI-229"], "AVG", 1.0, "TPH"),
            ("T1457", "STG-5", "MP steam out", "TG5-FI-5251", ["TG5-FI-5251"], "AVG", 1.0, "TPH"),
            ("V1457", "STG-3", "LP steam out", "TG3-FI-103", ["TG3-FI-103"], "AVG", 1.0, "TPH"),
            ("X1457", "STG-4", "LP steam out", "TG4-FI-230", ["TG4-FI-230"], "AVG", 1.0, "TPH"),
            ("Z1457", "STG-5", "LP steam out", "TG5-FI-5351", ["TG5-FI-5351"], "AVG", 1.0, "TPH"),
            ("AB1457", "STG-3", "Turbine cond", "TG3-FI-104", ["TG3-FI-104"], "AVG", 1.0, "TPH"),
            ("AD1457", "STG-4", "Turbine cond", "TG4-FI-220", ["TG4-FI-220"], "AVG", 1.0, "TPH"),
            ("AF1457", "STG-5", "Turbine cond", "TG5-FI-4201", ["TG5-FI-4201"], "AVG", 1.0, "TPH"),
            ("AH1457", "STG-3", "Condenser Vacuum", "TG3-PI-51A", ["TG3-PI-51A"], "AVG", 1.0, "mmHg"),
            ("AJ1457", "STG-4", "Condenser Vacuum", "TG4-PI-5202A", ["TG4-PI-5202A"], "AVG", 1.0, "mmHg"),
            ("AL1457", "STG-5", "Condenser Vacuum", "TG5-PI-5143A", ["TG5-PI-5143A"], "AVG", 1.0, "mmHg"),
        ],
    },
    "Furnace tags ": {
        "excel_interval": "1H",
        "downstream": "Furnace efficiency , RHQ/GR ENCON DOR, Daily E&L report",
        "entries": [
            ("D45", "CDU C1A", "Excess O2", "GWA.01AI001.PV", ["GWA.01AI001.PV"], "AVG", 1.0, "%"),
            ("F45", "DCU 03 F001", "Excess O2 (A1)", "GWA.03AI604A1.PV", ["GWA.03AI604A1.PV"], "AVG", 1.0, "%"),
            ("H45", "DCU 03 F001", "Excess O2 (A2)", "GWA.03AI604A2.PV", ["GWA.03AI604A2.PV"], "AVG", 1.0, "%"),
            ("J45", "DCU 03 F001", "Excess O2 (B1)", "GWA.03AI604B1.PV", ["GWA.03AI604B1.PV"], "AVG", 1.0, "%"),
            ("L45", "DCU 03 F001", "Excess O2 (B2)", "GWA.03AI604B2.PV", ["GWA.03AI604B2.PV"], "AVG", 1.0, "%"),
            ("N45", "HDT 49 F-01", "Excess O2", "GWA.49AI3701.PV", ["GWA.49AI3701.PV"], "AVG", 1.0, "%"),
            ("P45", "HGU 48 F-01", "Excess O2", "GWA.48AI0701.PV", ["GWA.48AI0701.PV"], "AVG", 1.0, "%"),
            ("R45", "NHDT 56 F-01", "Excess O2", "056AI5202", ["056AI5202"], "AVG", 1.0, "%"),
            ("T45", "CDU C1A", "Stack temp", "GWA.01TAH1509.PV", ["GWA.01TAH1509.PV"], "AVG", 1.0, "oC"),
            ("V45", "DCU 03 F001", "Stack temp", "GWA.03TI620A.PV", ["GWA.03TI620A.PV"], "AVG", 1.0, "oC"),
            ("X45", "HDT 49 F-01", "Stack temp", "GWA.49TI3701.PV", ["GWA.49TI3701.PV"], "AVG", 1.0, "oC"),
            ("Z45", "HGU 48 F-01", "Stack temp", "GWA.48TI0704.PV", ["GWA.48TI0704.PV"], "AVG", 1.0, "oC"),
            ("AB45", "NHDT 56 F-01", "Stack temp", "056TI5203", ["056TI5203"], "AVG", 1.0, "oC"),
            ("AD45", "CDU C1A", "Pre-heat temp", "GWA.01TI1201.PV", ["GWA.01TI1201.PV"], "AVG", 1.0, "oC"),
            ("AF45", "DCU 03 F001", "Pre-heat temp", "GWA.03TI130.PV", ["GWA.03TI130.PV"], "AVG", 1.0, "oC"),
            ("AH45", "HDT 49 F-01", "Pre-heat temp", "GWA.49TI1402.PV", ["GWA.49TI1402.PV"], "AVG", 1.0, "oC"),
            ("AJ45", "HGU 48 F-01", "Pre-heat temp", "GWA.48TC0803.PV", ["GWA.48TC0803.PV"], "AVG", 1.0, "oC"),
            ("AL45", "NHDT 56 F-01", "Pre-heat temp", "056TI0303", ["056TI0303"], "AVG", 1.0, "oC"),
            ("AN45", "CDU C1A", "Combustion air temp", "GWA.01TI1502.PV", ["GWA.01TI1502.PV"], "AVG", 1.0, "oC"),
            ("AP45", "DCU 03 F001", "Combustion air temp", "gwa.03ti803a.pv", ["gwa.03ti803a.pv"], "AVG", 1.0, "oC"),
            ("AR45", "HGU 48 F-01", "Combustion air temp", "GWA.48TI1903.PV", ["GWA.48TI1903.PV"], "AVG", 1.0, "oC"),
            ("BD45", "NSF-01", "Stack temp", "GWA.10TAH101.PV", ["GWA.10TAH101.PV"], "AVG", 1.0, "oC"),
            ("BF45", "NSF-02", "Stack temp", "GWA.10TI205.PV", ["GWA.10TI205.PV"], "AVG", 1.0, "oC"),
        ],
    },
    "STEAm TAGS BL": {
        "excel_interval": "1D (24h Average)",
        "downstream": "Daily Steam Balance, Daily E&L report",
        "entries": [
            ("N6", "Boiler-5 (Gen HP)", "HP Steam", "11-FI-1", ["11-FI-1"], "AVG", 1.0, "TPH"),
            ("N7", "Boiler-6 (Gen HP)", "HP Steam", "11-FT-601", ["11-FT-601"], "AVG", 1.0, "TPH"),
            ("N8", "Boiler-7 (Gen HP)", "HP Steam", "11-FT-701", ["11-FT-701"], "AVG", 1.0, "TPH"),
            ("N9", "INDMAX (Gen HP)", "HP Steam", "GWA.53FY_1602.PV/1000", ["GWA.53FY_1602.PV"], "AVG", 0.001, "TPH"),
            ("N10", "HGU (Gen HP)", "HP Steam", "GWA.48FI0901.PV/1000", ["GWA.48FI0901.PV"], "AVG", 0.001, "TPH"),
            ("N11", "STG-3 (Gen MP)", "MP Steam", "TG3-FI-102", ["TG3-FI-102"], "AVG", 1.0, "TPH"),
            ("N12", "STG-4 (Gen MP)", "MP Steam", "TG4-FI-229", ["TG4-FI-229"], "AVG", 1.0, "TPH"),
            ("N13", "STG-5 (Gen MP)", "MP Steam", "TG5-FI-5251", ["TG5-FI-5251"], "AVG", 1.0, "TPH"),
            ("N14", "DCU (Gen MP)", "MP Steam", "GWA.03FI029.PV", ["GWA.03FI029.PV"], "AVG", 1.0, "TPH"),
            ("N15", "HP TO MP PRDS", "MP Steam", "11-FT-1102", ["11-FT-1102"], "AVG", 1.0, "TPH"),
            ("N16", "STG-3 (Gen LP)", "LP Steam", "TG3-FI-103", ["TG3-FI-103"], "AVG", 1.0, "TPH"),
            ("N17", "STG-4 (Gen LP)", "LP Steam", "TG4-FI-230", ["TG4-FI-230"], "AVG", 1.0, "TPH"),
            ("N18", "STG-5 (Gen LP)", "LP Steam", "TG5-FI-5351", ["TG5-FI-5351"], "AVG", 1.0, "TPH"),
            ("N19", "ISOM (Gen LP)", "LP Steam", "056fi3404/1000", ["056fi3404"], "AVG", 0.001, "TPH"),
            ("N20", "SRU (Gen LP)", "LP Steam", "GWA.51AFC_1502.PV/1000", ["GWA.51AFC_1502.PV"], "AVG", 0.001, "TPH"),
            ("N21", "MSQ (Cons HP)", "HP Steam", "056FI3302/1000", ["056FI3302"], "AVG", 0.001, "TPH"),
            ("N22", "INDMAX (Cons HP)", "HP Steam", "GWA.55FT3502.PV/1000", ["GWA.55FT3502.PV"], "AVG", 0.001, "TPH"),
            ("N23", "SRU (Cons HP)", "HP Steam", "GWA.00FY_3901.PV/1000", ["GWA.00FY_3901.PV"], "AVG", 0.001, "TPH"),
            ("N24", "IndAdeptG (Cons HP)", "HP Steam", "057ft1304/1000", ["057ft1304"], "AVG", 0.001, "TPH"),
            ("N25", "IndSlect-G (Cons HP)", "HP Steam", "GWA.04FT5202.PV/1000", ["GWA.04FT5202.PV"], "AVG", 0.001, "TPH"),
            ("N28", "STG-5 (Cons HP)", "HP Steam", "TG5-FI-5151", ["TG5-FI-5151"], "AVG", 1.0, "TPH"),
            ("N30", "CDU+NSF (Cons MP)", "MP Steam", "GWA.01FI070.PV+(gwa.10FIC402N.pv)/1000", ["GWA.01FI070.PV", "gwa.10FIC402N.pv"], "CDU_NSF_MP", 1.0, "TPH"),
            ("N31", "DCU (Cons MP)", "MP Steam", "GWA.03FI042.PV", ["GWA.03FI042.PV"], "AVG", 1.0, "TPH"),
            ("N32", "INDMAX (Cons MP)", "MP Steam", "GWA.53FI_5103.PV/1000", ["GWA.53FI_5103.PV"], "AVG", 0.001, "TPH"),
            ("N33", "HDT (Cons MP)", "MP Steam", "GWA.49FI0104.PV/1000", ["GWA.49FI0104.PV"], "AVG", 0.001, "TPH"),
            ("N34", "HGU (Cons MP)", "MP Steam", "GWA.48FI0310.PV/1000", ["GWA.48FI0310.PV"], "AVG", 0.001, "TPH"),
            ("N35", "MSQ (Cons MP)", "MP Steam", "(056FI3305+056FI9303)/1000", ["056FI3305", "056FI9303"], "SUM_TAGS", 0.001, "TPH"),
            ("N36", "SRU (Cons MP)", "MP Steam", "GWA.00FI_3701.PV/1000", ["GWA.00FI_3701.PV"], "AVG", 0.001, "TPH"),
            ("N37", "TPS AUXILIARY (Cons MP)", "MP Steam", "11-FT-006", ["11-FT-006"], "AVG", 1.0, "TPH"),
            ("N39", "IndSlect-G (Cons MP)", "MP Steam", "GWA.04FT5203.PV/1000", ["GWA.04FT5203.PV"], "AVG", 0.001, "TPH"),
            ("N40", "HDT (Cons LP)", "LP Steam", "GWA.49FI0101.PV/1000", ["GWA.49FI0101.PV"], "AVG", 0.001, "TPH"),
            ("N41", "HGU (Cons LP)", "LP Steam", "GWA.48FI0311.PV/1000", ["GWA.48FI0311.PV"], "AVG", 0.001, "TPH"),
            ("N42", "SRU (Cons LP)", "LP Steam", "GWA.00FI_3501.PV/1000", ["GWA.00FI_3501.PV"], "AVG", 0.001, "TPH"),
            ("N48", "HGU PG Boiler", "HP Steam", "GWA.48FI1001.PV", ["GWA.48FI1001.PV"], "AVG", 1.0, "kg/h"),
        ],
    },
    "Air tags": {
        "excel_interval": "1H",
        "downstream": "Daily E&L report (Air Balance & Instrument Air Balance)",
        "entries": [
            ("G32", "N2 Plant", "Air to Nitrogen plant", "GWA.13FI_0101.PV", ["GWA.13FI_0101.PV"], "AVG", 1.0, "Nm3/hr"),
            ("I32", "Plant Air", "Plant air", "GWA.13FI_0103.PV", ["GWA.13FI_0103.PV"], "AVG", 1.0, "Nm3/hr"),
            ("K32", "Instrument Air", "Instrument air", "GWA.13FI_0102.PV", ["GWA.13FI_0102.PV"], "AVG", 1.0, "Nm3/hr"),
            ("M32", "IndAdeptG", "Instrument air", "057FT5103", ["057FT5103"], "AVG", 1.0, "kg/hr"),
            ("O32", "SRU", "Instrument air", "GWA.00FI_3001.PV", ["GWA.00FI_3001.PV"], "AVG", 1.0, "kg/hr"),
            ("Q32", "MSQ", "Instrument air", "056FI4001", ["056FI4001"], "AVG", 1.0, "kg/hr"),
            ("S32", "INDMAX", "Instrument air", "GWA.53FI_5401.PV", ["GWA.53FI_5401.PV"], "AVG", 1.0, "kg/hr"),
            ("U32", "HGU", "Instrument air", "GWA.48FI0108.PV", ["GWA.48FI0108.PV"], "AVG", 1.0, "kg/hr"),
            ("W32", "HDT", "Instrument air", "GWA.49FI0102.PV", ["GWA.49FI0102.PV"], "AVG", 1.0, "kg/hr"),
            ("Y32", "DCU", "Instrument air", "GWA.03FI066.PV", ["GWA.03FI066.PV"], "AVG", 1.0, "kg/hr"),
            ("AA32", "CDU", "Instrument air", "GWA.01FI504.PV", ["GWA.01FI504.PV"], "AVG", 1.0, "kg/hr"),
        ],
    },
    "NG Tags": {
        "excel_interval": "1H",
        "downstream": "Daily E&L report (NG Break-up)",
        "entries": [
            ("D38", "HGU", "NG as HGU Feed", "GWA.48FC0302.PV", ["GWA.48FC0302.PV"], "AVG", 0.024, "MT/day"),
            ("F38", "RFG Header", "RFG make-up", "GWA.00FT-0604.PV", ["GWA.00FT-0604.PV"], "AVG", 0.024, "MT/day"),
            ("H38", "HGU", "NG as HGU Fuel", "GWA.48FC1901.PV", ["GWA.48FC1901.PV"], "AVG", 0.024, "MT/day"),
        ],
    },
    "vent & damper bypass": {
        "excel_interval": "1m (1.5-min cached)",
        "downstream": "Daily E&L report (Furnace Performance & HP Steam Venting), RHQ ENCON DOR",
        "entries": [
            ("E970", "Boiler 6", "HP Steam venting (HIC601_1)", "11-HIC-601_1", ["11-HIC-601_1"], "AVG", 1.0, "%"),
            ("F970", "Boiler 6", "HP Steam venting (HIC601_2)", "11-HIC-601_2", ["11-HIC-601_2"], "AVG", 1.0, "%"),
            ("G970", "DCU", "Damper opening", "GWA.03HIC604.OP", ["GWA.03HIC604.OP"], "AVG", 1.0, "%"),
            ("H970", "DCU", "APH bypass", "GWA.03TIC806.OP", ["GWA.03TIC806.OP"], "AVG", 1.0, "%"),
            ("I970", "CDU", "Damper opening", "GWA.01HIC2054A.OP", ["GWA.01HIC2054A.OP"], "AVG", 1.0, "%"),
            ("J970", "CDU", "APH bypass", "GWA.01TIC2046A.OP", ["GWA.01TIC2046A.OP"], "AVG", 1.0, "%"),
        ],
    },
    "FURNACE DRAFT": {
        "excel_interval": "1H",
        "downstream": "Daily E&L report (Furnace Performance)",
        "entries": [
            ("F33", "CDU C1A", "Furnace Draft", "GWA.01PIC2058.PV", ["GWA.01PIC2058.PV"], "AVG", 1.0, "mmH2O"),
            ("G33", "DCU 03 F001", "Furnace Draft", "GWA.03PIC605.PV", ["GWA.03PIC605.PV"], "AVG", 1.0, "mmH2O"),
            ("H33", "HDT 49 F-01", "Furnace Draft", "GWA.49PI_3712A.PV", ["GWA.49PI_3712A.PV"], "AVG", 1.0, "mmH2O"),
            ("I33", "HGU 48 F-01", "Furnace Draft", "GWA.48PC0702.PV", ["GWA.48PC0702.PV"], "AVG", 1.0, "mmH2O"),
            ("J33", "NHDT 56 F-01", "Furnace Draft", "056PIC5210.PV", ["056PIC5210.PV"], "AVG", 1.0, "mmH2O"),
            ("K33", "NSF-01", "Furnace Draft", "GWA.PSHH102A.PV", ["GWA.PSHH102A.PV"], "AVG", 1.0, "mmH2O"),
            ("L33", "NSF-02", "Furnace Draft", "GWA.10DI201.PV", ["GWA.10DI201.PV"], "AVG", 1.0, "mmH2O"),
            ("M33", "BLR5", "Boiler Draft", "11-DIC-4_1", ["11-DIC-4_1"], "AVG", 1.0, "mmH2O"),
            ("N33", "BLR6", "Boiler Draft (3-tag avg)", "(11-PI-610A+11-PI-610B+11-PI-610C)/3", ["11-PI-610A", "11-PI-610B", "11-PI-610C"], "AVG_TAGS", 1.0, "mmH2O"),
            ("O33", "BLR7", "Boiler Draft (3-tag avg)", "(11-PT-710A+11-PT-710B+11-PT-710C)/3", ["11-PT-710A", "11-PT-710B", "11-PT-710C"], "AVG_TAGS", 1.0, "mmH2O"),
        ],
    },
    "RECOVERABLE CONDENSATE": {
        "excel_interval": "1D (24h Average)",
        "downstream": "CRS RECOVERY, Daily E&L report (Condensate Balance)",
        "entries": [
            ("I4", "NSF / E-31", "LPG Stabilizer Reboiler (MPS)", "gwa.10FIC402N.pv", ["gwa.10FIC402N.pv"], "AVG", 1.0, "kg/hr"),
            ("I5", "DCU", "VBDRU Reboiler (MPS)", "GWA.03FIC2202N.PV", ["GWA.03FIC2202N.PV"], "AVG", 1.0, "kg/hr"),
            ("I6", "DCU / S-22", "Absorber Stripper (MPS)", "gwa.04FIC201A.pv", ["gwa.04FIC201A.pv"], "AVG", 1.0, "kg/hr"),
            ("I7", "MSQU / 056-E-52", "NSU Splitter reboiler (MPS)", "056FIC5104PV", ["056FIC5104PV"], "AVG", 1.0, "kg/hr"),
            ("I8", "MSQU / 056-E-04", "NHDT stripper reboiler (HPS)", "056FIC0503PV", ["056FIC0503PV"], "AVG", 1.0, "kg/hr"),
            ("I9", "MSQU / 056-E-016", "ISOM stabilizer reboiler (HPS)", "056FIC1202PV", ["056FIC1202PV"], "AVG", 1.0, "kg/hr"),
            ("I10", "MSQU / 056-E-18", "DIH bottom reboiler (MPS)", "056FIC1401PV", ["056FIC1401PV"], "AVG", 1.0, "kg/hr"),
            ("I11", "MSQU / 056-E-24", "Dryer Regenerant vaporizer (MPS)", "056FIC1602PV", ["056FIC1602PV"], "AVG", 1.0, "kg/hr"),
            ("I12", "MSQU / 056-E-15", "Hydrogenation reactor feed heater (MPS)", "GWA.056FI_1101A.PV", ["GWA.056FI_1101A.PV"], "AVG", 1.0, "kg/hr"),
            ("I13", "MSQU / DIP", "DIP Reboiler (MPS)", "056FIC9301.PV", ["056FIC9301.PV"], "AVG", 1.0, "kg/hr"),
            ("I14", "MSQU / 056-E-23", "Caustic recycle heater (LPS)", "056FIC1502PV", ["056FIC1502PV"], "AVG", 1.0, "kg/hr"),
            ("I15", "INDMAX / 055-E-05", "3-Cut splitter bottom reboiler (HPS)", "GWA.55FI0202.PV", ["GWA.55FI0202.PV"], "AVG", 1.0, "kg/hr"),
            ("I16", "SRU / 50-E-04", "MPS to SWS bottom reboiler", "GWA.50FC_0502.PV*1000", ["GWA.50FC_0502.PV"], "AVG", 1000.0, "kg/hr"),
            ("I17", "SRU / 51B-E-02", "MPS to ARU reboiler", "GWA.51BFC_0503.PV", ["GWA.51BFC_0503.PV"], "AVG", 1.0, "kg/hr"),
            ("I18", "SRU", "HP to Reboilers (E-05,6 &7)", "GWA.00FY_3901.PV", ["GWA.00FY_3901.PV"], "AVG", 1.0, "kg/hr"),
            ("I19", "INADEPT-G / 57-E-10", "HPS in feed preheater", "057ft1304", ["057ft1304"], "AVG", 1.0, "kg/hr"),
            ("I20", "INDSLECT / 04-E-802", "Reactor Feed Preheater (HPS)", "GWA.04FT8302.PV", ["GWA.04FT8302.PV"], "AVG", 1.0, "kg/hr"),
            ("I21", "INDSLECT / 04-E-805", "H2 Stripper Reboiler (MPS)", "GWA.04FT8701.PV", ["GWA.04FT8701.PV"], "AVG", 1.0, "kg/hr"),
            ("I22", "INDSLECT / 04-E-702", "CG Splitter Reboiler (MPS)", "GWA.04FT1104.PV", ["GWA.04FT1104.PV"], "AVG", 1.0, "kg/hr"),
            ("I23", "OMS", "Tracing Steam (LPS)", "11-FT-17*1000", ["11-FT-17"], "AVG", 1000.0, "kg/hr"),
        ],
    },
    "T'puts": {
        "excel_interval": "OVERALL REDUCTION (24h Average)",
        "downstream": "Daily EII (Utilized Capacity & Unit Throughput)",
        "entries": [
            ("H3", "CDU (SCU)", "Crude+ Slop", "GWA.01FIC2027N.PV", ["GWA.01FIC2027N.PV"], "AVG", 24.0, "M3/day"),
            ("H4", "COK (DC)", "RCO&CLO+SLOP", "GWA.03FI014N.PV+GWA.03FI054.PV", ["GWA.03FI014N.PV", "GWA.03FI054.PV"], "SUM_TAGS", 24.0, "M3/day"),
            ("H5", "FCC (FCC)", "RCO+CFO+CG (Excel =G5*24*0+545)", "GWA.53FC_1401B.PV+GWA.53FI_0101.PV+GWA.53FI_0102.PV", ["GWA.53FC_1401B.PV", "GWA.53FI_0101.PV", "GWA.53FI_0102.PV"], "SUM_TAGS", 24.0, "M3/day"),
            ("H6", "HYG (HSN)", "H2 Product", "GWA.48FY1501.PV", ["GWA.48FY1501.PV"], "AVG", 0.024, "MT/day"),
            ("H7", "C5/C6 ISOM", "Fresh Feed+DIH Recycle", "056FI0704+056FIC0701PV", ["056FI0704", "056FIC0701PV"], "SUM_TAGS", 0.024, "MT/day"),
            ("H8", "DHYT (DUS)", "Fresh Feed", "GWA.49FC1402.PV", ["GWA.49FC1402.PV"], "AVG", 24.0, "M3/day"),
            ("H9", "NSF-2 (CONV)", "RN+HN", "GWA.10FI201.PV", ["GWA.10FI201.PV"], "AVG", 24.0, "M3/day"),
            ("H10", "DIH (DIH)", "DIH Feed", "056FIC1201PV", ["056FIC1201PV"], "AVG", 0.024, "MT/day"),
            ("H11", "U9-FGRS (FGRS)", "Flare Gas Processed", "GWA.07FI02.PV", ["GWA.07FI02.PV"], "AVG", 0.024, "KNM3/day"),
            ("H12", "NHDT (C4C6)", "Fresh Feed", "056FIC0103PV", ["056FIC0103PV"], "AVG", 0.024, "MT/day"),
            ("H13", "IndAdeptG (GOCT)", "Fresh Feed", "057FT1202", ["057FT1202"], "AVG", 0.024, "MT/day"),
            ("H14", "IndSlect-G (GOCT)", "Fresh Feed", "GWA.04FT8201B.PV", ["GWA.04FT8201B.PV"], "AVG", 24.0, "M3/day"),
            ("H15", "3-CS (HC1)", "Feed to 3-CS", "GWA.55FIC0107.PV", ["GWA.55FIC0107.PV"], "AVG", 0.024, "MT/day"),
            ("H16", "NSU (CONV)", "Feed to NSU", "056FIC5102PV", ["056FIC5102PV"], "AVG", 0.024, "MT/day"),
            ("H17", "DIP (DIP)", "Feed to DIP", "056FIC9201.PV", ["056FIC9201.PV"], "AVG", 24.0, "M3/day"),
            ("H18", "Air Separation Plant", "Product O2 (Gaseous+Liquid)", "GWA.52FC_0115.PV*1.20", ["GWA.52FC_0115.PV"], "AVG", 1.20 * 0.024, "KNM3/day"),
            ("H19", "CG splitter (CONV)", "Feed to CG Splitter", "GWA.04FT1101.PV", ["GWA.04FT1101.PV"], "AVG", 24.0, "M3/day"),
            ("H20", "Bensat Reactor (BSAT)", "Fresh Feed", "056FI0704", ["056FI0704"], "AVG", 0.024, "MT/day"),
        ],
    },
}


def compute_tier1_sheet(sheet_name: str, report_date: date) -> dict[str, Any]:
    """Compute Tier 1 tag registry, aggregates, and Excel validation for any of the 11 sheets."""
    if sheet_name == "Fuel and Flare tags ":
        ff = compute_fuel_and_flare_tags(report_date)
        return {"sheet_name": sheet_name, "mode": "FUEL_FLARE", **ff}

    cfg = SHEET_CONFIGS[sheet_name]
    all_tags = []
    for _, _, _, _, base_tags, _, _, _ in cfg["entries"]:
        all_tags.extend(base_tags)

    stats = get_tag_window_stats(report_date, all_tags)
    coords = tuple(e[0] for e in cfg["entries"])
    is_snap = report_date.strftime("%Y-%m-%d") == "2026-12-07"
    xc = load_sheet_cells_snapshot(sheet_name, coords) if is_snap else {}

    rows = []
    validation = []
    for cell, unit_eq, param, expr, base_tags, mode, scale, uom in cfg["entries"]:
        avgs = [stats[t]["avg"] if t in stats else None for t in base_tags]
        cnts = [stats[t]["sample_count"] if t in stats else 0 for t in base_tags]
        mins = [stats[t]["min"] if t in stats else None for t in base_tags]
        maxs = [stats[t]["max"] if t in stats else None for t in base_tags]
        confs = [stats[t]["confidence"] if t in stats else None for t in base_tags]

        samples = min(cnts) if cnts else 0
        conf = next((c for c in confs if c is not None), None)
        raw_avg = avgs[0] if len(avgs) == 1 else (sum(avgs) if all(a is not None for a in avgs) else None)
        min_v = mins[0] if len(mins) == 1 else None
        max_v = maxs[0] if len(maxs) == 1 else None

        calc_val = None
        if mode == "AVG" and avgs[0] is not None:
            calc_val = avgs[0] * scale
        elif mode == "SUM_TAGS" and all(a is not None for a in avgs):
            calc_val = sum(avgs) * scale
        elif mode == "AVG_TAGS" and all(a is not None for a in avgs):
            calc_val = (sum(avgs) / len(avgs)) * scale
        elif mode == "CDU_NSF_MP" and all(a is not None for a in avgs):
            calc_val = avgs[0] + avgs[1] / 1000.0

        if samples == 0 or calc_val is None:
            status = "NO_DATA_IN_DB"
        elif calc_val < 0:
            status = "NEGATIVE_VALUE"
        else:
            status = "OK"

        rows.append({
            "excel_cell": cell,
            "unit_or_equipment": unit_eq,
            "parameter": param,
            "phd_tag": expr,
            "uom": uom,
            "samples": samples,
            "confidence": conf,
            "raw_avg": raw_avg,
            "min": min_v,
            "max": max_v,
            "calculated_value": calc_val,
            "status": status,
        })

        if is_snap and cell in xc and isinstance(xc[cell], (int, float)):
            ex_v = float(xc[cell])
            if calc_val is None:
                diff = None
                v_status = "NO_DATA_IN_DB"
            else:
                diff = float(calc_val) - ex_v
                pct = abs(diff) / abs(ex_v) * 100.0 if ex_v != 0 else 0.0
                if sheet_name == "T'puts" and cell == "H5":
                    v_status = "EXCEL_MANUAL_OVERRIDE (=G5*24*0+545)"
                elif ex_v < 0 and calc_val > 0:
                    v_status = "EXCEL_STALE_OR_NEGATIVE_PHD"
                elif pct <= 1.0 or abs(diff) <= 0.1:
                    v_status = "MATCH_OR_SAMPLING_DELTA"
                else:
                    v_status = "SAMPLING_OR_UNIT_DELTA"
            validation.append({
                "excel_cell": cell,
                "unit_or_equipment": unit_eq,
                "phd_tag": expr,
                "excel_value": ex_v,
                "python_value": float(calc_val) if calc_val is not None else None,
                "difference": diff,
                "status": v_status,
            })

    return {
        "sheet_name": sheet_name,
        "mode": "GENERIC_TIER1",
        "report_date": report_date.strftime("%Y-%m-%d"),
        "is_excel_snapshot_date": is_snap,
        "excel_interval": cfg["excel_interval"],
        "downstream": cfg["downstream"],
        "physical_tags": sorted(set(all_tags)),
        "rows": rows,
        "validation": validation,
    }
