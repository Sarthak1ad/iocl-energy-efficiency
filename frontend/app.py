"""IOCL Guwahati Refinery EII & Throughput Reporting Portal — Home."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from backend.services.phd_data_service import get_available_phd_date_bounds
from frontend.components.styles import CUSTOM_CSS

st.set_page_config(
    page_title="IOCL EII & Throughput Portal",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

st.title("IOCL Guwahati Refinery — EII & Throughput Reporting Portal")
st.caption(
    "Tier-based reporting architecture reproducing `Energy and Loss report Master 2026.xlsm` "
    "from MySQL 8.0 (`iocl_energy_portal`) with Python calculations and source traceability."
)

try:
    min_d, max_d = get_available_phd_date_bounds()
    st.success(f"MySQL `iocl_energy_portal` connected | Available PHD Readings: `{min_d}` to `{max_d}`")
except Exception as exc:
    st.error(f"Database connection failed: {exc}")

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown("### Tier 1 — PHD Tag Data Explorer")
    st.write(
        "11 original PHD source worksheets (`Fuel and Flare tags `, `Boilers Tag `, `STGs tag `, "
        "`Furnace tags `, `STEAm TAGS BL`, `Air tags`, `NG Tags`, `vent & damper bypass`, "
        "`FURNACE DRAFT`, `RECOVERABLE CONDENSATE`, `T'puts`) over 07:00–07:00 windows."
    )
with c2:
    st.markdown("### Tier 2 — Intermediate Calculations")
    st.write(
        "8 intermediate worksheets (`Summary `, `Daily Steam Balance`, `Boilers Efficiency `, "
        "`Furnace efficiency `, `Fuel Analysis`, `Flare `, `Hydrogen balance`, `CRS RECOVERY`) "
        "covering all 25 inventoried tables (`T01`–`T25`)."
    )
with c3:
    st.markdown("### Tier 3 & 4 — E&L Reports & Final Reporting")
    st.write(
        "Unified 7-tab module (`Daily E&L Report`, `Daily EII`, `Cumm MBNEII`, `RHQ ENCON DOR`, "
        "`GR ENCON DOR`, `TPS DOR`, `Day Wise T'put, MBN, FL, EII`) with integrated Formula Lineage."
    )

st.info("Select a Tier module from the left sidebar to begin.")
