"""IOCL Guwahati Refinery EII & Throughput Reporting Portal — Module 01: Daily E&L Report."""

import sys
from pathlib import Path
from datetime import date

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st

from backend.calculations.daily_el_engine import compute_daily_el_report
from backend.services.phd_data_service import get_available_phd_date_bounds
from backend.validation.daily_el_validator import validate_against_excel
from frontend.components.styles import CUSTOM_CSS

st.set_page_config(
    page_title="IOCL Daily E&L Report",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def _fmt(val, decimals=2):
    if val is None:
        return "—"
    if isinstance(val, (int, float)):
        return f"{val:,.{decimals}f}"
    return str(val)


def _kpi_card(label: str, value: str, sub: str = ""):
    st.markdown(
        f"""<div class="kpi-card">
          <div class="kpi-label">{label}</div>
          <div class="kpi-value">{value}</div>
          <div class="kpi-sub">{sub}</div>
        </div>""",
        unsafe_allow_html=True,
    )


@st.cache_data(ttl=300)
def _cached_date_bounds():
    return get_available_phd_date_bounds()


@st.cache_data(ttl=300)
def _cached_daily_el(report_date: date, overrides_items: tuple, apply_excel_overrides: bool):
    return compute_daily_el_report(
        report_date,
        manual_overrides=dict(overrides_items),
        apply_excel_manual_overrides=apply_excel_overrides,
    )


# ------------------------------------------------------------------
# Sidebar: Date Selection & Optional Manual Inputs
# ------------------------------------------------------------------
st.sidebar.title("Daily E&L Controls")
try:
    min_d, max_d = _cached_date_bounds()
except Exception as exc:
    st.error(
        f"Database connection failed: {exc}\n\n"
        "Ensure `MYSQL_PASSWORD` is set and saved (`Ctrl+S`) in `D:\\ReportEIIIOCLFrontend\\.env` "
        "(or set `$env:MYSQL_PASSWORD` in your terminal before running Streamlit)."
    )
    st.stop()
default_d = date(2026, 12, 7)
if min_d and max_d and not (min_d <= default_d <= max_d):
    default_d = max_d

selected_date = st.sidebar.date_input(
    "Reporting Date (07:00 to 07:00)",
    value=default_d,
    min_value=min_d or date(2026, 10, 1),
    max_value=max_d or date(2026, 12, 20),
)

with st.sidebar.expander("Manual Inputs (Optional Override)", expanded=False):
    st.caption("Used when manual inputs are not yet stored in OPERATIONAL_READINGS. Leave blank to use workbook snapshot (2026-12-07) or NULL.")
    crude_in = st.text_input("Crude T'put (MT)", value="")
    coke_in = st.text_input("Coke Indmax (MT)", value="")
    grid_in = st.text_input("132 KV Grid Import (MWh)", value="")

apply_excel_ov = st.sidebar.checkbox(
    "Apply Excel Manual Overrides (2026-12-07)",
    value=True,
    help="Excel overrides DCU IFO=4.8 MT (Fuel & Flare!F58) and Boiler-7 FG=28.8 MT (Summary!D8). Uncheck for pure MySQL PHD values.",
)

overrides = {}
for k, raw in [("crude_tput_mt", crude_in), ("coke_indmax_mt", coke_in), ("grid_import_mwh", grid_in)]:
    if raw.strip():
        try:
            overrides[k] = float(raw.strip())
        except ValueError:
            st.sidebar.warning(f"Invalid number for {k}; ignored.")

report = _cached_daily_el(selected_date, tuple(sorted(overrides.items())), apply_excel_ov)
validation_rows = validate_against_excel(report) if report["is_excel_snapshot_date"] else []
val_by_cell = {v["excel_cell"]: v for v in validation_rows}

# ------------------------------------------------------------------
# Header
# ------------------------------------------------------------------
st.title("IOCL Guwahati Refinery — Daily Energy & Loss Report")
st.caption(f"Module 01 | Operating Day ending **{report['report_date']} 07:00** | Source: MySQL `iocl_energy_portal` + Python Calculation Engine")

# ------------------------------------------------------------------
# SECTION A: REPORT OVERVIEW
# ------------------------------------------------------------------
st.subheader("A. Report Overview")
kpis = report["summary_kpis"]

c1, c2, c3, c4, c5, c6 = st.columns(6)
with c1:
    _kpi_card("Crude T'put", f"{_fmt(kpis['crude_tput_mt'], 0)} MT", "Target: 3,600 MT")
with c2:
    _kpi_card("Fuel", f"{_fmt(kpis['fuel_mt'], 2)} MT", f"{_fmt(kpis['fuel_pct_crude'], 2)}% on crude")
with c3:
    _kpi_card("Fuel & Loss", f"{_fmt(kpis['fuel_and_loss_mt'], 2)} MT", f"{_fmt(kpis['fuel_and_loss_pct'], 2)}% on crude")
with c4:
    _kpi_card("MBN", _fmt(kpis["mbn"], 2), "Target: 103.90")
with c5:
    _kpi_card("EII", _fmt(kpis["eii"], 2), "Target: 142.70")
with c6:
    _kpi_card("Flare Loss", f"{_fmt(kpis['flare_loss_mtd'], 3)} MT/d", f"Steam: {_fmt(kpis['steam_avg_tph'], 1)} TPH | Power: {_fmt(kpis['power_avg_mw'], 2)} MW")

# ------------------------------------------------------------------
# SECTION B: DETAILED REPORT
# ------------------------------------------------------------------
st.subheader("B. Detailed Report")
df_rows = pd.DataFrame(report["rows"])

f1, f2, f3 = st.columns([2, 2, 3])
sections = ["All Sections"] + list(dict.fromkeys(df_rows["section"].tolist()))
sel_section = f1.selectbox("Filter by Section", sections)
input_types = ["All Sources"] + sorted(df_rows["input_type"].unique().tolist())
sel_type = f2.selectbox("Filter by Source Type", input_types)
search_q = f3.text_input("Search parameter, cell, or PHD tag", value="")

filtered = df_rows.copy()
if sel_section != "All Sections":
    filtered = filtered[filtered["section"] == sel_section]
if sel_type != "All Sources":
    filtered = filtered[filtered["input_type"] == sel_type]
if search_q.strip():
    q = search_q.strip().lower()
    filtered = filtered[
        filtered["label"].str.lower().str.contains(q, na=False)
        | filtered["excel_cell"].str.lower().str.contains(q, na=False)
        | filtered["phd_tags"].str.lower().str.contains(q, na=False)
    ]

display_cols = ["section", "label", "uom", "target", "python_value", "cum_month", "excel_cell", "input_type", "source_sheet"]
disp_df = filtered[display_cols].rename(columns={
    "section": "Section",
    "label": "Parameter / Line Item",
    "uom": "UOM",
    "target": "STGT / Target",
    "python_value": "Actual (Python)",
    "cum_month": "Cum. Month",
    "excel_cell": "Excel Cell",
    "input_type": "Source Type",
    "source_sheet": "Upstream Sheet",
})
st.dataframe(disp_df, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------
# SECTION C: CALCULATION TRACEABILITY & EXCEL VALIDATION
# ------------------------------------------------------------------
st.subheader("C. Calculation Traceability & Excel Validation")

options = [f"{r['excel_cell']} — {r['section']} : {r['label']}" for r in report["rows"]]
selected_opt = st.selectbox("Select a report value to inspect full lineage", options)
sel_cell = selected_opt.split(" — ")[0]
sel_row = next(r for r in report["rows"] if r["excel_cell"] == sel_cell)
v_info = val_by_cell.get(sel_cell)

t_left, t_right = st.columns(2)
with t_left:
    st.markdown(
        f"""<div class="trace-box">
          <b>Original Excel Cell:</b> <code>Daily E&amp;L report!{sel_row['excel_cell']}</code><br>
          <b>Source Worksheet:</b> <code>{sel_row['source_sheet']}</code> (Cell: <code>{sel_row['source_cell']}</code>)<br>
          <b>PHD Tag(s):</b> <code>{sel_row['phd_tags']}</code><br>
          <b>Original Formula:</b> <code>{sel_row['original_formula']}</code><br>
          <b>Intermediate Steps:</b> {sel_row['calculation_steps']}
        </div>""",
        unsafe_allow_html=True,
    )
with t_right:
    py_str = _fmt(sel_row["python_value"], 6)
    ex_str = _fmt(v_info["excel_value"], 6) if v_info else "N/A (non-snapshot date)"
    diff_str = _fmt(v_info["difference"], 6) if (v_info and v_info["difference"] is not None) else "—"
    st_str = v_info["status"] if v_info else ("COMPUTED" if sel_row["python_value"] is not None else "PENDING_INPUT")
    st.markdown(
        f"""<div class="trace-box">
          <b>Python Calculated Result:</b> <code>{py_str} {sel_row['uom']}</code><br>
          <b>Original Excel Result (2026-12-07):</b> <code>{ex_str}</code><br>
          <b>Difference:</b> <code>{diff_str}</code><br>
          <b>Validation Status:</b> <code>{st_str}</code>
        </div>""",
        unsafe_allow_html=True,
    )

if validation_rows:
    with st.expander("Full Excel vs Python Validation Table (2026-12-07 Snapshot)", expanded=False):
        vdf = pd.DataFrame(validation_rows)
        st.dataframe(vdf, use_container_width=True, hide_index=True)
