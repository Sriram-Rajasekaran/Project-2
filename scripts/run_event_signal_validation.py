"""Run Gate 3 Historical Signal Validation & produce Go/No-Go reports."""

from __future__ import annotations

from pathlib import Path
import sys
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_quality.signal_validation import run_signal_validation


def main() -> None:
    merged = pd.read_parquet(PROJECT_ROOT / "data/processed/merged_monthly_dataset.parquet")
    lag_df, go_df = run_signal_validation(merged)
    lag_df.to_parquet(PROJECT_ROOT / "data/processed/covariate_lag_analysis.parquet", index=False)

    sig_lines = [
        "# Historical Signal Validation Report (Target: A32SVS)",
        "",
        "> **Methodology Note:** Raw level correlations (`pearson_level` ~0.8–0.9) are heavily inflated by common nominal-dollar trends and inflation. Decisions below are based on **monthly log-percentage changes** (`100 * d log`), subperiod stability (pre- vs post-2020), and **Benjamini-Hochberg FDR** correction.",
        "",
        "## Best Leading / Contemporaneous Lag per Driver (Log-Changes)",
        "",
        go_df[["driver", "best_leading_lag_m", "pearson_dlog", "spearman_dlog", "fdr_p_dlog", "pearson_level", "same_sign_subperiods", "decision"]].to_markdown(index=False),
        "",
        "## Full Lead/Lag Matrix (Lags -12 to +12)",
        "",
        lag_df[["driver", "driver_leads_target_months", "n_obs", "pearson_dlog", "spearman_dlog", "fdr_p_dlog", "fdr_significant_05"]].to_markdown(index=False),
    ]
    (PROJECT_ROOT / "reports/historical_signal_validation.md").write_text("\n".join(sig_lines), encoding="utf-8")

    go_lines = [
        "# Event-Aware Chronos-2 Go / No-Go Checkpoint",
        "",
        "## Covariate Decisions",
        "",
        go_df[["driver", "decision", "rationale"]].to_markdown(index=False),
        "",
        "## Overall Experiment Gate Decision",
        "- **Model A (Target-Only Chronos-2):** **GO** (mandatory baseline).",
        "- **Model B (Historical Covariates):** **CONDITIONAL GO** — test validated/conditional covariates with strict point-in-time lags (`release_lag_days`) in rolling-origin ablation against Model A.",
        "- **Model C (Historical + Known-Future Verified Events):** **CONDITIONAL GO** — test verified discrete events (`VERIFIED` only, `first_known_date <= origin`) in Model C ablation; if Model C does not beat Model A/B, report honestly.",
    ]
    (PROJECT_ROOT / "reports/event_aware_go_no_go.md").write_text("\n".join(go_lines), encoding="utf-8")
    print(go_df[["driver", "best_leading_lag_m", "pearson_dlog", "fdr_p_dlog", "decision"]].to_string(index=False))


if __name__ == "__main__":
    main()
