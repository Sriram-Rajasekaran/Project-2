"""Audit monthly datasets and generate reports/dataset_readiness_report.md."""

from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_quality.monthly_audit import (
    analyze_a32svs_target,
    assess_dataset_readiness,
    export_dataset_readiness_report,
)
from src.ingestion.monthly_industrial_loader import build_merged_monthly_dataset


def main() -> None:
    merged, meta = build_merged_monthly_dataset(PROJECT_ROOT / "data/raw", PROJECT_ROOT / "data/processed")
    readiness = assess_dataset_readiness(merged, meta)
    target_audit = analyze_a32svs_target(merged)
    out = export_dataset_readiness_report(readiness, target_audit, PROJECT_ROOT / "reports/dataset_readiness_report.md")
    print(f"Wrote {out}")
    print(readiness[["series_id", "col_name", "obs_count", "missing_in_1992_grid", "status"]].to_string(index=False))


if __name__ == "__main__":
    main()
