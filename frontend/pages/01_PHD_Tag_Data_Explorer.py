"""Unified Tier 1 Module: PHD Tag Data Explorer (All 11 Source Worksheets)."""

import sys
from pathlib import Path
from datetime import date

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import plotly.express as px
import streamlit as st

from backend.calculations.fuel_flare_tags_service import FUEL_FLARE_PHYSICAL_TAGS
from backend.calculations.tier1_phd_explorer_service import TIER1_SHEETS, compute_tier1_sheet
from backend.services.phd_data_service import get_available_phd_date_bounds, get_tag_timeseries
from frontend.components.styles import CUSTOM_CSS

st.set_page_config(page_title="PHD Tag Data Explorer", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data(ttl=300)
def _cached_bounds():
    return get_available_phd_date_bounds()


@st.cache_data(ttl=300)
def _cached_tier1(sheet_name: str, report_date: date):
    return compute_tier1_sheet(sheet_name, report_date)


def _fmt(v, d=2):
    return "—" if v is None else f"{v:,.{d}f}"


st.sidebar.title("PHD Tag Data Explorer")
try:
    min_d, max_d = _cached_bounds()
except Exception as exc:
    st.error(f"Database connection failed: {exc}")
    st.stop()

default_d = date(2026, 12, 7)
if min_d and max_d and not (min_d <= default_d <= max_d):
    default_d = max_d

selected_sheet = st.sidebar.selectbox("Select Tier 1 Source Worksheet", TIER1_SHEETS, index=0)
selected_date = st.sidebar.date_input(
    "Reporting Date (07:00 to 07:00)",
    value=default_d,
    min_value=min_d or date(2026, 10, 1),
    max_value=max_d or date(2026, 12, 20),
)

data = _cached_tier1(selected_sheet, selected_date)

st.title("Tier 1: PHD Tag Data Explorer")
st.caption(
    f"Worksheet: `{selected_sheet}` | Operating Window: **{selected_date} (-1d 07:00 -> 07:00)** | "
    "Source: MySQL `tag_readings` (10-min)"
)

# ------------------------------------------------------------------
# Unified Fuel & Flare View vs Generic Tier 1 View
# ------------------------------------------------------------------
if data["mode"] == "FUEL_FLARE":
    rollups = data["tag_rollups"]
    totals = data["process_totals"]
    ok_cnt = sum(1 for r in rollups if r["status"] == "OK")

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Tags with Data", f"{ok_cnt} / {len(rollups)}")
    c2.metric("Process IFO (PHD)", f"{_fmt(totals['process_ifo_mtpd'])} MT/d")
    c3.metric("Process FG (PHD)", f"{_fmt(totals['process_fg_mtpd'])} MT/d")
    c4.metric("HGU Purge Gas", f"{_fmt(totals['hgu_purge_gas_mtpd'])} MT/d")
    c5.metric("FGRS Recovery", f"{_fmt(totals['fgrs_recovery_mtpd'])} MT/d")
    c6.metric("Flare Mol. Wt.", f"{_fmt(totals['flare_mw_avg'])} g/mol")

    st.info("Downstream Traceability: Supplies `Daily E&L report`, `RHQ ENCON DOR`, `GR ENCON DOR`, `Flare `.")

    tab1, tab2, tab3, tab4 = st.tabs([
        "Tag Registry & Aggregates",
        "Unit-Wise Fuel Matrix (A55:K63)",
        "Raw Timestamped Readings",
        "Excel vs Python Validation",
    ])

    with tab1:
        df_roll = pd.DataFrame(rollups)
        f1, f2 = st.columns([2, 3])
        sel_st = f1.selectbox("Filter Status", ["All"] + sorted(df_roll["status"].unique().tolist()))
        q = f2.text_input("Search label or PHD tag", value="")
        if sel_st != "All":
            df_roll = df_roll[df_roll["status"] == sel_st]
        if q.strip():
            ql = q.strip().lower()
            df_roll = df_roll[df_roll["label"].str.lower().str.contains(ql, na=False) | df_roll["phd_tag"].str.lower().str.contains(ql, na=False)]
        st.dataframe(df_roll, width="stretch", hide_index=True)

    with tab2:
        st.caption("`TPS` comes from Tier 2 (`Summary !E9, D9`) and is left NULL here; `DCU` IFO shows pure PHD `V51`.")
        st.dataframe(pd.DataFrame(data["unit_matrix"]), width="stretch", hide_index=True)

    with tab3:
        sel_tag = st.selectbox("Select Physical PHD Tag", FUEL_FLARE_PHYSICAL_TAGS)
        ts_df = get_tag_timeseries(selected_date, sel_tag)
        if ts_df.empty:
            st.warning(f"No `tag_readings` rows for `{sel_tag}` in this 24h window.")
        else:
            fig = px.line(ts_df, x="reading_timestamp", y="tag_value", title=f"{sel_tag} (10-min Readings)")
            fig.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig, width="stretch")
            st.dataframe(ts_df, width="stretch", hide_index=True)

    with tab4:
        if not data["validation"]:
            st.info("Validation is available on the `2026-12-07` Excel snapshot date.")
        else:
            st.dataframe(pd.DataFrame(data["validation"]), width="stretch", hide_index=True)

else:
    rows = data["rows"]
    ok_cnt = sum(1 for r in rows if r["status"] == "OK")
    miss_cnt = sum(1 for r in rows if r["status"] == "NO_DATA_IN_DB")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Sheet Entries", len(rows))
    c2.metric("Entries with Data", ok_cnt)
    c3.metric("Missing in DB", miss_cnt)
    c4.metric("Excel Interval", data["excel_interval"])

    st.info(f"**Downstream Traceability:** Supplies `{data['downstream']}`.")

    tab1, tab2, tab3 = st.tabs([
        "Tag Registry & Aggregates",
        "Raw Timestamped Readings",
        "Excel vs Python Validation",
    ])

    with tab1:
        df_rows = pd.DataFrame(rows)
        f1, f2 = st.columns([2, 3])
        sel_st = f1.selectbox("Filter Status", ["All"] + sorted(df_rows["status"].unique().tolist()))
        q = f2.text_input("Search unit, parameter, or PHD tag", value="")
        if sel_st != "All":
            df_rows = df_rows[df_rows["status"] == sel_st]
        if q.strip():
            ql = q.strip().lower()
            df_rows = df_rows[
                df_rows["unit_or_equipment"].str.lower().str.contains(ql, na=False)
                | df_rows["parameter"].str.lower().str.contains(ql, na=False)
                | df_rows["phd_tag"].str.lower().str.contains(ql, na=False)
            ]
        st.dataframe(df_rows, width="stretch", hide_index=True)

    with tab2:
        sel_tag = st.selectbox("Select Physical PHD Tag", data["physical_tags"])
        ts_df = get_tag_timeseries(selected_date, sel_tag)
        if ts_df.empty:
            st.warning(f"No `tag_readings` rows for `{sel_tag}` in this 24h window.")
        else:
            fig = px.line(ts_df, x="reading_timestamp", y="tag_value", title=f"{sel_tag} (10-min Readings)")
            fig.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig, width="stretch")
            st.dataframe(ts_df, width="stretch", hide_index=True)

    with tab3:
        if not data["validation"]:
            st.info("Validation is available on the `2026-12-07` Excel snapshot date.")
        else:
            st.dataframe(pd.DataFrame(data["validation"]), width="stretch", hide_index=True)
