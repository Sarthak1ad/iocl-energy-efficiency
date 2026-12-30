"""Tier 2 – Intermediate Calculations Unified Module.

Displays all 8 Tier 2 intermediate calculation worksheets as tabs inside one
unified Streamlit module, reproducing all 25 inventoried tables (T01-T25):
1. Summary  (T01-T05)
2. Daily Steam Balance (T06)
3. Boilers Efficiency  (T07)
4. Furnace efficiency  (T08-T11)
5. Fuel Analysis (T12-T13 + C48:C55 label-only stubs)
6. Flare  (T14-T17)
7. Hydrogen balance (T18-T21)
8. CRS RECOVERY (T22-T25)
"""

from datetime import date
import os
import sys

import pandas as pd
import streamlit as st

_ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from backend.calculations.tier2_intermediate_service import (
    TIER2_INVENTORY,
    TIER2_SHEETS,
    compute_tier2_sheet,
)
from backend.services.phd_data_service import get_available_phd_date_bounds
from frontend.components.styles import CUSTOM_CSS

st.set_page_config(
    page_title="Tier 2 – Intermediate Calculations | IOCL Portal",
    page_icon="⚙️",
    layout="wide",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data(ttl=300, show_spinner="Computing Tier 2 intermediate calculations...")
def _cached_tier2_sheet(sheet_name: str, report_date: date) -> dict:
    return compute_tier2_sheet(sheet_name, report_date)


def _render_df(rows: list[dict], height: int | None = None) -> None:
    if not rows:
        st.info("No rows available for this selection.")
        return
    df = pd.DataFrame(rows)
    # Round float columns to 4 decimals for clean Excel-like display without breaking Arrow types
    for col in df.columns:
        if pd.api.types.is_float_dtype(df[col]):
            df[col] = df[col].round(4)
    kwargs: dict = {"width": "stretch", "hide_index": True}
    if height is not None:
        kwargs["height"] = height
    st.dataframe(df, **kwargs)


def _render_table_header(tbl: dict) -> None:
    st.markdown(f"#### {tbl['table_id']} — {tbl['title']} (`{tbl['sheet']}!{tbl['range']}`)")


# --- Header & Sidebar ---
st.title("Tier 2 – Intermediate Calculations")
st.caption(
    "Unified 8-sheet intermediate calculation engine reproducing all 25 inventoried workbook tables "
    "(T01–T25) over 07:00–07:00 reporting windows."
)

try:
    min_d, max_d = get_available_phd_date_bounds()
except Exception as exc:
    st.error(f"Database connection failed: {exc}")
    st.stop()

default_date = date(2026, 12, 7)
if min_d and max_d and not (min_d <= default_date <= max_d):
    default_date = max_d

with st.sidebar:
    st.header("Reporting Controls")
    selected_date = st.date_input(
        "Reporting Date (07:00–07:00)",
        value=default_date,
        min_value=min_d,
        max_value=max_d,
        key="tier2_report_date",
    )
    st.markdown("---")
    st.caption(
        f"**Inventory:** {len(TIER2_SHEETS)} Sheets / {len(TIER2_INVENTORY)} Tables (`T01`–`T25`)\n\n"
        "Excel snapshot comparison is enabled automatically when `2026-12-07` is selected."
    )

# --- 8 Original Sheet Tabs ---
tab_labels = [s.strip() for s in TIER2_SHEETS]
tabs = st.tabs(tab_labels)

# 1. Summary  (T01-T05)
with tabs[0]:
    data = _cached_tier2_sheet("Summary ", selected_date)
    for tbl in data["tables"]:
        _render_table_header(tbl)
        _render_df(tbl["rows"])

# 2. Daily Steam Balance (T06)
with tabs[1]:
    data = _cached_tier2_sheet("Daily Steam Balance", selected_date)
    tbl = data["tables"][0]
    _render_table_header(tbl)
    _render_df(tbl["rows"], height=680)

# 3. Boilers Efficiency  (T07)
with tabs[2]:
    data = _cached_tier2_sheet("Boilers Efficiency ", selected_date)
    tbl = data["tables"][0]
    _render_table_header(tbl)
    _render_df(tbl["rows"])

# 4. Furnace efficiency  (T08-T11)
with tabs[3]:
    data = _cached_tier2_sheet("Furnace efficiency ", selected_date)
    for tbl in data["tables"]:
        _render_table_header(tbl)
        _render_df(tbl["rows"])

# 5. Fuel Analysis (T12-T13 + C48:C55 stubs)
with tabs[4]:
    data = _cached_tier2_sheet("Fuel Analysis", selected_date)
    t12, t13 = data["tables"]
    _render_table_header(t12)
    _render_df(t12["rows"], height=460)
    _render_table_header(t13)
    _render_df(t13["rows"], height=460)
    st.markdown("##### Fuel Analysis `C48:C55` — Label-Only Stubs (No Formulas/Values in Workbook)")
    _render_df(t13["label_stubs"])

# 6. Flare  (T14-T17)
with tabs[5]:
    data = _cached_tier2_sheet("Flare ", selected_date)
    t14, t15, t16, t17 = data["tables"]
    _render_table_header(t14)
    _render_df(t14["summary"])
    with st.expander("Hourly Flare Flow & MW (24h Window)", expanded=False):
        _render_df(t14["hourly_rows"], height=400)
    _render_table_header(t15)
    _render_df(t15["rows"])
    _render_table_header(t16)
    _render_df(t16["rows"], height=420)
    _render_table_header(t17)
    _render_df(t17["rows"], height=420)

# 7. Hydrogen balance (T18-T21)
with tabs[6]:
    data = _cached_tier2_sheet("Hydrogen balance", selected_date)
    t18, t19, t20, t21 = data["tables"]
    _render_table_header(t18)
    _render_df(t18["summary_rows"], height=480)
    with st.expander("Hourly Hydrogen Tags (24h Window)", expanded=False):
        _render_df(t18["hourly_rows"], height=400)
    _render_table_header(t19)
    _render_df(t19["rows"])
    _render_table_header(t20)
    _render_df(t20["rows"])
    _render_table_header(t21)
    _render_df(t21["rows"])

# 8. CRS RECOVERY (T22-T25)
with tabs[7]:
    data = _cached_tier2_sheet("CRS RECOVERY", selected_date)
    for tbl in data["tables"]:
        _render_table_header(tbl)
        _render_df(tbl["rows"])
