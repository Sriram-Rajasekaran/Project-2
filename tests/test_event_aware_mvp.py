"""Automated Tests for Event-Aware Demand Forecasting with Chronos-2 MVP."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.evaluation.probabilistic_metrics import compute_probabilistic_metrics, weighted_quantile_loss
from src.events.event_registry import build_monthly_event_features
from src.scenario_engine.event_scenario import (
    retrieve_historical_analogues,
    run_planner_event_scenario,
    validate_scenario_inputs,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_monthly_dataset_frequency_alignment_and_no_duplicates():
    merged = pd.read_parquet(PROJECT_ROOT / "data/processed/merged_monthly_dataset.parquet")
    dates = pd.to_datetime(merged["date"])
    assert dates.is_monotonic_increasing
    assert dates.duplicated().sum() == 0
    assert (dates.dt.day == 1).all()
    assert merged["A32SVS"].isna().sum() == 0
    # PCU3329133291 starts 2003-12-01, so pre-2003-12 missingness must be preserved (not fabricated)
    assert merged.loc[dates < "2003-12-01", "valve_ppi"].isna().all()


def test_point_in_time_event_registry_and_unverified_exclusion():
    reg = pd.read_csv(PROJECT_ROOT / "events/event_registry.csv")
    assert (reg["verification_status"] == "UNVERIFIED").sum() >= 1

    idx = pd.date_range("2018-01-01", "2025-12-01", freq="MS")
    # As of 2018-02-01, Section 232 (first_known_date=2018-03-08) must NOT be visible
    feats_before = build_monthly_event_features(reg, idx, as_of_origin=pd.Timestamp("2018-02-01"), include_unverified=False)
    assert feats_before["event_active"].sum() == 0

    # As of 2018-03-10, Section 232 IS known, while 2021-LOGISTICS (UNVERIFIED) must remain excluded
    feats_after = build_monthly_event_features(reg, idx, as_of_origin=pd.Timestamp("2021-09-01"), include_unverified=False)
    assert feats_after.loc[feats_after["date"] == "2018-04-01", "tariff_rate_pct"].iloc[0] == 25.0
    assert feats_after.loc[feats_after["date"] == "2021-08-01", "event_active"].iloc[0] == 0


def test_probabilistic_metrics_wql_coverage_and_mase():
    eval_df = pd.DataFrame(
        {
            "actual": [100.0, 200.0, 300.0, 400.0],
            "p10": [90.0, 180.0, 270.0, 360.0],
            "p50": [100.0, 200.0, 300.0, 400.0],
            "p90": [110.0, 220.0, 330.0, 440.0],
            "in_sample_naive_mae": [10.0, 10.0, 10.0, 10.0],
        }
    )
    m = compute_probabilistic_metrics(eval_df)
    assert m["mae"] == 0.0
    assert m["mase"] == 0.0
    assert m["coverage_80"] == 1.0
    assert weighted_quantile_loss(eval_df["actual"].values, eval_df["p10"].values, eval_df["p50"].values, eval_df["p90"].values) > 0.0


def test_scenario_input_validation_analogues_and_chronos2_response():
    with pytest.raises(ValueError):
        validate_scenario_inputs("Steel Import Tariff", 15.0, "2027-02-01", "2027-01-01", 12, 6)  # effective < announcement

    merged = pd.read_parquet(PROJECT_ROOT / "data/processed/merged_monthly_dataset.parquet")
    reg = pd.read_csv(PROJECT_ROOT / "events/event_registry.csv")
    analogues = retrieve_historical_analogues(reg, merged, "Steel Import Tariff")
    assert len(analogues) >= 1
    assert "observed_6m_change_pct" in analogues[0]

    res = run_planner_event_scenario(
        merged, reg, "Steel Import Tariff", 15.0, "2026-12-01", "2027-01-01", duration_months=12, horizon=3
    )
    comp = res["comparison_df"]
    assert len(comp) == 3
    assert (comp["baseline_p10"] <= comp["baseline_p50"]).all()
    assert (comp["baseline_p50"] <= comp["baseline_p90"]).all()
    assert (comp["scenario_p10"] <= comp["scenario_p50"]).all()
    assert (comp["scenario_p50"] <= comp["scenario_p90"]).all()


def test_mvp_benchmark_artifacts_and_dashboard_module_importable():
    lb = pd.read_parquet(PROJECT_ROOT / "data/forecasts/event_aware_model_leaderboard.parquet")
    assert set(["Chronos2_TargetOnly_A", "Chronos2_HistCov_B", "Chronos2_EventAware_C"]).issubset(set(lb["model_name"]))
    meta = json.loads((PROJECT_ROOT / "data/forecasts/event_aware_experiment_metadata.json").read_text(encoding="utf-8"))
    assert meta["model_id"] == "amazon/chronos-2"

    import app.pages_impl.mvp_pages as mvp
    assert callable(mvp.render_mvp_executive_overview)
    assert callable(mvp.render_mvp_event_timeline)
    assert callable(mvp.render_mvp_scenario_lab)
    assert callable(mvp.render_mvp_forecast_explainability)
