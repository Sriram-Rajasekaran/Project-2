"""Build normalized monthly industrial dataset (data/processed/merged_monthly_dataset.parquet)."""

from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ingestion.monthly_industrial_loader import build_merged_monthly_dataset


def main(force_refresh: bool = False) -> None:
    merged, meta = build_merged_monthly_dataset(
        PROJECT_ROOT / "data/raw",
        PROJECT_ROOT / "data/processed",
        force_refresh=force_refresh,
    )
    print(f"Built merged_monthly_dataset.parquet: {merged.shape} | {merged['date'].min().date()} to {merged['date'].max().date()}")
    print(meta[["series_id", "col_name", "start_date", "end_date", "observation_count", "release_lag_days"]].to_string(index=False))


if __name__ == "__main__":
    main()
