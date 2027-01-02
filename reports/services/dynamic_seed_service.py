"""Idempotent MySQL seeding for dynamic T'Put structure, Measurement/Units, and Tag Mappings."""

from datetime import date

from django.db import transaction

from database.mysql_read_service import fetch_all
from reports.models import (
    CellTagMapping,
    DynamicCellValue,
    MeasurementMaster,
    MeasurementUnit,
    PortalCellRegistry,
    ReportingTable,
    TableColumn,
    TableRow,
)
from reports.services.cell_registry_service import TPUT_COL_FIELD_MAP, ensure_tput_cell_registry_seeded
from reports.services.tput_service import _load_tput_workbook_spec, _parse_tag_expression


def ensure_measurements_and_units_seeded() -> None:
    if MeasurementMaster.objects.exists():
        return
    with transaction.atomic():
        cats = {
            "Mass": "Mass / weight measurements",
            "Volume": "Liquid volume measurements",
            "Mass Flow": "Mass flow rate",
            "Volumetric Flow": "Volumetric / gas flow rate",
            "Density": "Mass per unit volume",
            "General": "Text / unitless / percentage",
        }
        m_objs = {k: MeasurementMaster.objects.create(measurement_name=k, description=v) for k, v in cats.items()}

        u_specs = [
            ("Mass", "Metric Ton", "MT", 1.0),
            ("Mass", "Kilogram", "kg", 0.001),
            ("Volume", "Cubic Meter", "m3", 1.0),
            ("Volume", "Barrel", "bbl", 0.159),
            ("Mass Flow", "Metric Ton per Hour", "MT/hr", 1.0),
            ("Mass Flow", "Metric Ton per Day", "MT/day", 1.0 / 24.0),
            ("Mass Flow", "Kilogram per Hour", "kg/hr", 0.001),
            ("Volumetric Flow", "Cubic Meter per Hour", "m3/hr", 1.0),
            ("Volumetric Flow", "Cubic Meter per Day", "m3/day", 1.0 / 24.0),
            ("Volumetric Flow", "Barrels per Day", "bbl/day", 0.159 / 24.0),
            ("Volumetric Flow", "Thousand Nm3 per Hour", "KNM3/hr", 1.0),
            ("Volumetric Flow", "Thousand Nm3 per Day", "KNM3/day", 1.0 / 24.0),
            ("Density", "Kilogram per Cubic Meter", "kg/m3", 1.0),
            ("General", "Unitless", "-", 1.0),
        ]
        for m_name, u_name, sym, cf in u_specs:
            MeasurementUnit.objects.create(
                measurement=m_objs[m_name],
                unit_name=u_name,
                unit_symbol=sym,
                conversion_factor=cf,
                is_active=True,
            )


def ensure_dynamic_tput_seeded(report_date: date = date(2026, 12, 7)) -> ReportingTable:
    """Idempotently populate ReportingTable, TableColumn, TableRow, DynamicCellValue & CellTagMapping."""
    ensure_measurements_and_units_seeded()
    ensure_tput_cell_registry_seeded()

    tbl, _ = ReportingTable.objects.get_or_create(
        table_id="TPUT_MAIN",
        defaults={"sheet_name": "T'puts", "table_name": "Unit-Wise Throughput & Capacity", "data_version": 1},
    )

    if TableColumn.objects.filter(table=tbl).exists():
        return tbl

    spec = _load_tput_workbook_spec()
    headers = spec["headers"]
    col_letters = [chr(ord("A") + i) for i in range(15)]

    m_by_name = {m.measurement_name: m for m in MeasurementMaster.objects.all()}
    u_by_sym = {u.unit_symbol: u for u in MeasurementUnit.objects.all()}

    col_meta = {
        "A": ("TEXT", "PROTECTED", "General", "-"),
        "B": ("TEXT", "PROTECTED", "General", "-"),
        "C": ("TEXT", "PROTECTED", "General", "-"),
        "D": ("TEXT", "PROTECTED", "General", "-"),
        "E": ("TEXT", "PROTECTED", "General", "-"),
        "F": ("TEXT", "PROTECTED", "General", "-"),
        "G": ("NUMBER", "SOURCE", "Volumetric Flow", "m3/hr"),
        "H": ("NUMBER", "FORMULA", "Volumetric Flow", "m3/day"),
        "I": ("TEXT", "PROTECTED", "General", "-"),
        "J": ("TEXT", "PROTECTED", "General", "-"),
        "K": ("NUMBER", "MANUAL", "Volumetric Flow", "bbl/day"),
        "L": ("NUMBER", "FORMULA", "Volumetric Flow", "bbl/day"),
        "M": ("NUMBER", "MANUAL", "Density", "kg/m3"),
        "N": ("TEXT", "PROTECTED", "General", "-"),
        "O": ("NUMBER", "FORMULA", "Mass Flow", "MT/day"),
    }

    with transaction.atomic():
        for idx, col_l in enumerate(col_letters):
            dtype, dmode, m_name, u_sym = col_meta[col_l]
            TableColumn.objects.create(
                table=tbl,
                col_code=col_l,
                field_id=TPUT_COL_FIELD_MAP[col_l],
                column_name=headers[idx],
                display_order=idx + 1,
                data_type=dtype,
                default_mode=dmode,
                measurement=m_by_name.get(m_name),
                unit=u_by_sym.get(u_sym),
                is_visible=True,
                is_active=True,
            )

        reg_by_coord = {
            r.excel_coordinate: r
            for r in PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN")
        }

        # Fetch tag_master once for initial CellTagMapping
        tm_rows = fetch_all("SELECT tag_id, tag_name FROM tag_master")
        tm_by_lower = {r["tag_name"].lower(): r for r in tm_rows}

        for r_order, r in enumerate(spec["rows"], 1):
            r_idx = r["row_index"]
            row_code = f"R{r_idx:02d}"
            proc_name = str(r["values"][0] or "").strip()
            TableRow.objects.create(
                table=tbl,
                row_code=row_code,
                row_name=proc_name,
                display_order=r_order,
                is_active=True,
            )

            for c_i, col_l in enumerate(col_letters):
                coord = f"{col_l}{r_idx}"
                reg = reg_by_coord.get(coord)
                if not reg:
                    continue
                raw_v = r["values"][c_i]
                num_v = None
                txt_v = ""
                if isinstance(raw_v, (int, float)) and not isinstance(raw_v, bool):
                    num_v = float(raw_v)
                    txt_v = str(raw_v)
                elif raw_v is not None:
                    txt_v = str(raw_v)

                mode = "SOURCE" if reg.cell_type == "PHD" else reg.cell_type
                DynamicCellValue.objects.get_or_create(
                    cell=reg,
                    report_date=report_date,
                    defaults={
                        "cell_mode": mode,
                        "text_value": txt_v[:255],
                        "numeric_value": num_v if mode == "MANUAL" else None,
                    },
                )

                # Seed multi-tag mappings on column G (PHD source cells)
                if col_l == "G" and r["values"][4]:
                    tags, _ = _parse_tag_expression(r["values"][4])
                    for seq, t_name in enumerate(tags, 1):
                        tm = tm_by_lower.get(t_name.lower())
                        if tm:
                            CellTagMapping.objects.create(
                                cell=reg,
                                tag_id=int(tm["tag_id"]),
                                tag_name=tm["tag_name"],
                                mapping_role="PRIMARY" if seq == 1 else "COMPONENT",
                                sequence_order=seq,
                                aggregation_method="SUM" if len(tags) > 1 else "AVG",
                                is_active=True,
                            )
    return tbl
