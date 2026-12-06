"""Build verified Event Registry CSV, monthly event features, and validation report."""

from __future__ import annotations

from pathlib import Path
import sys
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.events.event_registry import build_event_registry_csv, build_monthly_event_features


def main() -> None:
    reg_df = build_event_registry_csv(PROJECT_ROOT / "events/event_registry.csv")
    merged = pd.read_parquet(PROJECT_ROOT / "data/processed/merged_monthly_dataset.parquet")
    ev_feats = build_monthly_event_features(reg_df, pd.DatetimeIndex(merged["date"]), as_of_origin=None, include_unverified=False)
    ev_feats.to_parquet(PROJECT_ROOT / "data/processed/monthly_event_features.parquet", index=False)

    lines = [
        "# Event Registry Validation Report",
        "",
        f"- **Total Registry Events:** {len(reg_df)}",
        f"- **Verified Events:** {int((reg_df['verification_status'] == 'VERIFIED').sum())}",
        f"- **Unverified Events (Excluded from Backtests):** {int((reg_df['verification_status'] == 'UNVERIFIED').sum())}",
        "",
        "## Verified vs Candidate Date Corrections",
        "",
        reg_df[["event_id", "first_known_date", "announcement_date", "effective_start_date", "effective_end_date", "verification_status", "encoding_notes"]].to_markdown(index=False),
        "",
        "## Monthly Encoded Features Summary",
        f"- Active event months (verified only): **{int(ev_feats['event_active'].sum())}** out of {len(ev_feats)} months.",
    ]
    (PROJECT_ROOT / "reports/event_registry_validation.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Built event_registry.csv ({len(reg_df)} events) and monthly_event_features.parquet ({len(ev_feats)} rows).")


if __name__ == "__main__":
    main()
