"""Monthly Rolling-Origin Chronos-2 Benchmark (Models A, B, C + Naive, SeasonalNaive, MovingAverage).

Enforces strict point-in-time availability at every forecast origin:
- Target A32SVS: 35-day release lag
- Past covariates (steel, wti, brent, inventories, unfilled_orders): 2-35d release lags
- Known-future event covariates: ONLY verified events with first_known_date <= origin_date
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

from src.evaluation.probabilistic_metrics import compute_probabilistic_metrics, paired_origin_bootstrap
from src.events.event_registry import build_monthly_event_features
from src.forecasting.chronos2 import get_chronos2_pipeline
from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

MODEL_B_COVARIATES = ["steel", "wti", "brent", "inventories", "unfilled_orders"]
EVENT_COLS = ["event_active", "event_severity", "tariff_rate_pct"]


def _simple_baselines(y: np.ndarray, future_dates: pd.DatetimeIndex, in_sample_naive_mae: float, origin_dt: pd.Timestamp, horizon: int) -> list[dict]:
    rows = []
    std_12 = float(np.std(y[-min(len(y), 12) :], ddof=1)) if len(y) > 1 else 0.0
    for step_idx, dt in enumerate(future_dates, start=1):
        spread = 1.2816 * std_12 * np.sqrt(step_idx)
        # 1. Naive
        nv = float(y[-1])
        rows.append({"origin_date": origin_dt, "horizon": horizon, "horizon_step": step_idx, "date": dt, "model_name": "Naive", "p10": max(0.0, nv - spread), "p50": nv, "p90": nv + spread, "in_sample_naive_mae": in_sample_naive_mae})
        # 2. Seasonal Naive (lag 12)
        sn = float(y[-12 + (step_idx - 1) % 12]) if len(y) >= 12 else nv
        rows.append({"origin_date": origin_dt, "horizon": horizon, "horizon_step": step_idx, "date": dt, "model_name": "SeasonalNaive", "p10": max(0.0, sn - spread), "p50": sn, "p90": sn + spread, "in_sample_naive_mae": in_sample_naive_mae})
        # 3. Moving Average (6m)
        ma = float(np.mean(y[-6:]))
        rows.append({"origin_date": origin_dt, "horizon": horizon, "horizon_step": step_idx, "date": dt, "model_name": "MovingAverage6M", "p10": max(0.0, ma - spread), "p50": ma, "p90": ma + spread, "in_sample_naive_mae": in_sample_naive_mae})
    return rows


def run_monthly_chronos_benchmark(
    merged_df: pd.DataFrame,
    meta_df: pd.DataFrame,
    registry_df: pd.DataFrame,
    origins: list[str] | None = None,
    horizons: list[int] | None = None,
    context_length: int = 240,
    model_id: str = "amazon/chronos-2",
    device_pref: str = "auto",
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Run rolling-origin evaluation across Models A, B, C and baselines."""
    df = merged_df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    lag_map = dict(zip(meta_df["col_name"], meta_df["release_lag_days"]))
    target_lag = int(lag_map.get("A32SVS", 35))

    # Chronological origins spanning normal + tariff + COVID + energy + 2024 cycles
    origin_list = [
        pd.Timestamp(o)
        for o in (
            origins
            or [
                "2017-07-01",
                "2018-04-01",
                "2019-04-01",
                "2020-04-01",
                "2021-04-01",
                "2022-04-01",
                "2023-04-01",
                "2024-06-01",
                "2025-04-01",
            ]
        )
    ]
    horizon_list = horizons or [3, 6, 12]
    pipeline, actual_device = get_chronos2_pipeline(model_id=model_id, device_pref=device_pref)

    all_preds: list[dict] = []

    for origin_dt in origin_list:
        # Target available strictly as of origin_dt: month_end + target_lag <= origin_dt
        avail_target = df[df["A32SVS"].notna() & ((df["date"] + pd.offsets.MonthEnd(0) + pd.Timedelta(days=target_lag)) <= origin_dt)].copy()
        if len(avail_target) < 120:
            continue

        last_ctx_dt = avail_target["date"].max()
        y_hist = avail_target["A32SVS"].to_numpy(dtype=float)
        in_sample_naive_mae = float(np.mean(np.abs(np.diff(y_hist))))

        # Build PIT past covariates up to last_ctx_dt (masking any value not yet released at origin_dt)
        ctx_b = avail_target[["date", "A32SVS"] + MODEL_B_COVARIATES].copy()
        for cov in MODEL_B_COVARIATES:
            cov_lag = int(lag_map.get(cov, 35))
            not_released = (ctx_b["date"] + pd.offsets.MonthEnd(0) + pd.Timedelta(days=cov_lag)) > origin_dt
            if not_released.any():
                # Shift-safe: fill un-released last month(s) with last actually released value at origin_dt
                released_vals = ctx_b.loc[~not_released, cov].dropna()
                if not released_vals.empty:
                    ctx_b.loc[not_released, cov] = float(released_vals.iloc[-1])

        ctx_b["item_id"] = "A32SVS"

        for h in horizon_list:
            future_dates = pd.date_range(last_ctx_dt + pd.offsets.MonthBegin(1), periods=h, freq="MS")
            # Skip horizon if actuals don't cover full horizon
            actual_slice = df[(df["date"].isin(future_dates)) & (df["A32SVS"].notna())]
            if len(actual_slice) < h:
                continue

            # Baselines
            all_preds.extend(_simple_baselines(y_hist, future_dates, in_sample_naive_mae, origin_dt, h))

            # Model A: Target-only Chronos-2
            df_a = avail_target[["date", "A32SVS"]].copy()
            df_a["item_id"] = "A32SVS"
            pred_a = pipeline.predict_df(
                df_a,
                prediction_length=h,
                quantile_levels=[0.1, 0.5, 0.9],
                id_column="item_id",
                timestamp_column="date",
                target="A32SVS",
                context_length=context_length,
                batch_size=8,
            )
            all_preds.extend(_extract_chronos_rows(pred_a, "Chronos2_TargetOnly_A", origin_dt, h, in_sample_naive_mae))

            # Model B: Target + Historical Covariates (past-only, future_df=None)
            pred_b = pipeline.predict_df(
                ctx_b,
                prediction_length=h,
                quantile_levels=[0.1, 0.5, 0.9],
                id_column="item_id",
                timestamp_column="date",
                target="A32SVS",
                context_length=context_length,
                batch_size=8,
            )
            all_preds.extend(_extract_chronos_rows(pred_b, "Chronos2_HistCov_B", origin_dt, h, in_sample_naive_mae))

            # Model C: Target + Historical Covariates + Known-Future Verified Events (first_known_date <= origin_dt)
            full_ev_idx = pd.DatetimeIndex(pd.concat([ctx_b["date"], pd.Series(future_dates)]).sort_values().unique())
            ev_feats = build_monthly_event_features(registry_df, full_ev_idx, as_of_origin=origin_dt, include_unverified=False)

            df_c = ctx_b.merge(ev_feats[["date"] + EVENT_COLS], on="date", how="left")
            fut_c = pd.DataFrame({"date": future_dates, "item_id": "A32SVS"}).merge(
                ev_feats[["date"] + EVENT_COLS], on="date", how="left"
            )
            pred_c = pipeline.predict_df(
                df_c,
                future_df=fut_c,
                prediction_length=h,
                quantile_levels=[0.1, 0.5, 0.9],
                id_column="item_id",
                timestamp_column="date",
                target="A32SVS",
                context_length=context_length,
                batch_size=8,
            )
            all_preds.extend(_extract_chronos_rows(pred_c, "Chronos2_EventAware_C", origin_dt, h, in_sample_naive_mae))

    preds_df = pd.DataFrame(all_preds)
    actuals_df = df[["date", "A32SVS"]].rename(columns={"A32SVS": "actual"})
    eval_df = preds_df.merge(actuals_df, on="date", how="inner")

    lb_rows = []
    for (h, m_name), grp in eval_df.groupby(["horizon", "model_name"]):
        m = compute_probabilistic_metrics(grp)
        m["horizon"] = int(h)
        m["model_name"] = m_name
        m["n_origins"] = int(grp["origin_date"].nunique())
        m["n_obs"] = len(grp)
        lb_rows.append(m)
    leaderboard = pd.DataFrame(lb_rows).sort_values(["horizon", "wql", "mae"]).reset_index(drop=True)

    meta = {
        "model_id": model_id,
        "device": actual_device,
        "context_length": context_length,
        "horizons": horizon_list,
        "origins": [str(o.date()) for o in origin_list],
        "model_b_past_covariates": MODEL_B_COVARIATES,
        "model_c_known_future_covariates": EVENT_COLS,
        "paired_b_vs_a": paired_origin_bootstrap(eval_df, "Chronos2_TargetOnly_A", "Chronos2_HistCov_B"),
        "paired_c_vs_b": paired_origin_bootstrap(eval_df, "Chronos2_HistCov_B", "Chronos2_EventAware_C"),
        "paired_c_vs_a": paired_origin_bootstrap(eval_df, "Chronos2_TargetOnly_A", "Chronos2_EventAware_C"),
    }
    return eval_df, leaderboard, meta


def _extract_chronos_rows(pred_df: pd.DataFrame, model_name: str, origin_dt: pd.Timestamp, horizon: int, in_sample_naive_mae: float) -> list[dict]:
    ts_col = "date" if "date" in pred_df.columns else "timestamp"
    p50_col = "0.5" if "0.5" in pred_df.columns else (0.5 if 0.5 in pred_df.columns else "predictions")
    p10_col = "0.1" if "0.1" in pred_df.columns else (0.1 if 0.1 in pred_df.columns else p50_col)
    p90_col = "0.9" if "0.9" in pred_df.columns else (0.9 if 0.9 in pred_df.columns else p50_col)

    rows = []
    for step_idx, (_, r) in enumerate(pred_df.sort_values(ts_col).iterrows(), start=1):
        rows.append(
            {
                "origin_date": origin_dt,
                "horizon": horizon,
                "horizon_step": step_idx,
                "date": pd.to_datetime(r[ts_col]),
                "model_name": model_name,
                "p10": max(0.0, float(r[p10_col])),
                "p50": max(0.0, float(r[p50_col])),
                "p90": max(0.0, float(r[p90_col])),
                "in_sample_naive_mae": in_sample_naive_mae,
            }
        )
    return rows
