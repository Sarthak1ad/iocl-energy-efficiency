"""Idempotent seeder for T'Put metadata, 2026-12-07 manual/design values, and active formulas."""

from datetime import date
from typing import Any

from reports.models import (
    TPutFieldMaster,
    TPutFormulaMaster,
    TPutManualValue,
    TPutSheetMaster,
    TPutTableMaster,
)

INITIAL_REPORT_DATE = date(2026, 12, 7)

# Original A2:O21 row definitions:
# (row_idx, process, proc_type, basis, feed_stream, tag_expr, tag_uom, uom, uom_basis,
#  design_k, density_m, remarks, h_formula, l_formula_or_manual, o_formula)
TPUT_ROWS_SPEC: list[tuple[Any, ...]] = [
    (3, "CDU", "SCU", "Feed", "Crude+ Slop", "GWA.01FIC2027N.PV", "M3/HR", "M3", "bbl/sd",
     26575.0, 856.9, "", "TPUT_R03_G * 24", "TPUT_R03_H / 0.159", "TPUT_R03_H * TPUT_R03_M / 1000"),
    (4, "COK", "DC", "Feed", "RCO&CLO+SLOP", "GWA.03FI014N.PV+GWA.03FI054.PV", "M3/HR", "M3", "bbl/sd",
     8806.0, 949.8, "", "TPUT_R04_G * 24", "TPUT_R04_H / 0.159", "TPUT_R04_H * TPUT_R04_M / 1000"),
    (5, "FCC", "FCC", "Feed", "RCO+CFO+CG", "GWA.53FC_1401B.PV+GWA.53FI_0101.PV+GWA.53FI_0102.PV", "M3/HR", "M3", "bbl/sd",
     3046.0, 926.9, "", "545", "TPUT_R05_H / 0.159", "TPUT_R05_H * TPUT_R05_M / 1000"),
    (6, "HYG", "HSN", "Product H2", "H2 Product", "GWA.48FY1501.PV", "KG/HR", "MT", "kScf/sd",
     15006.0, None, "", "TPUT_R06_G * 24 / 1000", "TPUT_R06_H * 11126 * 37.236 / 1000", "TPUT_R06_H"),
    (7, "C5/C6 ISOM", "", "Rector Feed", "Fresh Feed+DIH Recycle", "056FI0704+056FIC0701PV", "KG/HR", "MT", "bbl/sd",
     2451.0, 673.2, "", "TPUT_R07_G * 24 / 1000", "TPUT_R07_H * 1000 / TPUT_R07_M / 0.159", "TPUT_R07_H * TPUT_R07_M / 1000"),
    (8, "DHYT", "DUS", "Feed", "Fresh Feed", "GWA.49FC1402.PV", "M3/HR", "M3", "bbl/sd",
     17846.0, 848.0, "", "TPUT_R08_G * 24", "TPUT_R08_H / 0.159", "TPUT_R08_H * TPUT_R08_M / 1000"),
    (9, "NSF-2", "CONV", "Feed", "RN+HN", "GWA.10FI201.PV", "M3/HR", "M3", "bbl/sd",
     2275.0, 707.9, "Under Stopped Condition", "TPUT_R09_G * 24", "TPUT_R09_H / 0.159 * 0", "TPUT_R09_H * TPUT_R09_M / 1000"),
    (10, "DIH", "DIH", "Feed", "DIH Feed", "056FIC1201PV", "KG/HR", "MT", "bbl/sd",
     2046.0, 673.2, "", "TPUT_R10_G * 24 / 1000", "TPUT_R10_H * 1000 / TPUT_R10_M / 0.159", "TPUT_R10_H * TPUT_R10_M / 1000"),
    (11, "U9-FGRS", "FGRS", "Feed", "Flare Gas Processed", "GWA.07FI02.PV", "NM3/HR", "KNM3", "kScf/sd",
     460.0, None, "", "TPUT_R11_G * 24 / 1000", "TPUT_R11_H * 37.236", None),
    (12, "NHDT", "C4C6", "Feed", "Fresh Feed", "056FIC0103PV", "KG/HR", "MT", "bbl/sd",
     1465.0, 673.2, "", "TPUT_R12_G * 24 / 1000", "TPUT_R12_H * 1000 / TPUT_R12_M / 0.159", "TPUT_R12_H * TPUT_R12_M / 1000"),
    (13, "IndAdeptG", "GOCT", "Feed", "Fresh Feed", "057FT1202", "KG/HR", "MT", "bbl/sd",
     878.0, 788.09, "", "TPUT_R13_G * 24 / 1000", "TPUT_R13_H * 1000 / TPUT_R13_M / 0.159", "TPUT_R13_H * TPUT_R13_M / 1000"),
    (14, "IndSlect-G", "GOCT", "Feed", "Fresh Feed", "GWA.04FT8201B.PV", "M3/HR", "M3", "bbl/sd",
     2103.0, 735.55, "", "TPUT_R14_G * 24", "TPUT_R14_H / 0.159", "TPUT_R14_H * TPUT_R14_M / 1000"),
    (15, "3-CS", "HC1", "Feed", "Feed to 3-CS", "GWA.55FIC0107.PV", "KG/HR", "MT", "bbl/sd",
     2069.0, 742.37, "", "TPUT_R15_G * 24 / 1000", "TPUT_R15_H * 1000 / TPUT_R15_M / 0.159", "TPUT_R15_H * TPUT_R15_M / 1000"),
    (16, "NSU", "CONV", "Feed", "Feed to NSU", "056FIC5102PV", "KG/HR", "MT", "bbl/sd",
     2189.0, 680.22, "Under Stopped Condition", "TPUT_R16_G * 24 / 1000", "TPUT_R16_H * 1000 / TPUT_R16_M / 0.159 * 0", None),
    (17, "DIP", "DIP", "Feed", "Feed to DIP", "056FIC9201.PV", "M3/HR", "M3", "bbl/sd",
     1438.0, 673.2, "Under Stopped Condition", "TPUT_R17_G * 24", "TPUT_R17_H / 0.159 * 0", None),
    (18, "Air Separation Plant", "U79", "Product O2", "(Gaseous+Liquid)", "GWA.52FC_0115.PV*1.20", "NM3/HR", "KNM3", "kScf/sd",
     1609.0, None, "", "TPUT_R18_G * 24 / 1000", "TPUT_R18_H * 37.236", None),
    (19, "CG splitter", "CONV", "Feed", "Feed to CG Splitter", "GWA.04FT1101.PV", "M3/HR", "M3", "bbl/sd",
     517.0, None, "", "TPUT_R19_G * 24", "TPUT_R19_H / 0.159", None),
    (20, "Bensat Reactor", "BSAT", "Feed", "Fresh Feed", "056FI0704", "KG/HR", "MT", "bbl/sd",
     None, 673.2, "", "TPUT_R20_G * 24 / 1000", "TPUT_R20_H * 1000 / TPUT_R20_M / 0.159", "TPUT_R20_H * TPUT_R20_M / 1000"),
    (21, "SRU", "SRU", "Product Sulfur", "Sulphur Product", "", "", "", "LT/Day",
     5.0, None, "Avg Production/day. NO Tags", None, 2.0, None),
]


def ensure_tput_seeded(report_date: date = INITIAL_REPORT_DATE) -> None:
    """Create sheet, tables, fields, 2026-12-07 manual/design values, and v1 formulas if absent."""
    sheet, _ = TPutSheetMaster.objects.get_or_create(
        sheet_id="SH_TPUT",
        defaults={"sheet_name": "T'puts", "sheet_type": "TIER1_SOURCE", "is_active": True},
    )
    tbl_main, _ = TPutTableMaster.objects.get_or_create(
        table_id="TBL_TPUT_MAIN",
        defaults={"sheet": sheet, "table_name": "T'puts Process Unit Throughput", "original_excel_range": "A2:O21"},
    )
    tbl_scratch, _ = TPutTableMaster.objects.get_or_create(
        table_id="TBL_TPUT_SCRATCH",
        defaults={"sheet": sheet, "table_name": "T'puts Scratch Cells (G25, M26)", "original_excel_range": "G25:M26"},
    )

    for (
        r_idx, proc, _ptype, _basis, _stream, tag_expr, tag_uom, uom, uom_basis,
        des_k, dens_m, _rem, h_frm, l_item, o_frm,
    ) in TPUT_ROWS_SPEC:
        r_tag = f"R{r_idx:02d}"

        # G: PHD Source (if tag_expr present)
        if tag_expr:
            TPutFieldMaster.objects.get_or_create(
                field_id=f"TPUT_{r_tag}_G",
                defaults={
                    "table": tbl_main, "row_index": r_idx, "process_name": proc, "col_letter": "G",
                    "field_name": f"{proc} PHD Value", "field_type": "FLOAT", "unit": tag_uom,
                    "field_category": TPutFieldMaster.CAT_DB_SOURCE, "is_editable": False, "phd_tag_expr": tag_expr,
                },
            )

        # K: Design Capacity
        f_k, _ = TPutFieldMaster.objects.get_or_create(
            field_id=f"TPUT_{r_tag}_K",
            defaults={
                "table": tbl_main, "row_index": r_idx, "process_name": proc, "col_letter": "K",
                "field_name": f"{proc} Design Capacity", "field_type": "FLOAT", "unit": uom_basis,
                "field_category": TPutFieldMaster.CAT_DESIGN, "is_editable": des_k is not None,
            },
        )
        if des_k is not None:
            TPutManualValue.objects.get_or_create(
                field=f_k, reporting_date=report_date, defaults={"value": des_k},
            )

        # M: Density (Manual input)
        f_m, _ = TPutFieldMaster.objects.get_or_create(
            field_id=f"TPUT_{r_tag}_M",
            defaults={
                "table": tbl_main, "row_index": r_idx, "process_name": proc, "col_letter": "M",
                "field_name": f"{proc} Density", "field_type": "FLOAT", "unit": "kg/m3",
                "field_category": TPutFieldMaster.CAT_MANUAL, "is_editable": dens_m is not None,
            },
        )
        if dens_m is not None:
            TPutManualValue.objects.get_or_create(
                field=f_m, reporting_date=report_date, defaults={"value": dens_m},
            )

        # H: T'PUT/DAY (Calculated)
        if h_frm is not None:
            f_h, _ = TPutFieldMaster.objects.get_or_create(
                field_id=f"TPUT_{r_tag}_H",
                defaults={
                    "table": tbl_main, "row_index": r_idx, "process_name": proc, "col_letter": "H",
                    "field_name": f"{proc} T'PUT/DAY", "field_type": "FLOAT", "unit": uom,
                    "field_category": TPutFieldMaster.CAT_CALCULATED, "is_editable": False,
                },
            )
            if not TPutFormulaMaster.objects.filter(field=f_h).exists():
                TPutFormulaMaster.objects.create(
                    formula_id=f"FRM_{f_h.field_id}_V1",
                    field=f_h, formula_expression=h_frm, formula_version=1, is_active=True,
                )

        # L: Utilized Capacity (Formula for R03..R20, Manual for SRU R21)
        if isinstance(l_item, (int, float)):
            f_l, _ = TPutFieldMaster.objects.get_or_create(
                field_id=f"TPUT_{r_tag}_L",
                defaults={
                    "table": tbl_main, "row_index": r_idx, "process_name": proc, "col_letter": "L",
                    "field_name": f"{proc} Utilized Capacity", "field_type": "FLOAT", "unit": uom_basis,
                    "field_category": TPutFieldMaster.CAT_MANUAL, "is_editable": True,
                },
            )
            TPutManualValue.objects.get_or_create(
                field=f_l, reporting_date=report_date, defaults={"value": float(l_item)},
            )
        elif isinstance(l_item, str):
            f_l, _ = TPutFieldMaster.objects.get_or_create(
                field_id=f"TPUT_{r_tag}_L",
                defaults={
                    "table": tbl_main, "row_index": r_idx, "process_name": proc, "col_letter": "L",
                    "field_name": f"{proc} Utilized Capacity", "field_type": "FLOAT", "unit": uom_basis,
                    "field_category": TPutFieldMaster.CAT_CALCULATED, "is_editable": False,
                },
            )
            if not TPutFormulaMaster.objects.filter(field=f_l).exists():
                TPutFormulaMaster.objects.create(
                    formula_id=f"FRM_{f_l.field_id}_V1",
                    field=f_l, formula_expression=l_item, formula_version=1, is_active=True,
                )

        # O: T'put (MT/DAY)
        if o_frm is not None:
            f_o, _ = TPutFieldMaster.objects.get_or_create(
                field_id=f"TPUT_{r_tag}_O",
                defaults={
                    "table": tbl_main, "row_index": r_idx, "process_name": proc, "col_letter": "O",
                    "field_name": f"{proc} T'put (MT/DAY)", "field_type": "FLOAT", "unit": "MT/DAY",
                    "field_category": TPutFieldMaster.CAT_CALCULATED, "is_editable": False,
                },
            )
            if not TPutFormulaMaster.objects.filter(field=f_o).exists():
                TPutFormulaMaster.objects.create(
                    formula_id=f"FRM_{f_o.field_id}_V1",
                    field=f_o, formula_expression=o_frm, formula_version=1, is_active=True,
                )

    # Scratch cells G25 and M26 (kept separate in TBL_TPUT_SCRATCH)
    for fid, r_i, col_l, name, expr in [
        ("TPUT_R25_G", 25, "G", "Scratch G25", "1300 / 0.95"),
        ("TPUT_R26_M", 26, "M", "Scratch M26", "508 / 0.927"),
    ]:
        f_s, _ = TPutFieldMaster.objects.get_or_create(
            field_id=fid,
            defaults={
                "table": tbl_scratch, "row_index": r_i, "process_name": "Scratch", "col_letter": col_l,
                "field_name": name, "field_type": "FLOAT", "unit": "",
                "field_category": TPutFieldMaster.CAT_CALCULATED, "is_editable": False,
            },
        )
        if not TPutFormulaMaster.objects.filter(field=f_s).exists():
            TPutFormulaMaster.objects.create(
                formula_id=f"FRM_{fid}_V1",
                field=f_s, formula_expression=expr, formula_version=1, is_active=True,
            )
