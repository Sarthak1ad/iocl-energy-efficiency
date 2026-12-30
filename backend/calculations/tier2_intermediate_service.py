"""Unified Tier 2 Intermediate Calculations Facade.

Coordinates all 8 Tier 2 worksheets and all 25 inventoried tables (T01-T25):
1. Summary  (T01-T05)
2. Daily Steam Balance (T06)
3. Boilers Efficiency  (T07)
4. Furnace efficiency  (T08-T11)
5. Fuel Analysis (T12-T13 + C48:C55 label-only stubs)
6. Flare  (T14-T17)
7. Hydrogen balance (T18-T21)
8. CRS RECOVERY (T22-T25)
"""

from datetime import date
from typing import Any

from backend.calculations.tier2_furnace_fuel_flare import (
    compute_flare,
    compute_fuel_analysis,
    compute_furnace_efficiency,
)
from backend.calculations.tier2_hydrogen_crs import (
    compute_crs_recovery,
    compute_hydrogen_balance,
)
from backend.calculations.tier2_summary_steam_boilers import (
    compute_daily_steam_balance,
    compute_summary_and_boilers_efficiency,
)

TIER2_SHEETS = [
    "Summary ",
    "Daily Steam Balance",
    "Boilers Efficiency ",
    "Furnace efficiency ",
    "Fuel Analysis",
    "Flare ",
    "Hydrogen balance",
    "CRS RECOVERY",
]

TIER2_INVENTORY = [
    ("T01", "Summary ", "A3:S11", "Boilers Summary & TPS DOR"),
    ("T02", "Summary ", "A13:M20", "STGs & Grid Power Summary"),
    ("T03", "Summary ", "D29:F33", "Boiler Scratch Block (Manual)"),
    ("T04", "Summary ", "I12:S26", "Ad-hoc TPS/Steam Scratch Calculations"),
    ("T05", "Summary ", "A37:K41", "Stack / O2 / PRDS Status"),
    ("T06", "Daily Steam Balance", "G4:O37", "Daily Steam Balance Sheet"),
    ("T07", "Boilers Efficiency ", "A2:W10", "Boilers Efficiency (Steam Flow & BFW Flow)"),
    ("T08", "Furnace efficiency ", "H10:Y15", "Furnace Efficiency % (Main 5 Units)"),
    ("T09", "Furnace efficiency ", "AD9:AF27", "CDU APH Saving Calculation"),
    ("T10", "Furnace efficiency ", "H20:W29", "Efficiency as per RHQ (7 Furnaces)"),
    ("T11", "Furnace efficiency ", "H34:AI47", "Refinery Furnace/Boiler Survey (12 Equipment)"),
    ("T12", "Fuel Analysis", "A1:AA25", "20-Day PHD Fuel & Loss Matrix"),
    ("T13", "Fuel Analysis", "AB2:BD32", "Daily Unit-Wise Fuel & Loss Rollup + C48:C55 Stubs"),
    ("T14", "Flare ", "C3:G34", "Hourly Flare Flow & MW"),
    ("T15", "Flare ", "C36:K49", "Flare Monetary Loss & 2-FGRS Cost"),
    ("T16", "Flare ", "T7:AH36", "Historical Flare Gas Composition"),
    ("T17", "Flare ", "T43:AH73", "RFG Composition (19.07.2023)"),
    ("T18", "Hydrogen balance", "B2:P37", "Hourly Hydrogen Tags & Averages"),
    ("T19", "Hydrogen balance", "B42:E48", "Hydrogen Generation"),
    ("T20", "Hydrogen balance", "B51:C60", "Hydrogen Consumption"),
    ("T21", "Hydrogen balance", "J42:K50", "Hydrogen Balance Summary"),
    ("T22", "CRS RECOVERY", "B2:F15", "Steam Tracer & Equipment Flow"),
    ("T23", "CRS RECOVERY", "B20:I27", "Generation vs Potential & Actual Recovery"),
    ("T24", "CRS RECOVERY", "A33:F43", "Condensate Balance (2-Day PHD)"),
    ("T25", "CRS RECOVERY", "A45:E54", "TG Condensate & INDMAX Split (2-Day PHD)"),
]


def compute_tier2_sheet(sheet_name: str, report_date: date) -> dict[str, Any]:
    """Compute a single Tier 2 worksheet's tables for the given reporting date."""
    if sheet_name in ("Summary ", "Boilers Efficiency "):
        sb = compute_summary_and_boilers_efficiency(report_date)
        if sheet_name == "Summary ":
            return {
                "sheet_name": "Summary ",
                "report_date": sb["report_date"],
                "is_excel_snapshot_date": sb["is_excel_snapshot_date"],
                "tables": [sb["T01"], sb["T02"], sb["T03"], sb["T04"], sb["T05"]],
            }
        return {
            "sheet_name": "Boilers Efficiency ",
            "report_date": sb["report_date"],
            "is_excel_snapshot_date": sb["is_excel_snapshot_date"],
            "tables": [sb["T07"]],
        }
    if sheet_name == "Daily Steam Balance":
        dsb = compute_daily_steam_balance(report_date)
        return {
            "sheet_name": "Daily Steam Balance",
            "report_date": dsb["report_date"],
            "is_excel_snapshot_date": dsb["is_excel_snapshot_date"],
            "tables": [dsb["T06"]],
        }
    if sheet_name == "Furnace efficiency ":
        fe = compute_furnace_efficiency(report_date)
        return {
            "sheet_name": "Furnace efficiency ",
            "report_date": fe["report_date"],
            "is_excel_snapshot_date": fe["is_excel_snapshot_date"],
            "tables": [fe["T08"], fe["T09"], fe["T10"], fe["T11"]],
        }
    if sheet_name == "Fuel Analysis":
        fa = compute_fuel_analysis(report_date)
        return {
            "sheet_name": "Fuel Analysis",
            "report_date": fa["report_date"],
            "is_excel_snapshot_date": fa["is_excel_snapshot_date"],
            "tables": [fa["T12"], fa["T13"]],
        }
    if sheet_name == "Flare ":
        fl = compute_flare(report_date)
        return {
            "sheet_name": "Flare ",
            "report_date": fl["report_date"],
            "is_excel_snapshot_date": fl["is_excel_snapshot_date"],
            "tables": [fl["T14"], fl["T15"], fl["T16"], fl["T17"]],
        }
    if sheet_name == "Hydrogen balance":
        hb = compute_hydrogen_balance(report_date)
        return {
            "sheet_name": "Hydrogen balance",
            "report_date": hb["report_date"],
            "is_excel_snapshot_date": hb["is_excel_snapshot_date"],
            "tables": [hb["T18"], hb["T19"], hb["T20"], hb["T21"]],
        }
    if sheet_name == "CRS RECOVERY":
        crs = compute_crs_recovery(report_date)
        return {
            "sheet_name": "CRS RECOVERY",
            "report_date": crs["report_date"],
            "is_excel_snapshot_date": crs["is_excel_snapshot_date"],
            "tables": [crs["T22"], crs["T23"], crs["T24"], crs["T25"]],
        }
    raise ValueError(f"Unknown Tier 2 sheet: {sheet_name!r}")


def compute_all_tier2(report_date: date) -> dict[str, Any]:
    """Compute all 8 Tier 2 sheets and return all 25 tables keyed by table_id."""
    sb = compute_summary_and_boilers_efficiency(report_date)
    dsb = compute_daily_steam_balance(report_date)
    fe = compute_furnace_efficiency(report_date)
    fa = compute_fuel_analysis(report_date)
    fl = compute_flare(report_date)
    hb = compute_hydrogen_balance(report_date)
    crs = compute_crs_recovery(report_date)

    tables: dict[str, Any] = {}
    for src in (sb, dsb, fe, fa, fl, hb, crs):
        for k, v in src.items():
            if k.startswith("T") and len(k) == 3 and k[1:].isdigit():
                tables[k] = v
    return {
        "report_date": report_date.strftime("%Y-%m-%d"),
        "tables": tables,
    }
