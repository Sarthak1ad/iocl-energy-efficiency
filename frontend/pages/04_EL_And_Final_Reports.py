"""E&L Reports & Final Reporting — Unified Tier 3 & Tier 4 Module.

Contains ONE unified reporting page with 7 tabs:
1. Daily E&L Report (Tier 3)
2. Daily EII (Tier 4)
3. Cumm MBNEII (Tier 4)
4. RHQ ENCON DOR (Tier 4)
5. GR ENCON DOR (Tier 4)
6. TPS DOR (Tier 4)
7. Day Wise T'put, MBN, FL, EII (Tier 4)

Includes integrated Formula Lineage / Backward & Forward Tracing.
"""

from datetime import date
import os
import sys

import pandas as pd
import streamlit as st

_ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from backend.calculations.tier3_daily_el_service import TIER3_INVENTORY, compute_tier3_daily_el
from backend.calculations.tier4_final_reports_service import compute_all_tier4_reports
from backend.lineage.formula_lineage_service import (
    LINEAGE_NODES,
    build_lineage_figure,
    detect_cycles,
    list_lineage_nodes,
    trace_backward,
    trace_forward,
)
from backend.services.phd_data_service import get_available_phd_date_bounds
from frontend.components.styles import CUSTOM_CSS

st.set_page_config(
    page_title="E&L Reports & Final Reporting | IOCL Portal",
    page_icon="📊",
    layout="wide",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data(ttl=300, show_spinner="Computing Tier 3 & Tier 4 Reports...")
def _cached_reports(report_date: date, manual_grid_mwh: float | None) -> tuple[dict, dict]:
    t3 = compute_tier3_daily_el(report_date, manual_grid_mwh=manual_grid_mwh)
    t4 = compute_all_tier4_reports(report_date, manual_grid_mwh=manual_grid_mwh)
    return t3, t4


def _render_df(rows: list[dict], height: int | None = None) -> None:
    if not rows:
        st.info("No rows available.")
        return
    df = pd.DataFrame(rows)
    for col in df.columns:
        if pd.api.types.is_float_dtype(df[col]):
            df[col] = df[col].round(4)
        elif df[col].dtype == object:
            df[col] = df[col].apply(lambda v: "" if v is None else str(v))
    kwargs: dict = {"width": "stretch", "hide_index": True}
    if height is not None:
        kwargs["height"] = height
    st.dataframe(df, **kwargs)


st.title("E&L Reports & Final Reporting")
st.caption(
    "Unified Tier 3 (`Daily E&L report`) and Tier 4 (`Daily EII`, `Cumm MBNEII`, `RHQ ENCON DOR`, "
    "`GR ENCON DOR`, `TPS DOR`, `Day Wise T'put, MBN, FL, EII`) with integrated Formula Lineage."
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
        key="el_final_report_date",
    )
    manual_grid = st.number_input(
        "132 KV Grid Import (MWh/day, I46)",
        min_value=0.0,
        value=237.4 if selected_date == date(2026, 12, 7) else None,
        placeholder="Manual MWh/day",
        key="el_final_grid_mwh",
    )
    st.markdown("---")
    st.caption(f"**Lineage DAG Cycles:** {len(detect_cycles())} (Clean DAG)")

t3_data, t4_data = _cached_reports(selected_date, manual_grid)

# --- Integrated Formula Lineage & Backward/Forward Tracing ---
with st.expander("Formula Lineage & Backward / Forward Tracing Inspector", expanded=False):
    col_mode, col_node = st.columns([1, 2])
    with col_mode:
        trace_dir = st.radio("Trace Direction", ["Backward (Output -> PHD/Manual)", "Forward (PHD/Cell -> Reports)"], horizontal=False)
    with col_node:
        if trace_dir.startswith("Backward"):
            choices = [n for n in list_lineage_nodes() if LINEAGE_NODES[n]["tier"] in ("Tier 4", "Tier 3", "Tier 2", "Tier 1")]
            default_idx = choices.index("Daily E&L report!E13") if "Daily E&L report!E13" in choices else 0
            sel_node = st.selectbox("Select Report Output / Formula Cell", choices, index=default_idx)
        else:
            choices = list_lineage_nodes()
            default_idx = choices.index("PHD:GWA.01FIC2027N.PV") if "PHD:GWA.01FIC2027N.PV" in choices else 0
            sel_node = st.selectbox("Select PHD Tag / Upstream Cell", choices, index=default_idx)

    if trace_dir.startswith("Backward"):
        res_lin = trace_backward(sel_node, selected_date)
        fig = build_lineage_figure(res_lin["chain"], res_lin["edges"], f"Backward Lineage: {sel_node}")
        st.plotly_chart(fig, width="stretch")
        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown("**Formula Chain (Tier 4 -> Tier 1)**")
            _render_df([{"Depth": n["depth"], "Tier": n["tier"], "Node": n["node_id"], "Label": n["label"], "Formula": n["formula"], "Python Fn": n["python_fn"]} for n in res_lin["chain"]])
        with c_right:
            st.markdown("**Contributing PHD Tags (MySQL `tag_readings`)**")
            _render_df(res_lin["phd_details"])
            if res_lin["manual_inputs"]:
                st.markdown("**Manual Constants (Separated)**")
                _render_df(res_lin["manual_inputs"])
    else:
        res_fwd = trace_forward(sel_node)
        fig = build_lineage_figure(res_fwd["downstream"], res_fwd["edges"], f"Forward Impact: {sel_node}")
        st.plotly_chart(fig, width="stretch")
        _render_df([{"Depth": n["depth"], "Tier": n["tier"], "Node": n["node_id"], "Label": n["label"], "Formula": n["formula"]} for n in res_fwd["downstream"]])

# --- 7 Unified Report Tabs ---
tabs = st.tabs([
    "Daily E&L Report (Tier 3)",
    "Daily EII (Tier 4)",
    "Cumm MBNEII (Tier 4)",
    "RHQ ENCON DOR (Tier 4)",
    "GR ENCON DOR (Tier 4)",
    "TPS DOR (Tier 4)",
    "Day Wise T'put, MBN, FL, EII (Tier 4)",
])

# Tab 1: Daily E&L Report (Tier 3)
with tabs[0]:
    sections = t3_data["sections"]
    for sec_id, rng, title in TIER3_INVENTORY:
        sec = sections[sec_id]
        st.markdown(f"#### {sec_id} — {title} (`Daily E&L report!{rng}`)")
        h = 540 if sec_id == "D3-11" else (340 if sec_id in ("D3-17", "D3-19") else None)
        _render_df(sec["rows"], height=h)

# Tab 2: Daily EII (Tier 4)
with tabs[1]:
    eii = t4_data["Daily EII"]
    st.markdown("#### Daily EII Summary (`Daily EII!G2:H4, G38:G41`)")
    _render_df(eii["summary"])
    st.markdown("#### Process Unit Standard Energy (`Daily EII!B6:AO26`)")
    _render_df(eii["units"], height=520)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Fuel Break-up & Thermal Energy (`Daily EII!E28:H34`)")
        _render_df(eii["fuel"])
    with c2:
        st.markdown("#### Power Generation & Consumption (`Daily EII!J28:M35`)")
        _render_df(eii["power"])

# Tab 3: Cumm MBNEII (Tier 4)
with tabs[2]:
    cm = t4_data["Cumm MBNEII"]
    st.markdown("#### Cumulative MBN / EII / F&L% Summary (`Cumm MBNEII!K3:L12`)")
    _render_df(cm["summary"])
    st.markdown("#### Month-to-Date Daily Log (`Cumm MBNEII!B3:I38`)")
    _render_df(cm["daily_log"])

# Tab 4: RHQ ENCON DOR (Tier 4)
with tabs[3]:
    rhq = t4_data["RHQ ENCON DOR"]
    st.markdown("#### ENCON Parameters (`RHQ ENCON DOR!B18:D22`)")
    _render_df(rhq["encon_kpis"])
    st.markdown("#### Furnace Performance (`RHQ ENCON DOR!B4:O16`)")
    _render_df(rhq["furnace_performance"])
    st.markdown("#### Flare Loss (`RHQ ENCON DOR!B24:F28`)")
    _render_df(rhq["flare_loss"])
    st.markdown("#### Dual-Firing Oil & Gas Consumption (`RHQ ENCON DOR!B30:H43`)")
    _render_df(rhq["dual_firing"])
    st.markdown("#### H2 Balance - GR (`RHQ ENCON DOR!B90:F99`)")
    _render_df(rhq["h2_balance"])
    st.markdown("#### Daily Steam Balance (`RHQ ENCON DOR!B101:H132`)")
    _render_df(rhq["steam_balance"], height=480)
    st.markdown("#### Waste Heat Boilers (`RHQ ENCON DOR!B134:F140`)")
    _render_df(rhq["whb"])
    st.markdown("#### Power Balance (`RHQ ENCON DOR!B142:E148`)")
    _render_df(rhq["power_balance"])

# Tab 5: GR ENCON DOR (Tier 4)
with tabs[4]:
    gr = t4_data["GR ENCON DOR"]
    st.markdown("#### ENCON Parameters (`GR ENCON DOR!B19:D23`)")
    _render_df(gr["encon_kpis"])
    st.markdown("#### Furnace Performance (`GR ENCON DOR!B4:P17`)")
    _render_df(gr["furnace_performance"])
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Fuel Break-up (`GR ENCON DOR!B25:C30`)")
        _render_df(gr["fuel_breakup"])
    with c2:
        st.markdown("#### Power Break (`GR ENCON DOR!B32:E38`)")
        _render_df(gr["power_break"])
    st.markdown("#### Flare Loss (`GR ENCON DOR!B41:D45`)")
    _render_df(gr["flare_loss"])
    st.markdown("#### Dual-Firing Oil & Gas Consumption (`GR ENCON DOR!B47:D63`)")
    _render_df(gr["dual_firing"])
    st.markdown("#### H2 Balance - GR (`GR ENCON DOR!B103:F112`)")
    _render_df(gr["h2_balance"])
    st.markdown("#### Daily Steam Balance (`GR ENCON DOR!B114:H145`)")
    _render_df(gr["steam_balance"], height=480)
    st.markdown("#### Condensate Balance (`GR ENCON DOR!B161:D172`)")
    _render_df(gr["condensate_balance"])
    st.markdown("#### Compressed Air & Instrument Air Balance (`GR ENCON DOR!B178:D199`)")
    _render_df(gr["air_balance"])
    _render_df(gr["instrument_air_balance"])

# Tab 6: TPS DOR (Tier 4)
with tabs[5]:
    tps = t4_data["TPS DOR"]
    st.markdown("#### TPS Boilers (`TPS DOR!B2:J10`)")
    _render_df(tps["boilers"])
    st.markdown("#### TPS STGs & Grid Power (`TPS DOR!B11:L19`)")
    _render_df(tps["power"])

# Tab 7: Day Wise T'put, MBN, FL, EII (Tier 4)
with tabs[6]:
    dw = t4_data["Day Wise T'put, MBN, FL, EII"]
    st.markdown("#### Day Wise Summary (`Day Wise T'put, MBN, FL, EII!B3:J7`)")
    _render_df(dw["rows"])
