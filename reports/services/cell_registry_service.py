"""Global Cell ID Registry service backed by MySQL reports_cell_registry."""

from functools import lru_cache
from typing import Any

from django.db.models import Q

from reports.models import PortalCellRegistry
from reports.services.tput_service import (
    EDITABLE_COL_LETTERS,
    FORMULA_COL_LETTERS,
    _load_tput_workbook_spec,
)

TPUT_COL_FIELD_MAP: dict[str, tuple[str, str, str]] = {
    # col_letter: (field_id, cell_type, data_source)
    "A": ("PROCESS", "PROTECTED", "Workbook Master"),
    "B": ("PROCESS_TYPE", "PROTECTED", "Workbook Master"),
    "C": ("UNIT_CAP_BASIS", "PROTECTED", "Workbook Master"),
    "D": ("FEED_STREAMS", "PROTECTED", "Workbook Master"),
    "E": ("TAG", "PROTECTED", "Workbook / tag_master"),
    "F": ("TAG_UOM", "PROTECTED", "Workbook Master"),
    "G": ("VALUE", "PHD", "MySQL tag_readings (24h AVG)"),
    "H": ("TPUT_DAY", "FORMULA", "MySQL TPutFormula"),
    "I": ("UOM", "PROTECTED", "Workbook Master"),
    "J": ("UOM_BASIS", "PROTECTED", "Workbook Master"),
    "K": ("DESIGN_CAP", "MANUAL", "MySQL TPutManualEdit / Workbook"),
    "L": ("UTIL_CAP", "FORMULA", "MySQL TPutFormula"),
    "M": ("DENSITY", "MANUAL", "MySQL TPutManualEdit / Workbook"),
    "N": ("REMARKS", "PROTECTED", "Workbook Master"),
    "O": ("OUTPUT", "FORMULA", "MySQL TPutFormula"),
}


def ensure_tput_cell_registry_seeded() -> int:
    """Seed all 285 T'puts!A2:O21 cells into MySQL reports_cell_registry if not already present."""
    existing_count = PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN").count()
    if existing_count >= 285:
        return existing_count

    spec = _load_tput_workbook_spec()
    headers = spec["headers"]
    col_letters = [chr(ord("A") + i) for i in range(15)]

    objs: list[PortalCellRegistry] = []
    for r in spec["rows"]:
        r_idx = r["row_index"]
        row_id = f"R{r_idx:02d}"
        proc_name = str(r["values"][0] or "").strip()
        for c_i, col_l in enumerate(col_letters):
            field_id, ctype, dsrc = TPUT_COL_FIELD_MAP[col_l]
            coord = f"{col_l}{r_idx}"
            cell_id = f"TPUT_{row_id}_{field_id}"
            is_edit = col_l in EDITABLE_COL_LETTERS
            is_form = col_l in FORMULA_COL_LETTERS
            is_prot = not is_edit and not is_form
            objs.append(
                PortalCellRegistry(
                    cell_id=cell_id,
                    sheet_id="TPUT",
                    sheet_name="T'puts",
                    table_id="TPUT_MAIN",
                    table_name="Unit-Wise Throughput & Capacity",
                    row_id=row_id,
                    row_name=proc_name,
                    field_id=field_id,
                    column_name=headers[c_i],
                    excel_coordinate=coord,
                    cell_type=ctype,
                    data_source=dsrc,
                    is_editable=is_edit,
                    is_formula_allowed=is_form,
                    is_protected=is_prot,
                )
            )
    PortalCellRegistry.objects.bulk_create(objs, ignore_conflicts=True)
    return PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN").count()


@lru_cache(maxsize=1)
def get_tput_registry_maps() -> tuple[dict[str, PortalCellRegistry], dict[str, str], dict[str, str]]:
    """Return cached (by_coord, cell_id_to_coord, coord_to_cell_id) from a single query."""
    qs = list(PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN"))
    if len(qs) < 285:
        ensure_tput_cell_registry_seeded()
        qs = list(PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN"))
    by_coord: dict[str, PortalCellRegistry] = {}
    cid_to_coord: dict[str, str] = {}
    coord_to_cid: dict[str, str] = {}
    for rec in qs:
        by_coord[rec.excel_coordinate] = rec
        cid_to_coord[rec.cell_id] = rec.excel_coordinate
        coord_to_cid[rec.excel_coordinate] = rec.cell_id
    return by_coord, cid_to_coord, coord_to_cid


def search_cell_registry(query: str = "", limit: int = 20) -> list[dict[str, Any]]:
    """Searchable cell registry autocomplete for Formula Editor."""
    ensure_tput_cell_registry_seeded()
    qs = PortalCellRegistry.objects.all()
    q = (query or "").strip()
    if q:
        qs = qs.filter(
            Q(cell_id__icontains=q)
            | Q(row_name__icontains=q)
            | Q(column_name__icontains=q)
            | Q(excel_coordinate__icontains=q)
            | Q(sheet_name__icontains=q)
        )
    return [
        {
            "cell_id": r.cell_id,
            "sheet_name": r.sheet_name,
            "table_name": r.table_name,
            "row_name": r.row_name,
            "column_name": r.column_name,
            "excel_coordinate": r.excel_coordinate,
            "cell_type": r.cell_type,
        }
        for r in qs[:limit]
    ]
