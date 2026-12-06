"""Event-Aware Chronos-2 MVP — Four Focused Planner Pages."""

from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from app.styles.theme import ACCENT_BLUE, ACCENT_ORANGE, ACCENT_TEAL, SLATE_MUTED, render_page_banner, style_plotly
from src.scenario_engine.event_scenario import SCENARIO_EVENT_TYPES, run_planner_event_scenario

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


@st.cache_data(ttl=300)
def _load_mvp_data():
    merged = pd.read_parquet(PROJECT_ROOT / "data/processed/merged_monthly_dataset.parquet")
    merged["date"] = pd.to_datetime(merged["date"])
    reg = pd.read_csv(PROJECT_ROOT / "events/event_registry.csv")
    lag_df = pd.read_parquet(PROJECT_ROOT / "data/processed/covariate_lag_analysis.parquet")
    lb_p = PROJECT_ROOT / "data/forecasts/event_aware_model_leaderboard.parquet"
    lb = pd.read_parquet(lb_p) if lb_p.exists() else pd.DataFrame()
    meta_p = PROJECT_ROOT / "data/forecasts/event_aware_experiment_metadata.json"
    exp_meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    return merged, reg, lag_df, lb, exp_meta


def render_mvp_executive_overview() -> None:
    render_page_banner(
        "MVP Executive Overview — Event-Aware Chronos-2",
        "Monthly Fabricated Metal Shipments Proxy (A32SVS) — Baseline vs Event-Conditioned Uncertainty",
    )
    merged, reg, _, lb, exp_meta = _load_mvp_data()
    latest_dt = merged["date"].max().strftime("%Y-%m-%d")

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Target Proxy", "A32SVS (Nominal USD M)")
    c2.metric("Data Freshness", latest_dt)
    c3.metric("Model Checkpoint", str(exp_meta.get("model_id", "amazon/chronos-2")))
    c4.metric("Verified Events", f"{int((reg['verification_status']=='VERIFIED').sum())}")
    if not lb.empty:
        h6_b = lb[(lb["horizon"] == 6) & (lb["model_name"] == "Chronos2_HistCov_B")]
        h6_c = lb[(lb["horizon"] == 6) & (lb["model_name"] == "Chronos2_EventAware_C")]
        cov_txt = f"{float(h6_c['coverage_80'].iloc[0])*100:.1f}%" if not h6_c.empty else "N/A"
        c5.metric("6M 80% Interval Coverage (Model C)", cov_txt)

    st.info(
        "**Important Scope & Calibration Note:** `A32SVS` is nominal U.S. Census M3 Fabricated Metal Shipments—NOT Bray valve sales. "
        "Interval reliability is reported via empirical 80% coverage across 9 rolling origins, not uncalibrated confidence scores."
    )

    scn_state = st.session_state.get("mvp_latest_scenario")
    if scn_state is not None:
        comp = scn_state["comparison_df"]
        assump = scn_state["assumptions"]
        st.subheader(f"Active Scenario: {assump['event_type']} ({assump['magnitude']}%, Effective {assump['effective_date']})")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=comp["date"], y=comp["baseline_p50"], name="Baseline P50", line=dict(color=ACCENT_BLUE, width=2.5)))
        fig.add_trace(go.Scatter(x=comp["date"], y=comp["scenario_p50"], name="Scenario P50", line=dict(color=ACCENT_ORANGE, width=2.5, dash="dash")))
        fig.add_trace(
            go.Scatter(
                x=pd.concat([comp["date"], comp["date"][::-1]]),
                y=pd.concat([comp["scenario_p90"], comp["scenario_p10"][::-1]]),
                fill="toself", fillcolor="rgba(245, 158, 11, 0.16)", line=dict(color="rgba(0,0,0,0)"), name="Scenario P10-P90",
            )
        )
        st.plotly_chart(style_plotly(fig), use_container_width=True, alt="Baseline vs active scenario P10/P50/P90")
    elif not lb.empty:
        st.subheader("Chronos-2 Rolling-Origin Benchmark Summary")
        st.dataframe(lb[["horizon", "model_name", "wql", "mase", "mae", "coverage_80", "pct_bias"]], use_container_width=True, hide_index=True, alt="Chronos-2 benchmark leaderboard")


def render_mvp_event_timeline() -> None:
    render_page_banner(
        "MVP Event Timeline",
        "Verified Historical Events (Announcement vs Effective Dates) & Planner Hypothetical Events",
    )
    _, reg, _, _, _ = _load_mvp_data()
    st.subheader("Verified & Audited Historical Events (`events/event_registry.csv`)")
    st.dataframe(reg, use_container_width=True, hide_index=True, alt="Historical event registry with verification status")

    scn_state = st.session_state.get("mvp_latest_scenario")
    if scn_state is not None:
        st.subheader("Hypothetical Future Planner Event (Active Session)")
        st.json(scn_state["assumptions"])


def render_mvp_scenario_lab() -> None:
    render_page_banner(
        "MVP Scenario Lab — Event-Conditioned Chronos-2",
        "Enter a Known or Hypothetical Future Event to Compare Baseline vs Conditioned P10/P50/P90 Ranges",
    )
    merged, reg, _, _, _ = _load_mvp_data()

    c1, c2, c3, c4 = st.columns(4)
    ev_type = c1.selectbox("Event Type", SCENARIO_EVENT_TYPES)
    mag = c2.number_input("Tariff / Magnitude (%)", min_value=0.0, max_value=200.0, value=15.0, step=1.0)
    ann_dt = c3.date_input("Announcement Date", value=date(2026, 12, 1))
    eff_dt = c4.date_input("Effective Date", value=date(2027, 1, 1))

    c5, c6, c7, c8 = st.columns(4)
    dur = c5.slider("Duration (Months)", 1, 36, 12)
    horizon = c6.selectbox("Forecast Horizon (Months)", [3, 6, 12], index=1)
    jurisdiction = c7.text_input("Jurisdiction", "United States")
    sector = c8.text_input("Affected Sector", "Steel & Fabricated Metal Products (Proxy: A32SVS)")

    if st.button("Run Event-Conditioned Chronos-2 Scenario", type="primary"):
        res = run_planner_event_scenario(
            merged_df=merged, registry_df=reg, event_type=ev_type, magnitude=float(mag),
            announcement_date=ann_dt, effective_date=eff_dt, duration_months=int(dur),
            horizon=int(horizon), jurisdiction=jurisdiction, affected_sector=sector,
        )
        st.session_state["mvp_latest_scenario"] = res

    res = st.session_state.get("mvp_latest_scenario")
    if res is not None:
        comp = res["comparison_df"]
        m1, m2, m3 = st.columns(3)
        m1.metric("Mean Baseline P50", f"{comp['baseline_p50'].mean():,.1f}")
        m2.metric("Mean Scenario P50", f"{comp['scenario_p50'].mean():,.1f}", delta=f"{comp['diff_p50'].mean():+,.1f}")
        m3.metric("Mean Interval Width Change", f"{comp['width_change'].mean():+,.1f}")

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=comp["date"], y=comp["baseline_p50"], name="Baseline P50", line=dict(color=ACCENT_BLUE, width=2.5)))
        fig.add_trace(go.Scatter(x=comp["date"], y=comp["scenario_p50"], name="Scenario P50", line=dict(color=ACCENT_ORANGE, width=2.5, dash="dash")))
        st.plotly_chart(style_plotly(fig), use_container_width=True, alt="Scenario Lab P50 comparison")
        st.dataframe(comp, use_container_width=True, hide_index=True, alt="Scenario P10/P50/P90 comparison table")
        st.subheader("Historical Analogues")
        st.dataframe(pd.DataFrame(res["historical_analogues"]), use_container_width=True, hide_index=True, alt="Historical event analogues")
        st.subheader("Monitoring Recommendations")
        st.dataframe(pd.DataFrame(res["monitoring_recommendations"]), use_container_width=True, hide_index=True, alt="Monitoring indicators")
        st.caption(res["assumptions"]["caveat"])


def render_mvp_forecast_explainability() -> None:
    render_page_banner(
        "MVP Forecast Explainability & Signal Validation",
        "Past-Only Industrial Covariates vs Known-Future Event Inputs (Correlations ≠ Causal Impact)",
    )
    merged, reg, lag_df, lb, _ = _load_mvp_data()

    col_sel = st.selectbox("Inspect Historical Covariate vs A32SVS", ["steel", "nickel", "wti", "brent", "inventories", "unfilled_orders", "valve_ppi"])
    fig = px.line(merged, x="date", y=["A32SVS", col_sel], title=f"Historical Trajectory: A32SVS vs {col_sel}")
    for _, ev in reg[reg["verification_status"] == "VERIFIED"].iterrows():
        fig.add_vline(x=pd.to_datetime(ev["effective_start_date"]), line_dash="dot", line_color="#EF4444")
    st.plotly_chart(style_plotly(fig), use_container_width=True, alt=f"A32SVS vs {col_sel} historical trajectory")

    st.subheader("Gate 3 Lead/Lag Log-Change Evidence (`driver_leads_target_months`)")
    st.dataframe(lag_df[lag_df["driver"] == col_sel], use_container_width=True, hide_index=True, alt="Covariate lag evidence")
    if not lb.empty:
        st.subheader("Chronos-2 Ablation Leaderboard (Models A, B, C vs Baselines)")
        st.dataframe(lb, use_container_width=True, hide_index=True, alt="Chronos-2 ablation leaderboard")
