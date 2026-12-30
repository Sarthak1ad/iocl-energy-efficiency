"""Validation comparator: Python Daily E&L results vs original Excel snapshot."""

from backend.services.workbook_reference_service import load_daily_el_excel_snapshot


def validate_against_excel(report_result: dict) -> list[dict]:
    """Compare Python calculated rows against 'Daily E&L report' cached cells (2026-12-07)."""
    snap = load_daily_el_excel_snapshot()
    if not snap.get("available"):
        return []
    xc = snap["cells"]
    out = []
    for r in report_result["rows"]:
        cell = r["excel_cell"]
        if cell not in xc:
            continue
        x_val = xc[cell]
        p_val = r["python_value"]
        if not isinstance(x_val, (int, float)):
            continue
        if p_val is None:
            status = "PENDING_SOURCE_DATA"
            diff = None
            pct = None
        else:
            diff = float(p_val) - float(x_val)
            pct = (abs(diff) / abs(float(x_val)) * 100.0) if float(x_val) != 0 else 0.0
            if abs(diff) <= 1e-4 or pct <= 0.05:
                status = "EXACT_OR_MATCH"
            elif pct <= 2.5:
                status = "SAMPLING_INTERVAL_DELTA"
            else:
                status = "INVESTIGATE_DELTA"
        out.append({
            "section": r["section"],
            "metric": r["label"],
            "uom": r["uom"],
            "excel_cell": cell,
            "excel_value": float(x_val),
            "python_value": float(p_val) if p_val is not None else None,
            "difference": diff,
            "pct_diff": pct,
            "status": status,
        })
    return out
