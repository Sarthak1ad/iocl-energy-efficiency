"""Tier 1 Calculation & Data Service: Fuel and Flare Tags.

Faithfully reproduces 'Fuel and Flare tags ' from Energy and Loss report Master 2026.xlsm
using MySQL tag_readings in the [date-1 07:00, date 07:00) operating window.
"""

from datetime import date
from typing import Any

from backend.services.phd_data_service import get_tag_window_stats
from backend.services.workbook_reference_service import load_fuel_flare_excel_snapshot

# Physical & expression tags listed in 'Fuel and Flare tags '!A5:A27 and O3
FUEL_FLARE_PHYSICAL_TAGS = [
    "GWA.10FI106N.PV",
    "GWA.10FI210.PV",
    "GWA.01FI1216.PV",
    "GWA.03FI105.PV",
    "gwa.49fi3701.pv",
    "GWA.48FC1902.PV",
    "GWA.48FC1901.PV",
    "GWA.01FI1214A.PV",
    "GWA.01FI1213A.PV",
    "GWA.03FI703.PV",
    "GWA.03FI701.PV",
    "056FI3802",
    "GWA.51AFC_1401.PV",
    "GWA.53FI_5405.PV",
    "GWA.07FI02.PV",
    "GWA.07MW04.PV",
    "GWA.00FI_5003.PV",
    "GWA.48FC0303.PV",
    "GWA.48FY1501.PV",
    "GWA.10BFI0201.PV",
    "GWA.48FC0302.PV",
    "GWA.00PC_5005A.OP",
]


def _avg(stats: dict[str, dict], tag: str) -> float | None:
    rec = stats.get(tag)
    return rec["avg"] if rec else None


def _cnt(stats: dict[str, dict], tag: str) -> int:
    rec = stats.get(tag)
    return rec["sample_count"] if rec else 0


def _conf(stats: dict[str, dict], tag: str) -> float | None:
    rec = stats.get(tag)
    return rec["confidence"] if rec else None


def _mtpd(val_kgh: float | None) -> float | None:
    return (val_kgh * 0.024) if val_kgh is not None else None


def _quality_status(avg_val: float | None, count: int) -> str:
    if count == 0 or avg_val is None:
        return "NO_DATA_IN_DB"
    if avg_val < 0:
        return "NEGATIVE_VALUE"
    return "OK"


def compute_fuel_and_flare_tags(report_date: date, num_days: float = 1.0) -> dict[str, Any]:
    """Compute Tier 1 Fuel and Flare Tags rollups, unit matrix, and Excel validation."""
    stats = get_tag_window_stats(report_date, FUEL_FLARE_PHYSICAL_TAGS)
    snap = load_fuel_flare_excel_snapshot()
    is_snap = snap.get("available") and snap.get("report_date") == report_date.strftime("%Y-%m-%d")
    xc = snap.get("cells", {}) if is_snap else {}

    # 1. Tag Registry & Rollup Table (Columns F..AX + R3)
    def _single_rollup(col: str, label: str, tag: str, total_mode: str = "MT_DAY") -> dict:
        avg_v = _avg(stats, tag)
        cnt = _cnt(stats, tag)
        conf = _conf(stats, tag)
        tot = (avg_v * 0.024 * num_days) if (avg_v is not None and total_mode == "MT_DAY") else None
        return {
            "excel_col": col,
            "label": label,
            "phd_tag": tag,
            "source_type": "PHD_DIRECT",
            "samples": cnt,
            "confidence": conf,
            "avg_value": avg_v,
            "total_mtpd": tot,
            "status": _quality_status(avg_v, cnt),
        }

    # Composite / expression columns in Fuel and Flare tags
    nsf_1 = _avg(stats, "GWA.10FI106N.PV")
    nsf_2 = _avg(stats, "GWA.10FI210.PV")
    nsf_avg = (nsf_1 + nsf_2) if (nsf_1 is not None and nsf_2 is not None) else None
    nsf_tot = (nsf_avg * 0.024 * num_days) if nsf_avg is not None else None

    cdu_sup = _avg(stats, "GWA.01FI1214A.PV")
    cdu_ret = _avg(stats, "GWA.01FI1213A.PV")
    cdu_ifo_mtpd = ((cdu_sup - cdu_ret) * 24.0 / 1000.0) if (cdu_sup is not None and cdu_ret is not None) else None

    dcu_sup = _avg(stats, "GWA.03FI703.PV")
    dcu_ret = _avg(stats, "GWA.03FI701.PV")
    dcu_ifo_mtpd = ((dcu_sup - dcu_ret) * 24.0 / 1000.0) if (dcu_sup is not None and dcu_ret is not None) else None

    fi02 = _avg(stats, "GWA.07FI02.PV")
    mw04 = _avg(stats, "GWA.07MW04.PV")
    fgrs_kgh = (fi02 * mw04 / 22.4) if (fi02 is not None and mw04 is not None) else None
    fgrs_mtpd = (fgrs_kgh * 0.024 * num_days) if fgrs_kgh is not None else None

    tag_rollups = [
        {
            "excel_col": "F",
            "label": "FG to NSF",
            "phd_tag": "GWA.10FI106N.PV+GWA.10FI210.PV",
            "source_type": "EXPRESSION_PHD",
            "samples": min(_cnt(stats, "GWA.10FI106N.PV"), _cnt(stats, "GWA.10FI210.PV")),
            "confidence": _conf(stats, "GWA.10FI106N.PV"),
            "avg_value": nsf_avg,
            "total_mtpd": nsf_tot,
            "status": _quality_status(nsf_avg, min(_cnt(stats, "GWA.10FI106N.PV"), _cnt(stats, "GWA.10FI210.PV"))),
        },
        _single_rollup("H", "FG TO CDU", "GWA.01FI1216.PV"),
        _single_rollup("J", "FG TO DCU", "GWA.03FI105.PV"),
        _single_rollup("L", "FG to HDT", "gwa.49fi3701.pv"),
        _single_rollup("N", "FUEL NAPHTHA TO HGU", "GWA.48FC1902.PV"),
        _single_rollup("P", "HGU FG", "GWA.48FC1901.PV"),
        _single_rollup("R", "CDU IFO supply", "GWA.01FI1214A.PV", total_mode="NET_PAIR"),
        _single_rollup("T", "CDU IFO return", "GWA.01FI1213A.PV", total_mode="NET_PAIR"),
        _single_rollup("V", "DCU IFO supply", "GWA.03FI703.PV", total_mode="NET_PAIR"),
        _single_rollup("X", "DCU IFO return", "GWA.03FI701.PV", total_mode="NET_PAIR"),
        _single_rollup("Z", "FG to ISOM", "056FI3802"),
        _single_rollup("AB", "FG to SRU (excl. from G63)", "GWA.51AFC_1401.PV"),
        _single_rollup("AD", "FG to INDMAX (excl. from G63)", "GWA.53FI_5405.PV"),
        {
            "excel_col": "AF",
            "label": "FGRS Recovery",
            "phd_tag": "GWA.07FI02.PV*GWA.07MW04.PV/22.4",
            "source_type": "EXPRESSION_PHD",
            "samples": min(_cnt(stats, "GWA.07FI02.PV"), _cnt(stats, "GWA.07MW04.PV")),
            "confidence": _conf(stats, "GWA.07FI02.PV"),
            "avg_value": fgrs_kgh,
            "total_mtpd": fgrs_mtpd,
            "status": _quality_status(fgrs_kgh, min(_cnt(stats, "GWA.07FI02.PV"), _cnt(stats, "GWA.07MW04.PV"))),
        },
        _single_rollup("AH", "MW", "GWA.07MW04.PV", total_mode="NONE"),
        _single_rollup("AJ", "LPG Make-up", "GWA.00FI_5003.PV", total_mode="MT_DAY"),
        _single_rollup("AL", "Naphtha Feed to HGU", "GWA.48FC0303.PV"),
        _single_rollup("AN", "Product Hy", "GWA.48FY1501.PV"),
        _single_rollup("AP", "FG to NSF-1", "GWA.10FI106N.PV"),
        _single_rollup("AR", "FG to NSF-2", "GWA.10FI210.PV"),
        _single_rollup("AT", "FG to ISOM (dup ref)", "056FI3802"),
        _single_rollup("AV", "FG to acid flare", "GWA.10BFI0201.PV"),
        _single_rollup("AX", "NG Feed to HGU", "GWA.48FC0302.PV"),
        _single_rollup("R3", "RGF to Vent", "GWA.00PC_5005A.OP", total_mode="NONE"),
    ]
    by_col = {r["excel_col"]: r for r in tag_rollups}

    # 2. Unit-Wise Fuel Summary Matrix (Rows 55..63)
    al_tot = by_col["AL"]["total_mtpd"]
    ax_tot = by_col["AX"]["total_mtpd"]
    an_tot = by_col["AN"]["total_mtpd"]
    hgu_pg = (al_tot + ax_tot - an_tot) if all(v is not None for v in (al_tot, ax_tot, an_tot)) else None

    unit_matrix = [
        {"unit": "CDU ", "ifo_mtpd": cdu_ifo_mtpd, "fg_mtpd": by_col["H"]["total_mtpd"], "ln_mtpd": None, "pg_mtpd": None, "ng_mtpd": None, "source_note": "PHD Net IFO (R51) + FG (H51)"},
        {"unit": "NSF ", "ifo_mtpd": None, "fg_mtpd": by_col["F"]["total_mtpd"], "ln_mtpd": None, "pg_mtpd": None, "ng_mtpd": None, "source_note": "PHD Expression FG (F51)"},
        {"unit": "DCU", "ifo_mtpd": dcu_ifo_mtpd, "fg_mtpd": by_col["J"]["total_mtpd"], "ln_mtpd": None, "pg_mtpd": None, "ng_mtpd": None, "source_note": "Pure PHD Net IFO (V51); Excel F58 overrides to 4.8"},
        {"unit": "HDT", "ifo_mtpd": None, "fg_mtpd": by_col["L"]["total_mtpd"], "ln_mtpd": None, "pg_mtpd": None, "ng_mtpd": None, "source_note": "PHD FG (L51)"},
        {"unit": "HGU", "ifo_mtpd": None, "fg_mtpd": 0.0, "ln_mtpd": by_col["N"]["total_mtpd"], "pg_mtpd": hgu_pg, "ng_mtpd": by_col["P"]["total_mtpd"], "source_note": "FG=0 (P51*0); PG=(AL51+AX51-AN51); NG=P51"},
        {"unit": "ISOM ", "ifo_mtpd": None, "fg_mtpd": by_col["Z"]["total_mtpd"], "ln_mtpd": None, "pg_mtpd": None, "ng_mtpd": None, "source_note": "PHD FG (Z51)"},
        {"unit": "TPS", "ifo_mtpd": None, "fg_mtpd": None, "ln_mtpd": None, "pg_mtpd": None, "ng_mtpd": None, "source_note": "PENDING_TIER2 ('Summary '!E9, D9)"},
    ]
    for um in unit_matrix:
        um["ifo_mtph"] = (um["ifo_mtpd"] / 24.0) if um["ifo_mtpd"] is not None else None
        um["fg_mtph"] = (um["fg_mtpd"] / 24.0) if um["fg_mtpd"] is not None else None
        if um["ifo_mtpd"] is not None or um["fg_mtpd"] is not None:
            um["total_ifo_fg_mtph"] = ((um["ifo_mtpd"] or 0.0) + (um["fg_mtpd"] or 0.0)) / 24.0
        else:
            um["total_ifo_fg_mtph"] = None

    # Tier 1 Process Totals (excluding TPS Tier 2)
    proc_ifo_total = sum(u["ifo_mtpd"] for u in unit_matrix if u["unit"] != "TPS" and u["ifo_mtpd"] is not None)
    proc_fg_total = sum(u["fg_mtpd"] for u in unit_matrix if u["unit"] != "TPS" and u["fg_mtpd"] is not None)

    # 3. Excel Validation Table (for 2026-12-07)
    validation = []
    if is_snap:
        checks = [
            ("F50", "=AVERAGE(F21:F47)", "GWA.10FI106N.PV+GWA.10FI210.PV", by_col["F"]["avg_value"]),
            ("F51", "=F50*0.024*G6", "GWA.10FI106N.PV+GWA.10FI210.PV", by_col["F"]["total_mtpd"]),
            ("H50", "=AVERAGE(H21:H47)", "GWA.01FI1216.PV", by_col["H"]["avg_value"]),
            ("H51", "=H50*0.024*G6", "GWA.01FI1216.PV", by_col["H"]["total_mtpd"]),
            ("J50", "=AVERAGE(J21:J47)", "GWA.03FI105.PV", by_col["J"]["avg_value"]),
            ("J51", "=J50*0.024*G6", "GWA.03FI105.PV", by_col["J"]["total_mtpd"]),
            ("L50", "=AVERAGE(L21:L47)", "gwa.49fi3701.pv", by_col["L"]["avg_value"]),
            ("L51", "=L50*0.024*G6", "gwa.49fi3701.pv", by_col["L"]["total_mtpd"]),
            ("N50", "=AVERAGE(N21:N47)", "GWA.48FC1902.PV", by_col["N"]["avg_value"]),
            ("N51", "=N50*0.024*G6", "GWA.48FC1902.PV", by_col["N"]["total_mtpd"]),
            ("P50", "=AVERAGE(P21:P47)", "GWA.48FC1901.PV", by_col["P"]["avg_value"]),
            ("P51", "=P50*0.024*G6", "GWA.48FC1901.PV", by_col["P"]["total_mtpd"]),
            ("R51", "=(R50-T50)*24/1000", "GWA.01FI1214A.PV - GWA.01FI1213A.PV", cdu_ifo_mtpd),
            ("V51", "=(V50-X50)*24/1000", "GWA.03FI703.PV - GWA.03FI701.PV", dcu_ifo_mtpd),
            ("F58", "=V51*0+4.8", "Excel manual override vs PHD V51", dcu_ifo_mtpd),
            ("Z51", "=(Z50*24)/1000", "056FI3802", by_col["Z"]["total_mtpd"]),
            ("AF51", "=AF50*0.024*G6", "GWA.07FI02.PV*GWA.07MW04.PV/22.4", by_col["AF"]["total_mtpd"]),
            ("AH50", "=AVERAGE(AH20:AH44)", "GWA.07MW04.PV", by_col["AH"]["avg_value"]),
            ("AL51", "=AL50*0.024*G6", "GWA.48FC0303.PV", by_col["AL"]["total_mtpd"]),
            ("AN51", "=AN50*0.024*G6", "GWA.48FY1501.PV", by_col["AN"]["total_mtpd"]),
            ("AX51", "=AX50*0.024", "GWA.48FC0302.PV", by_col["AX"]["total_mtpd"]),
            ("I60", "=+(AL51+AX51-AN51)", "HGU Purge Gas Balance", hgu_pg),
            ("AV51", "=AV50*0.024", "GWA.10BFI0201.PV", by_col["AV"]["total_mtpd"]),
        ]
        for cell, frm, src_tag, py_val in checks:
            ex_val = xc.get(cell)
            if not isinstance(ex_val, (int, float)):
                continue
            if py_val is None:
                diff = None
                status = "NO_DATA_IN_DB"
            else:
                diff = float(py_val) - float(ex_val)
                pct = abs(diff) / abs(float(ex_val)) * 100.0 if float(ex_val) != 0 else 0.0
                if cell == "F58":
                    status = "EXCEL_MANUAL_OVERRIDE"
                elif pct <= 0.25:
                    status = "MATCH_OR_SAMPLING_DELTA"
                else:
                    status = "SAMPLING_OR_FORMULA_DELTA"
            validation.append({
                "excel_cell": cell,
                "original_formula": frm,
                "phd_tag_or_source": src_tag,
                "excel_value": float(ex_val),
                "python_value": float(py_val) if py_val is not None else None,
                "difference": diff,
                "status": status,
            })

    return {
        "report_date": report_date.strftime("%Y-%m-%d"),
        "is_excel_snapshot_date": is_snap,
        "tag_rollups": tag_rollups,
        "unit_matrix": unit_matrix,
        "process_totals": {
            "process_ifo_mtpd": proc_ifo_total,
            "process_fg_mtpd": proc_fg_total,
            "hgu_naphtha_mtpd": by_col["N"]["total_mtpd"],
            "hgu_purge_gas_mtpd": hgu_pg,
            "hgu_ng_mtpd": by_col["P"]["total_mtpd"],
            "fgrs_recovery_mtpd": by_col["AF"]["total_mtpd"],
            "flare_mw_avg": by_col["AH"]["avg_value"],
        },
        "validation": validation,
    }
