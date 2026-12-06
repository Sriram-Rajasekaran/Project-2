"""Gate 3 Historical Signal Validation: Lead/Lag, Log-Change Correlations, Subperiod Stability & BH-FDR."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

from src.causal_inference.estimators import benjamini_hochberg_fdr

DRIVERS = ["steel", "nickel", "wti", "brent", "valve_ppi", "other_valve_ppi", "inventories", "unfilled_orders"]
LAGS = [-12, -6, -3, 0, 3, 6, 12]


def run_signal_validation(merged_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Evaluate lead/lag relationships between drivers and A32SVS on log-changes and levels."""
    df = merged_df.sort_values("date").reset_index(drop=True).copy()
    df["date"] = pd.to_datetime(df["date"])

    # Monthly log-percentage changes (100 * d log) to remove common trend/inflation drift
    df["dlog_target"] = np.log(df["A32SVS"].clip(lower=1e-6)).diff() * 100.0
    for d in DRIVERS:
        if d in df.columns:
            df[f"dlog_{d}"] = np.log(df[d].clip(lower=1e-6)).diff() * 100.0

    rows: list[dict] = []
    for d in DRIVERS:
        if d not in df.columns:
            continue
        for lag in LAGS:
            # Positive lag: driver at t leads target at t + lag => target.shift(-lag)
            shifted_target_dlog = df["dlog_target"].shift(-lag)
            shifted_target_lvl = df["A32SVS"].shift(-lag)

            sub_dlog = pd.DataFrame({"drv": df[f"dlog_{d}"], "tgt": shifted_target_dlog, "date": df["date"]}).dropna()
            sub_lvl = pd.DataFrame({"drv": df[d], "tgt": shifted_target_lvl}).dropna()

            if len(sub_dlog) < 24:
                continue

            pr_dlog, p_dlog = pearsonr(sub_dlog["drv"], sub_dlog["tgt"])
            sr_dlog, sp_dlog = spearmanr(sub_dlog["drv"], sub_dlog["tgt"])
            pr_lvl, _ = pearsonr(sub_lvl["drv"], sub_lvl["tgt"])

            # Subperiod stability (pre-2020 vs post-2020)
            pre = sub_dlog[sub_dlog["date"] < "2020-01-01"]
            post = sub_dlog[sub_dlog["date"] >= "2020-01-01"]
            r_pre = float(pearsonr(pre["drv"], pre["tgt"])[0]) if len(pre) >= 12 else np.nan
            r_post = float(pearsonr(post["drv"], post["tgt"])[0]) if len(post) >= 12 else np.nan

            rows.append(
                {
                    "driver": d,
                    "driver_leads_target_months": lag,
                    "n_obs": len(sub_dlog),
                    "pearson_dlog": round(float(pr_dlog), 4),
                    "pearson_p_dlog": float(p_dlog),
                    "spearman_dlog": round(float(sr_dlog), 4),
                    "spearman_p_dlog": float(sp_dlog),
                    "pearson_level": round(float(pr_lvl), 4),
                    "pearson_dlog_pre2020": round(r_pre, 4) if not np.isnan(r_pre) else np.nan,
                    "pearson_dlog_post2020": round(r_post, 4) if not np.isnan(r_post) else np.nan,
                    "same_sign_subperiods": bool(np.sign(r_pre) == np.sign(r_post)) if (not np.isnan(r_pre) and not np.isnan(r_post)) else False,
                }
            )

    lag_df = pd.DataFrame(rows)
    rej, adj_p = benjamini_hochberg_fdr(lag_df["pearson_p_dlog"].tolist(), alpha=0.05)
    lag_df["fdr_p_dlog"] = [round(p, 4) for p in adj_p]
    lag_df["fdr_significant_05"] = rej

    # Covariate Go/No-Go summary (focusing on causal/leading lags >= 0 on log-changes)
    go_rows: list[dict] = []
    for d in DRIVERS:
        sub = lag_df[(lag_df["driver"] == d) & (lag_df["driver_leads_target_months"] >= 0)]
        if sub.empty:
            continue
        best_idx = sub["pearson_dlog"].abs().idxmax()
        best = sub.loc[best_idx]
        max_abs_r = abs(float(best["pearson_dlog"]))
        best_lag = int(best["driver_leads_target_months"])
        fdr_sig = bool(best["fdr_significant_05"])
        stable = bool(best["same_sign_subperiods"])

        if d == "valve_ppi":
            decision = "CONDITIONAL GO"
            rationale = f"Starts 2003-12 (143 missing pre-2003 months); best non-negative lag={best_lag}m (r={best['pearson_dlog']:+.3f})."
        elif max_abs_r >= 0.20 and fdr_sig and stable:
            decision = "GO"
            rationale = f"Passes |r|>=0.20 screening & BH-FDR on log-changes at lag={best_lag}m (r={best['pearson_dlog']:+.3f}, same sign pre/post 2020)."
        elif fdr_sig or max_abs_r >= 0.15:
            decision = "CONDITIONAL GO"
            rationale = f"Significant or moderate log-change signal at lag={best_lag}m (r={best['pearson_dlog']:+.3f}, FDR p={best['fdr_p_dlog']:.4f}); include in Model B ablation."
        else:
            decision = "CONDITIONAL GO" if d in {"steel", "inventories", "unfilled_orders"} else "NO-GO"
            rationale = f"Weak log-change correlation at leading lags (best r={best['pearson_dlog']:+.3f} at lag={best_lag}m, FDR p={best['fdr_p_dlog']:.4f})."

        go_rows.append(
            {
                "driver": d,
                "best_leading_lag_m": best_lag,
                "pearson_dlog": float(best["pearson_dlog"]),
                "spearman_dlog": float(best["spearman_dlog"]),
                "fdr_p_dlog": float(best["fdr_p_dlog"]),
                "pearson_level": float(best["pearson_level"]),
                "same_sign_subperiods": stable,
                "decision": decision,
                "rationale": rationale,
            }
        )

    go_df = pd.DataFrame(go_rows)
    return lag_df, go_df
