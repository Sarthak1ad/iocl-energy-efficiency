"""T'Put Data-Only Service (Phase 5).

Fetches ONLY actual database values:
- MySQL iocl_energy_portal.tag_readings (07:00-07:00) for column G (Value)
- Django TPutManualValue for columns K (Design Capacity), M (Density), and L21 (SRU)

Does NOT calculate H, L (R03..R20), O, G25, or M26.
Marks formula-dependent columns as 'Pending Formula Implementation'.
"""

from datetime import date
from typing import Any

from backend.services.phd_data_service import get_tag_window_stats
from reports.models import TPutFieldMaster, TPutManualValue
from reports.services.tput_seed_service import TPUT_ROWS_SPEC, ensure_tput_seeded


def _collect_base_tags(fields: list[TPutFieldMaster]) -> list[str]:
    tags: set[str] = set()
    for f in fields:
        if not f.phd_tag_expr:
            continue
        expr = f.phd_tag_expr.split("*")[0]
        for p in expr.split("+"):
            if p.strip():
                tags.add(p.strip())
    return sorted(tags)


def _eval_phd_source_only(tag_expr: str, stats: dict[str, dict[str, Any]]) -> tuple[float | None, int]:
    """Retrieve raw/aggregate PHD source value from MySQL; preserve NULL when missing."""
    if not tag_expr:
        return None, 0
    if "*" in tag_expr:
        base, mult_s = tag_expr.split("*", 1)
        st = stats.get(base.strip(), {})
        avg = st.get("avg")
        cnt = int(st.get("sample_count", 0))
        return (float(avg) * float(mult_s.strip()), cnt) if avg is not None else (None, cnt)
    parts = [p.strip() for p in tag_expr.split("+") if p.strip()]
    avgs = [stats.get(p, {}).get("avg") for p in parts]
    cnts = [int(stats.get(p, {}).get("sample_count", 0)) for p in parts]
    min_cnt = min(cnts) if cnts else 0
    if any(a is None for a in avgs):
        return None, min_cnt
    return float(sum(float(a) for a in avgs)), min_cnt


def get_tput_data_only(report_date: date) -> dict[str, Any]:
    """Return T'puts A2:O21 and G25:M26 with actual DB values only (no formula calculation)."""
    ensure_tput_seeded(report_date)
    fields = list(TPutFieldMaster.objects.all().order_by("row_index", "col_letter"))
    field_by_id = {f.field_id: f for f in fields}

    base_tags = _collect_base_tags(fields)
    stats = get_tag_window_stats(report_date, base_tags)

    phd_values: dict[str, tuple[float | None, int]] = {}
    for f in fields:
        if f.field_category == TPutFieldMaster.CAT_DB_SOURCE:
            phd_values[f.field_id] = _eval_phd_source_only(f.phd_tag_expr, stats)

    manual_values: dict[str, float | None] = {
        mv.field.field_id: mv.value
        for mv in TPutManualValue.objects.filter(reporting_date=report_date).select_related("field")
    }

    main_rows = []
    for (
        r_idx, proc, ptype, basis, stream, tag_expr, tag_uom, uom, uom_basis,
        _des_k, _dens_m, remarks, _h_frm, l_item, _o_frm,
    ) in TPUT_ROWS_SPEC:
        r_tag = f"R{r_idx:02d}"

        g_fid = f"TPUT_{r_tag}_G"
        g_val, g_samples = phd_values.get(g_fid, (None, 0))

        k_fid = f"TPUT_{r_tag}_K"
        k_obj = field_by_id.get(k_fid)
        k_val = manual_values.get(k_fid)

        m_fid = f"TPUT_{r_tag}_M"
        m_obj = field_by_id.get(m_fid)
        m_val = manual_values.get(m_fid)

        l_fid = f"TPUT_{r_tag}_L"
        l_obj = field_by_id.get(l_fid)
        is_l_manual = isinstance(l_item, (int, float))
        l_val = manual_values.get(l_fid) if is_l_manual else None

        main_rows.append({
            "row_index": r_idx,
            "A_PROCESSES": proc,
            "B_PROCESS_TYPE": ptype,
            "C_BASIS": basis,
            "D_FEED_STREAMS": stream,
            "E_TPUT_TAGS": tag_expr,
            "F_TAGS_UOM": tag_uom,
            "G_VALUE": {"field_id": g_fid if tag_expr else None, "value": g_val, "samples": g_samples},
            "H_TPUT_DAY": {"field_id": f"TPUT_{r_tag}_H", "pending_formula": f"TPUT_{r_tag}_H" in field_by_id},
            "I_UOM": uom,
            "J_UOM_BASIS": uom_basis,
            "K_DESIGN_CAP": {"field_id": k_fid, "value": k_val, "is_editable": bool(k_obj and k_obj.is_editable)},
            "L_UTILIZED_CAP": {
                "field_id": l_fid,
                "value": l_val,
                "is_editable": bool(is_l_manual and l_obj and l_obj.is_editable),
                "pending_formula": not is_l_manual,
            },
            "M_DENSITY": {"field_id": m_fid, "value": m_val, "is_editable": bool(m_obj and m_obj.is_editable)},
            "N_REMARKS": remarks,
            "O_TPUT_MTPD": {"field_id": f"TPUT_{r_tag}_O", "pending_formula": f"TPUT_{r_tag}_O" in field_by_id},
        })

    scratch_cells = [
        {"coord": "G25", "field_id": "TPUT_R25_G", "status": "Pending Formula Implementation"},
        {"coord": "M26", "field_id": "TPUT_R26_M", "status": "Pending Formula Implementation"},
    ]

    return {
        "report_date": report_date.strftime("%Y-%m-%d"),
        "main_rows": main_rows,
        "scratch_cells": scratch_cells,
    }
