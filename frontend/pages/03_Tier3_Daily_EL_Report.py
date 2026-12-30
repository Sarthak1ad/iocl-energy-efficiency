"""Tier 3 – Daily E&L Report Unified Module.

Displays all 20 inventoried sections (D3-01 to D3-20) of 'Daily E&L report',
consuming verified Tier 1 and Tier 2 outputs without circular dependencies.
"""

from datetime import date
import os
import sys

import pandas as pd
import streamlit as st

_ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from backend.calculations.tier3_daily_el_service import (
    TIER3_INVENTORY,
    compute_tier3_daily_el,
)
from backend.services.phd_data_service import get_available_phd_date_bounds
from frontend.components.styles import CUSTOM_CSS

st.set_page_config(
    page_title="Tier 3 – Daily E&L Report | IOCL Portal",
    page_icon="📊",
    layout="wide",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data(ttl=300, show_spinner="Computing Tier 3 Daily E&L Report...")
def _cached_tier3(report_date: date, manual_grid_mwh: float | None) -> dict:
    return compute_tier3_daily_el(report_date, manual_grid_mwh=manual_grid_mwh)


def _render_df(rows: list[dict], height: int | None = None) -> None:
    if not rows:
        st.info("No rows available.")
        return
    df = pd.DataFrame(rows)
    for col in df.columns:
        if pd.api.types.is_float_dtype(df[col]):
            df[col] = df[col].round(4)
        elif df[col].dtype == object:
            # Avoid Arrow mixed-type errors (e.g., D3-12 Slop '17 & 18' alongside floats)
            df[col] = df[col].apply(lambda v: "" if v is None else str(v))
    kwargs: dict = {"width": "stretch", "hide_index": True}
    if height is not None:
        kwargs["height"] = height
    st.dataframe(df, **kwargs)


st.title("Tier 3 – Daily E&L Report")
st.caption(
    "Complete 20-section Daily Energy & Loss Report (`D3-01`–`D3-20`) consuming verified Tier 1 "
    "and Tier 2 outputs over 07:00–07:00 reporting windows."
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
        key="tier3_report_date",
    )
    manual_grid = st.number_input(
        "132 KV Grid Import (MWh/day, I46)",
        min_value=0.0,
        value=237.4 if selected_date == date(2026, 12, 7) else None,
        placeholder="Manual MWh/day",
        key="tier3_grid_mwh",
    )
    st.markdown("---")
    st.caption(f"**Inventory:** {len(TIER3_INVENTORY)} Sections (`D3-01`–`D3-20`)")

report = _cached_tier3(selected_date, manual_grid)
sections = report["sections"]

for sec_id, rng, title in TIER3_INVENTORY:
    sec = sections[sec_id]
    st.markdown(f"#### {sec_id} — {title} (`Daily E&L report!{rng}`)")
    h = 560 if sec_id == "D3-11" else (360 if sec_id in ("D3-17", "D3-19") else None)
    _render_df(sec["rows"], height=h)
