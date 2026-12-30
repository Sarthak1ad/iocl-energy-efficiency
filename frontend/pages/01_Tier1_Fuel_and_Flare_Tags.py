"""Tier 1 — Fuel and Flare Tags Data Module (Streamlit Page)."""

import sys
from pathlib import Path
from datetime import date

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import plotly.express as px
import streamlit as st

from backend.calculations.fuel_flare_tags_service import (
    FUEL_FLARE_PHYSICAL_TAGS,
    compute_fuel_and_flare_tags,
)
from backend.services.phd_data_service import get_available_phd_date_bounds, get_tag_timeseries
from frontend.components.styles import CUSTOM_CSS

st.set_page_config(page_title="Tier 1: Fuel & Flare Tags", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data(ttl=300)
def _cached_bounds():
    return get_available_phd_date_bounds()


@st.cache_data(ttl=300)
def _cached_fuel_flare(report_date: date):
    return compute_fuel_and_flare_tags(report_date)


def _fmt(v, d=2):
    return "—" if v is None else f"{v:,.{d}f}"


st.sidebar.title("Tier 1: Fuel & Flare Controls")
try:
    min_d, max_d = _cached_bounds()
except Exception as exc:
    st.error(f"Database connection failed: {exc}")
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

data = _cached_fuel_flare(selected_date)
rollups = data["tag_rollups"]
totals = data["process_totals"]

st.title("Tier 1: Fuel and Flare Tags")
st.caption(
    f"Source Sheet: `Fuel and Flare tags ` | Operating Window: **{data['report_date']} (-1d 07:00 -> 07:00)** | "
    "10-min MySQL `tag_readings` (vs 1h Excel PHDGetData)"
)

# ------------------------------------------------------------------
# A. Overview Cards
# ------------------------------------------------------------------
st.subheader("A. Tier 1 Overview (PHD-Derived Process Totals)")
ok_cnt = sum(1 for r in rollups if r["status"] == "OK")
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Tags with Data", f"{ok_cnt} / {len(rollups)}")
c2.metric("Process IFO (PHD)", f"{_fmt(totals['process_ifo_mtpd'])} MT/d")
c3.metric("Process FG (PHD)", f"{_fmt(totals['process_fg_mtpd'])} MT/d")
c4.metric("HGU Purge Gas", f"{_fmt(totals['hgu_purge_gas_mtpd'])} MT/d")
c5.metric("FGRS Recovery", f"{_fmt(totals['fgrs_recovery_mtpd'])} MT/d")
c6.metric("Flare Mol. Wt.", f"{_fmt(totals['flare_mw_avg'])} g/mol")

# ------------------------------------------------------------------
# B. Tag Registry & 24h Rollups (A5:AZ53)
# ------------------------------------------------------------------
st.subheader("B. Tag Registry, 24h Averages & Quality Status (`A5:AZ53`)")
df_roll = pd.DataFrame(rollups)

f1, f2 = st.columns([2, 3])
status_opts = ["All"] + sorted(df_roll["status"].unique().tolist())
sel_status = f1.selectbox("Filter by Quality Status", status_opts)
q = f2.text_input("Search label or PHD tag", value="")

disp_roll = df_roll.copy()
if sel_status != "All":
    disp_roll = disp_roll[disp_roll["status"] == sel_status]
if q.strip():
    ql = q.strip().lower()
    disp_roll = disp_roll[
        disp_roll["label"].str.lower().str.contains(ql, na=False)
        | disp_roll["phd_tag"].str.lower().str.contains(ql, na=False)
    ]

st.dataframe(
    disp_roll.rename(columns={
        "excel_col": "Excel Col",
        "label": "Parameter / Description",
        "phd_tag": "PHD Tag / Expression",
        "source_type": "Source Type",
        "samples": "Samples (10-min)",
        "confidence": "Confidence",
        "avg_value": "24h Avg",
        "total_mtpd": "Total (MT/day)",
        "status": "Status",
    }),
    use_container_width=True,
    hide_index=True,
)

# Interactive 10-min trend viewer
with st.expander("Inspect 10-Minute PHD Readings Trend", expanded=False):
    sel_tag = st.selectbox("Select Physical PHD Tag", FUEL_FLARE_PHYSICAL_TAGS)
    ts_df = get_tag_timeseries(selected_date, sel_tag)
    if ts_df.empty:
        st.info(f"No `tag_readings` rows found for `{sel_tag}` in this 24h window.")
    else:
        fig = px.line(ts_df, x="reading_timestamp", y="tag_value", title=f"{sel_tag} (10-min Readings)")
        fig.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)

# ------------------------------------------------------------------
# C. Unit-Wise Fuel Summary Matrix (A55:K63)
# ------------------------------------------------------------------
st.subheader("C. Unit-Wise Fuel Summary Matrix (`A55:K63`)")
st.caption("Note: `TPS` values originate in Tier 2 (`Summary !E9, D9`) and are left NULL here; `DCU` IFO shows pure PHD `V51` (Excel `F58` overrides to `4.8`).")
df_mat = pd.DataFrame(data["unit_matrix"])[
    ["unit", "ifo_mtph", "fg_mtph", "ifo_mtpd", "fg_mtpd", "ln_mtpd", "pg_mtpd", "ng_mtpd", "total_ifo_fg_mtph", "source_note"]
].rename(columns={
    "unit": "UNITS",
    "ifo_mtph": "IFO (MT/h)",
    "fg_mtph": "FG (MT/h)",
    "ifo_mtpd": "IFO (MT/day)",
    "fg_mtpd": "FG (MT/day)",
    "ln_mtpd": "LN (MT/day)",
    "pg_mtpd": "PG (MT/day)",
    "ng_mtpd": "NG (MT/day)",
    "total_ifo_fg_mtph": "IFO+FG (MT/h)",
    "source_note": "Source / Traceability",
})
st.dataframe(df_mat, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------
# D. Excel vs Python Validation (2026-12-07)
# ------------------------------------------------------------------
st.subheader("D. Excel vs Python Validation (`2026-12-07` Snapshot)")
if not data["validation"]:
    st.info("Validation table is available when the `2026-12-07` Excel snapshot date is selected.")
else:
    st.dataframe(pd.DataFrame(data["validation"]), use_container_width=True, hide_index=True)
