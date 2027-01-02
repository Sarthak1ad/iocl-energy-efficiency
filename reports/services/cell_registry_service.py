"""Global Cell ID Registry service backed by MySQL reports_cell_registry."""

from functools import lru_cache
from typing import Any

from django.db.models import Q

from reports.models import PortalCellRegistry
from reports.services.tput_service import _load_tput_workbook_spec

TPUT_COL_FIELD_MAP: dict[str, str] = {
    "A": "PROCESS",
    "B": "PROCESS_TYPE",
    "C": "UNIT_CAP_BASIS",
    "D": "FEED_STREAMS",
    "E": "TAG",
    "F": "TAG_UOM",
    "G": "VALUE",
    "H": "TPUT_DAY",
    "I": "UOM",
    "J": "UOM_BASIS",
    "K": "DESIGN_CAP",
    "L": "UTIL_CAP",
    "M": "DENSITY",
    "N": "REMARKS",
    "O": "OUTPUT",
}


def _classify_tput_cell(col_l: str, r_idx: int, raw_v: Any, raw_f: Any, tag_expr: Any) -> tuple[str, str, bool, bool, bool]:
    """Classify an individual T'puts cell strictly from its workbook content (not column assumptions)."""
    is_excel_formula = isinstance(raw_f, str) and raw_f.startswith("=") and "_xll.ExcelCompanion" not in raw_f
    if is_excel_formula:
        return "FORMULA", "MySQL TPutFormula", False, True, False
    if col_l == "G" and tag_expr:
        return "PHD", "MySQL tag_readings (24h AVG)", False, False, True
    if (col_l in ("K", "M") and raw_v != "-") or (col_l == "L" and r_idx == 21):
        return "MANUAL", "MySQL TPutManualEdit / Workbook", True, False, False
    dsrc = "Workbook / tag_master" if col_l == "E" else "Workbook Master"
    return "PROTECTED", dsrc, False, False, True


def sync_tput_cell_registry_types() -> int:
    """Ensure all 285 T'puts cells exist and have accurate per-cell types without regenerating IDs."""
    spec = _load_tput_workbook_spec()
    headers = spec["headers"]
    col_letters = [chr(ord("A") + i) for i in range(15)]

    existing = {r.cell_id: r for r in PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN")}
    to_create: list[PortalCellRegistry] = []
    to_update: list[PortalCellRegistry] = []

    for r in spec["rows"]:
        r_idx = r["row_index"]
        row_id = f"R{r_idx:02d}"
        proc_name = str(r["values"][0] or "").strip()
        tag_expr = r["values"][4]
        for c_i, col_l in enumerate(col_letters):
            field_id = TPUT_COL_FIELD_MAP[col_l]
            coord = f"{col_l}{r_idx}"
            cell_id = f"TPUT_{row_id}_{field_id}"
            ctype, dsrc, is_edit, is_form, is_prot = _classify_tput_cell(
                col_l, r_idx, r["values"][c_i], r["formulas"][c_i], tag_expr
            )
            if cell_id in existing:
                rec = existing[cell_id]
                if (
                    rec.cell_type != ctype
                    or rec.data_source != dsrc
                    or rec.is_editable != is_edit
                    or rec.is_formula_allowed != is_form
                    or rec.is_protected != is_prot
                ):
                    rec.cell_type = ctype
                    rec.data_source = dsrc
                    rec.is_editable = is_edit
                    rec.is_formula_allowed = is_form
                    rec.is_protected = is_prot
                    to_update.append(rec)
            else:
                to_create.append(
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

    if to_create:
        PortalCellRegistry.objects.bulk_create(to_create, ignore_conflicts=True)
    if to_update:
        PortalCellRegistry.objects.bulk_update(
            to_update, ["cell_type", "data_source", "is_editable", "is_formula_allowed", "is_protected"]
        )
    get_tput_registry_maps.cache_clear()
    return PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN").count()


def ensure_tput_cell_registry_seeded() -> int:
    existing_count = PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN").count()
    if existing_count >= 285:
        return existing_count
    return sync_tput_cell_registry_types()


@lru_cache(maxsize=1)
def get_tput_registry_maps() -> tuple[dict[str, PortalCellRegistry], dict[str, str], dict[str, str]]:
    """Return cached (by_coord, cell_id_to_coord, coord_to_cell_id) from a single query."""
    qs = list(PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN"))
    if len(qs) < 285:
        sync_tput_cell_registry_types()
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
