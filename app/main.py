"""Event-Aware Demand Forecasting with Chronos-2 — Standalone Streamlit MVP."""

from __future__ import annotations

from pathlib import Path
import sys
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.pages_impl.mvp_pages import (
    render_mvp_event_timeline,
    render_mvp_executive_overview,
    render_mvp_forecast_explainability,
    render_mvp_scenario_lab,
)
from app.styles.theme import apply_enterprise_theme

st.set_page_config(
    page_title="Event-Aware Demand Forecasting (Chronos-2)",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_enterprise_theme()

PAGES = [
    "1. Executive Overview",
    "2. Event Timeline",
    "3. Scenario Lab",
    "4. Forecast Explainability",
]

with st.sidebar:
    st.title("EVENT-AWARE CHRONOS-2")
    st.caption("Industrial Demand Intelligence MVP (Proxy: A32SVS)")
    st.divider()
    selected_page = st.radio("Navigation", PAGES, label_visibility="collapsed")
    st.divider()
    st.caption("Target: U.S. Census M3 A32SVS (Nominal USD M) — Industrial activity proxy, not Bray valve sales.")

if selected_page == PAGES[0]:
    render_mvp_executive_overview()
elif selected_page == PAGES[1]:
    render_mvp_event_timeline()
elif selected_page == PAGES[2]:
    render_mvp_scenario_lab()
elif selected_page == PAGES[3]:
    render_mvp_forecast_explainability()
