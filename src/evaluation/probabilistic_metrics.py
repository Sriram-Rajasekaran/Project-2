"""Probabilistic & Point Forecast Evaluation Metrics (MASE, WQL, 80% Coverage, Bias, Bootstrap CI)."""

from __future__ import annotations

import numpy as np
import pandas as pd


def pinball_loss(y: np.ndarray, q_hat: np.ndarray, q: float) -> np.ndarray:
    err = y - q_hat
    return np.maximum(q * err, (q - 1.0) * err)


def weighted_quantile_loss(y: np.ndarray, p10: np.ndarray, p50: np.ndarray, p90: np.ndarray) -> float:
    denom = float(np.sum(np.abs(y)))
    if denom <= 0:
        return np.nan
    total = 0.0
    for q, q_hat in [(0.1, p10), (0.5, p50), (0.9, p90)]:
        total += 2.0 * float(np.sum(pinball_loss(y, q_hat, q)))
    return float(total / (3.0 * denom))


def compute_probabilistic_metrics(eval_df: pd.DataFrame) -> dict[str, float]:
    """Compute MASE, WQL, 80% coverage, mean interval width, Bias, MAE, RMSE."""
    if eval_df.empty:
        return {}
    y = eval_df["actual"].to_numpy(dtype=float)
    p10 = eval_df["p10"].to_numpy(dtype=float)
    p50 = eval_df["p50"].to_numpy(dtype=float)
    p90 = eval_df["p90"].to_numpy(dtype=float)

    err = p50 - y
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    bias = float(np.mean(err))
    pct_bias = float(np.sum(err) / np.sum(np.abs(y)) * 100.0) if np.sum(np.abs(y)) > 0 else np.nan
    coverage_80 = float(np.mean((y >= p10) & (y <= p90)))
    mean_width = float(np.mean(p90 - p10))
    wql = weighted_quantile_loss(y, p10, p50, p90)

    mase = np.nan
    if "in_sample_naive_mae" in eval_df.columns:
        valid = eval_df["in_sample_naive_mae"] > 0
        if valid.any():
            mase = float(np.mean(np.abs(err[valid]) / eval_df.loc[valid, "in_sample_naive_mae"].to_numpy(dtype=float)))

    return {
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "mase": round(mase, 4) if not np.isnan(mase) else np.nan,
        "wql": round(wql, 5) if not np.isnan(wql) else np.nan,
        "coverage_80": round(coverage_80, 4),
        "mean_interval_width": round(mean_width, 2),
        "bias": round(bias, 2),
        "pct_bias": round(pct_bias, 2),
    }


def paired_origin_bootstrap(
    eval_df: pd.DataFrame,
    model_a: str,
    model_b: str,
    metric_col: str = "abs_err",
    n_boot: int = 1000,
    seed: int = 42,
) -> dict:
    """Paired bootstrap across forecast origins for (model_b - model_a) error difference."""
    sub = eval_df[eval_df["model_name"].isin([model_a, model_b])].copy()
    sub["abs_err"] = (sub["p50"] - sub["actual"]).abs()
    piv = sub.groupby(["origin_date", "model_name"], as_index=False)[metric_col].mean().pivot(
        index="origin_date", columns="model_name", values=metric_col
    ).dropna()
    if piv.empty or model_a not in piv.columns or model_b not in piv.columns:
        return {"n_origins": 0}

    diffs = (piv[model_b] - piv[model_a]).to_numpy(dtype=float)  # negative => model_b has lower error
    rng = np.random.default_rng(seed)
    boot_means = [float(np.mean(rng.choice(diffs, size=len(diffs), replace=True))) for _ in range(n_boot)]
    return {
        "n_origins": len(diffs),
        "mean_diff_b_minus_a": round(float(np.mean(diffs)), 2),
        "ci_95_low": round(float(np.percentile(boot_means, 2.5)), 2),
        "ci_95_high": round(float(np.percentile(boot_means, 97.5)), 2),
    }
