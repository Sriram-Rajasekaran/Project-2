"""Run Gate 4 Rolling-Origin Chronos-2 Monthly Benchmark (Models A, B, C + Baselines)."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.backtesting.monthly_chronos_benchmark import run_monthly_chronos_benchmark


def main() -> None:
    merged = pd.read_parquet(PROJECT_ROOT / "data/processed/merged_monthly_dataset.parquet")
    meta_df = pd.read_parquet(PROJECT_ROOT / "data/processed/monthly_series_metadata.parquet")
    registry_df = pd.read_csv(PROJECT_ROOT / "events/event_registry.csv")

    eval_df, leaderboard, exp_meta = run_monthly_chronos_benchmark(merged, meta_df, registry_df)

    fc_dir = PROJECT_ROOT / "data/forecasts"
    fc_dir.mkdir(parents=True, exist_ok=True)
    eval_df.to_parquet(fc_dir / "event_aware_chronos_predictions.parquet", index=False)
    leaderboard.to_parquet(fc_dir / "event_aware_model_leaderboard.parquet", index=False)
    (fc_dir / "event_aware_experiment_metadata.json").write_text(json.dumps(exp_meta, indent=2), encoding="utf-8")

    lines = [
        "# Chronos-2 Event-Aware Monthly Benchmark Report (Target: A32SVS)",
        "",
        f"- **Checkpoint:** `{exp_meta['model_id']}` on `{exp_meta['device']}` (`context_length={exp_meta['context_length']}`)",
        f"- **Origins ({len(exp_meta['origins'])}):** {', '.join(exp_meta['origins'])}",
        f"- **Model B Past-Only Covariates:** {', '.join(exp_meta['model_b_past_covariates'])}",
        f"- **Model C Known-Future Event Covariates:** {', '.join(exp_meta['model_c_known_future_covariates'])}",
        "",
        "## Model Leaderboard by Forecast Horizon",
        "",
        leaderboard[["horizon", "model_name", "wql", "mase", "mae", "rmse", "coverage_80", "mean_interval_width", "pct_bias", "n_origins"]].to_markdown(index=False),
        "",
        "## Paired Origin Bootstrap Comparisons (Mean MAE Difference, Negative = Improvement)",
        f"- **Model B vs Model A:** `{exp_meta['paired_b_vs_a']}`",
        f"- **Model C vs Model B:** `{exp_meta['paired_c_vs_b']}`",
        f"- **Model C vs Model A:** `{exp_meta['paired_c_vs_a']}`",
    ]
    (PROJECT_ROOT / "reports/chronos2_benchmark_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(leaderboard[["horizon", "model_name", "wql", "mase", "mae", "coverage_80", "pct_bias"]].to_string(index=False))
    print("Paired B vs A:", exp_meta["paired_b_vs_a"])
    print("Paired C vs B:", exp_meta["paired_c_vs_b"])


if __name__ == "__main__":
    main()
