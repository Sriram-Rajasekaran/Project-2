"""Planner Event-Aware Scenario Engine using Chronos-2 Known-Future Event Covariates."""

from __future__ import annotations

from datetime import date
from pathlib import Path
import numpy as np
import pandas as pd

from src.backtesting.monthly_chronos_benchmark import EVENT_COLS, MODEL_B_COVARIATES
from src.events.event_registry import build_monthly_event_features
from src.forecasting.chronos2 import get_chronos2_pipeline


SCENARIO_EVENT_TYPES = [
    "Steel Import Tariff",
    "Steel & Industrial Tariff Revision",
    "Geopolitical Energy & Commodity Shock",
    "Pandemic Industrial Disruption",
    "Custom Regulatory / Supply Event",
]

EVENT_TYPE_TO_CATEGORY = {
    "Steel Import Tariff": ("Trade & Policy", 3, True),
    "Steel & Industrial Tariff Revision": ("Trade & Policy", 3, True),
    "Geopolitical Energy & Commodity Shock": ("Commodity & Macroeconomic", 4, False),
    "Pandemic Industrial Disruption": ("Supply-Chain Disruption", 5, False),
    "Custom Regulatory / Supply Event": ("Trade & Policy", 3, True),
}


def validate_scenario_inputs(
    event_type: str,
    magnitude: float,
    announcement_date: date | str,
    effective_date: date | str,
    duration_months: int,
    horizon: int,
) -> tuple[pd.Timestamp, pd.Timestamp]:
    ann_dt = pd.to_datetime(announcement_date)
    eff_dt = pd.to_datetime(effective_date)
    if duration_months < 1 or duration_months > 60:
        raise ValueError("duration_months must be between 1 and 60.")
    if horizon not in {3, 6, 12}:
        raise ValueError("horizon must be 3, 6, or 12 months.")
    if magnitude < 0 or magnitude > 200:
        raise ValueError("magnitude must be between 0 and 200.")
    if eff_dt < ann_dt:
        raise ValueError("effective_date cannot be earlier than announcement_date.")
    return ann_dt, eff_dt


def retrieve_historical_analogues(
    registry_df: pd.DataFrame,
    merged_df: pd.DataFrame,
    event_type: str,
) -> list[dict]:
    """Retrieve verified historical analogues and their observed A32SVS pre/post trajectories."""
    cat, _, _ = EVENT_TYPE_TO_CATEGORY.get(event_type, ("Trade & Policy", 3, True))
    ver = registry_df[registry_df["verification_status"] == "VERIFIED"].copy()
    matched = ver[(ver["event_type"] == event_type) | (ver["category"] == cat)]
    if matched.empty:
        matched = ver.head(2)

    df = merged_df[["date", "A32SVS"]].dropna().copy()
    df["date"] = pd.to_datetime(df["date"])

    analogues = []
    for _, ev in matched.iterrows():
        eff_dt = pd.to_datetime(ev["effective_start_date"]).to_period("M").to_timestamp()
        pre = df[(df["date"] < eff_dt) & (df["date"] >= eff_dt - pd.DateOffset(months=6))]
        post = df[(df["date"] >= eff_dt) & (df["date"] < eff_dt + pd.DateOffset(months=6))]
        pre_mean = round(float(pre["A32SVS"].mean()), 1) if not pre.empty else None
        post_mean = round(float(post["A32SVS"].mean()), 1) if not post.empty else None
        pct_chg = round((post_mean / pre_mean - 1.0) * 100.0, 2) if (pre_mean and post_mean) else None

        analogues.append(
            {
                "event_id": ev["event_id"],
                "event_type": ev["event_type"],
                "announcement_date": ev["announcement_date"],
                "effective_start_date": ev["effective_start_date"],
                "magnitude": f"{ev['magnitude']} ({ev['magnitude_unit']})",
                "pre_6m_a32svs_mean": pre_mean,
                "post_6m_a32svs_mean": post_mean,
                "observed_6m_change_pct": pct_chg,
                "source_url": ev["source_url"],
                "limitations": (
                    "Observed A32SVS change reflects nominal Fabricated Metal Shipments and concurrent macro factors; "
                    "not a direct causal elasticity for Bray valve demand."
                ),
            }
        )
    return analogues


def get_monitoring_recommendations(event_type: str) -> list[dict]:
    """Return monitoring indicators traceable to Gate 3 validated FRED drivers."""
    recs = [
        {"indicator": "Steel Mill Products PPI (WPU1017)", "gate3_status": "GO (r=+0.231)", "trigger": "Watch for >=2% MoM acceleration signaling tariff pass-through to metal input costs."},
        {"indicator": "Fabricated Metal Inventories (A32STI)", "gate3_status": "GO (r=+0.220)", "trigger": "Monitor inventory build ahead of effective_date (stockpiling / anticipation signal)."},
        {"indicator": "Fabricated Metal Unfilled Orders (A32SUO)", "gate3_status": "GO (r=+0.223)", "trigger": "Track backlog expansion/contraction as a 1-3 month demand-pipeline indicator."},
        {"indicator": "Industrial Valve Mfg PPI (PCU3329133291)", "gate3_status": "CONDITIONAL GO", "trigger": "Watch for downstream valve price pass-through following steel/nickel cost moves."},
    ]
    if "Energy" in event_type or "Pandemic" in event_type:
        recs.append({"indicator": "Crude Oil WTI / Brent (DCOILWTICO / DCOILBRENTEU)", "gate3_status": "GO (r=+0.262/+0.238)", "trigger": "Monitor energy-cost spikes affecting petrochemical/midstream project pacing."})
    return recs


def run_planner_event_scenario(
    merged_df: pd.DataFrame,
    registry_df: pd.DataFrame,
    event_type: str,
    magnitude: float,
    announcement_date: date | str,
    effective_date: date | str,
    duration_months: int = 12,
    horizon: int = 6,
    jurisdiction: str = "United States",
    affected_sector: str = "Steel & Fabricated Metal Products (Proxy: A32SVS)",
    context_length: int = 240,
) -> dict:
    """Generate baseline vs event-conditioned Chronos-2 forecasts with P10/P50/P90 comparison."""
    ann_dt, eff_dt = validate_scenario_inputs(event_type, magnitude, announcement_date, effective_date, duration_months, horizon)
    cat, sev, is_tariff = EVENT_TYPE_TO_CATEGORY.get(event_type, ("Trade & Policy", 3, True))

    df = merged_df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["A32SVS"]).sort_values("date").reset_index(drop=True)

    # Forward-fill any trailing NaN in historical covariates strictly from past values
    ctx = df[["date", "A32SVS"] + MODEL_B_COVARIATES].copy()
    for c in MODEL_B_COVARIATES:
        ctx[c] = ctx[c].ffill()
    ctx["item_id"] = "A32SVS"

    last_dt = ctx["date"].max()
    future_dates = pd.date_range(last_dt + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
    full_idx = pd.DatetimeIndex(pd.concat([ctx["date"], pd.Series(future_dates)]).sort_values().unique())

    # 1. Baseline: only verified historical events
    base_ev = build_monthly_event_features(registry_df, full_idx, as_of_origin=None, include_unverified=False)
    df_base = ctx.merge(base_ev[["date"] + EVENT_COLS], on="date", how="left")
    fut_base = pd.DataFrame({"date": future_dates, "item_id": "A32SVS"}).merge(base_ev[["date"] + EVENT_COLS], on="date", how="left")

    # 2. Scenario: append planner's hypothetical future event
    planner_row = {
        "event_id": "SCENARIO-PLANNER",
        "event_date": str(eff_dt.date()),
        "first_known_date": str(ann_dt.date()),
        "announcement_date": str(ann_dt.date()),
        "effective_start_date": str(eff_dt.date()),
        "effective_end_date": str((eff_dt + pd.DateOffset(months=duration_months)).date()),
        "event_type": event_type,
        "category": cat,
        "severity": sev,
        "magnitude": float(magnitude),
        "tariff_rate_pct": float(magnitude) if is_tariff else 0.0,
        "verification_status": "VERIFIED",
    }
    scn_reg = pd.concat([registry_df, pd.DataFrame([planner_row])], ignore_index=True)
    scn_ev = build_monthly_event_features(scn_reg, full_idx, as_of_origin=None, include_unverified=False)
    df_scn = ctx.merge(scn_ev[["date"] + EVENT_COLS], on="date", how="left")
    fut_scn = pd.DataFrame({"date": future_dates, "item_id": "A32SVS"}).merge(scn_ev[["date"] + EVENT_COLS], on="date", how="left")

    pipeline, _ = get_chronos2_pipeline(model_id="amazon/chronos-2", device_pref="auto")
    pred_base = pipeline.predict_df(
        df_base, future_df=fut_base, prediction_length=horizon, quantile_levels=[0.1, 0.5, 0.9],
        id_column="item_id", timestamp_column="date", target="A32SVS", context_length=context_length, batch_size=8,
    )
    pred_scn = pipeline.predict_df(
        df_scn, future_df=fut_scn, prediction_length=horizon, quantile_levels=[0.1, 0.5, 0.9],
        id_column="item_id", timestamp_column="date", target="A32SVS", context_length=context_length, batch_size=8,
    )

    ts_col = "date" if "date" in pred_base.columns else "timestamp"
    p10 = "0.1" if "0.1" in pred_base.columns else 0.1
    p50 = "0.5" if "0.5" in pred_base.columns else 0.5
    p90 = "0.9" if "0.9" in pred_base.columns else 0.9

    comp = pd.DataFrame(
        {
            "date": pd.to_datetime(pred_base[ts_col]),
            "baseline_p10": pred_base[p10].astype(float).values,
            "baseline_p50": pred_base[p50].astype(float).values,
            "baseline_p90": pred_base[p90].astype(float).values,
            "scenario_p10": pred_scn[p10].astype(float).values,
            "scenario_p50": pred_scn[p50].astype(float).values,
            "scenario_p90": pred_scn[p90].astype(float).values,
        }
    )
    comp["diff_p50"] = comp["scenario_p50"] - comp["baseline_p50"]
    comp["diff_p10"] = comp["scenario_p10"] - comp["baseline_p10"]
    comp["diff_p90"] = comp["scenario_p90"] - comp["baseline_p90"]
    comp["baseline_width"] = comp["baseline_p90"] - comp["baseline_p10"]
    comp["scenario_width"] = comp["scenario_p90"] - comp["scenario_p10"]
    comp["width_change"] = comp["scenario_width"] - comp["baseline_width"]

    return {
        "assumptions": {
            "event_type": event_type,
            "magnitude": magnitude,
            "announcement_date": str(ann_dt.date()),
            "effective_date": str(eff_dt.date()),
            "duration_months": duration_months,
            "horizon": horizon,
            "jurisdiction": jurisdiction,
            "affected_sector": affected_sector,
            "caveat": (
                "Conditional Chronos-2 response using known-future event covariates on A32SVS (Fabricated Metal Shipments). "
                "Does NOT assume a fixed elasticity or represent proven causal impact on Bray valve demand."
            ),
        },
        "comparison_df": comp,
        "historical_analogues": retrieve_historical_analogues(registry_df, df, event_type),
        "monitoring_recommendations": get_monitoring_recommendations(event_type),
    }
