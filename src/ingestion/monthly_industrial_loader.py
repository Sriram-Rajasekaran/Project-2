"""Monthly Industrial Data Loader & Point-in-Time Normalization for Event-Aware Chronos-2 MVP."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from io import StringIO
import json
from pathlib import Path
import time
import pandas as pd
import requests

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

MVP_FRED_SERIES: dict[str, dict] = {
    "A32SVS": {
        "col_name": "A32SVS",
        "description": "Manufacturers' Value of Shipments: Fabricated Metal Products",
        "source": "U.S. Census Bureau (M3 Survey via FRED)",
        "units": "Millions of Dollars (Nominal)",
        "seasonal_adjustment": "Seasonally Adjusted",
        "freq": "Monthly",
        "release_lag_days": 35,
        "role": "Primary Target Proxy (NOT Bray SKU/valve volume)",
    },
    "WPU1017": {
        "col_name": "steel",
        "description": "Producer Price Index by Commodity: Metals and Metal Products: Steel Mill Products",
        "source": "U.S. Bureau of Labor Statistics (via FRED)",
        "units": "Index 1982=100",
        "seasonal_adjustment": "Not Seasonally Adjusted",
        "freq": "Monthly",
        "release_lag_days": 20,
        "role": "Historical Covariate",
    },
    "PNICKUSDM": {
        "col_name": "nickel",
        "description": "Global price of Nickel",
        "source": "International Monetary Fund (via FRED)",
        "units": "U.S. Dollars per Metric Ton",
        "seasonal_adjustment": "Not Seasonally Adjusted",
        "freq": "Monthly",
        "release_lag_days": 20,
        "role": "Historical Covariate",
    },
    "DCOILWTICO": {
        "col_name": "wti",
        "description": "Crude Oil Prices: West Texas Intermediate (WTI) - Cushing, Oklahoma",
        "source": "U.S. Energy Information Administration (via FRED)",
        "units": "Dollars per Barrel",
        "seasonal_adjustment": "Not Seasonally Adjusted",
        "freq": "Daily -> Monthly Average",
        "release_lag_days": 2,
        "role": "Historical Covariate",
    },
    "DCOILBRENTEU": {
        "col_name": "brent",
        "description": "Crude Oil Prices: Brent - Europe",
        "source": "U.S. Energy Information Administration (via FRED)",
        "units": "Dollars per Barrel",
        "seasonal_adjustment": "Not Seasonally Adjusted",
        "freq": "Daily -> Monthly Average",
        "release_lag_days": 2,
        "role": "Historical Covariate",
    },
    "PCU3329133291": {
        "col_name": "valve_ppi",
        "description": "Producer Price Index by Industry: Industrial Valve Manufacturing",
        "source": "U.S. Bureau of Labor Statistics (via FRED)",
        "units": "Index Dec 2003=100",
        "seasonal_adjustment": "Not Seasonally Adjusted",
        "freq": "Monthly",
        "release_lag_days": 20,
        "role": "Historical Covariate",
    },
    "PCU332919332919": {
        "col_name": "other_valve_ppi",
        "description": "Producer Price Index by Industry: Other Metal Valve and Pipe Fitting Manufacturing",
        "source": "U.S. Bureau of Labor Statistics (via FRED)",
        "units": "Index Dec 1982=100",
        "seasonal_adjustment": "Not Seasonally Adjusted",
        "freq": "Monthly",
        "release_lag_days": 20,
        "role": "Historical Covariate",
    },
    "A32STI": {
        "col_name": "inventories",
        "description": "Manufacturers' Total Inventories: Fabricated Metal Products",
        "source": "U.S. Census Bureau (M3 Survey via FRED)",
        "units": "Millions of Dollars (Nominal)",
        "seasonal_adjustment": "Seasonally Adjusted",
        "freq": "Monthly",
        "release_lag_days": 35,
        "role": "Historical Covariate",
    },
    "A32SUO": {
        "col_name": "unfilled_orders",
        "description": "Manufacturers' Unfilled Orders: Fabricated Metal Products",
        "source": "U.S. Census Bureau (M3 Survey via FRED)",
        "units": "Millions of Dollars (Nominal)",
        "seasonal_adjustment": "Seasonally Adjusted",
        "freq": "Monthly",
        "release_lag_days": 35,
        "role": "Historical Covariate",
    },
}


def _fetch_fred_csv_with_retry(series_id: str, max_retries: int = 3) -> tuple[pd.DataFrame, str]:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    last_err: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            sha = hashlib.sha256(r.content).hexdigest()[:16]
            df = pd.read_csv(StringIO(r.text))
            df = df.rename(columns={df.columns[0]: "date", df.columns[1]: "value"})
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
            df["value"] = pd.to_numeric(df["value"], errors="coerce")
            return df, sha
        except Exception as exc:
            last_err = exc
            time.sleep(1.5 * attempt)
    raise RuntimeError(f"Failed to download FRED series {series_id}: {last_err}")


def build_merged_monthly_dataset(
    raw_dir: Path,
    processed_dir: Path,
    start_date: str = "1992-01-01",
    force_refresh: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Download/load all 9 FRED MVP series, align to month-start, and attach PIT availability metadata."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)

    merged_path = processed_dir / "merged_monthly_dataset.parquet"
    meta_path = processed_dir / "monthly_series_metadata.parquet"
    if merged_path.exists() and meta_path.exists() and not force_refresh:
        return pd.read_parquet(merged_path), pd.read_parquet(meta_path)

    retrieved_at = datetime.now(timezone.utc).isoformat()
    current_month_start = pd.Timestamp.now("UTC").tz_localize(None).to_period("M").to_timestamp()

    series_frames: list[pd.DataFrame] = []
    meta_rows: list[dict] = []

    for sid, spec in MVP_FRED_SERIES.items():
        raw_df, sha = _fetch_fred_csv_with_retry(sid)
        raw_df.to_parquet(raw_dir / f"fred_{sid}.parquet", index=False)

        raw_obs = len(raw_df)
        missing_raw = int(raw_df["value"].isna().sum())
        dup_dates = int(raw_df["date"].duplicated().sum())

        valid = raw_df.dropna(subset=["date", "value"]).copy()
        valid = valid[valid["date"] >= start_date].copy()

        if sid in {"DCOILWTICO", "DCOILBRENTEU"}:
            monthly = valid.set_index("date")["value"].resample("MS").mean().dropna().reset_index()
        else:
            valid["date"] = valid["date"].dt.to_period("M").dt.to_timestamp()
            monthly = valid.groupby("date", as_index=False)["value"].last()

        # Exclude incomplete current calendar month
        monthly = monthly[monthly["date"] < current_month_start].sort_values("date").reset_index(drop=True)

        col_name = spec["col_name"]
        monthly = monthly.rename(columns={"value": col_name})
        series_frames.append(monthly.set_index("date")[[col_name]])

        n_obs = len(monthly)
        zero_neg = int((monthly[col_name] <= 0).sum())
        meta_rows.append(
            {
                "series_id": sid,
                "col_name": col_name,
                "description": spec["description"],
                "source": spec["source"],
                "source_url": f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}",
                "units": spec["units"],
                "seasonal_adjustment": spec["seasonal_adjustment"],
                "frequency": spec["freq"],
                "release_lag_days": spec["release_lag_days"],
                "pit_availability_mode": "approximated_conservative_lag",
                "vintage_available": False,
                "start_date": str(monthly["date"].min().date()) if n_obs else None,
                "end_date": str(monthly["date"].max().date()) if n_obs else None,
                "observation_count": n_obs,
                "raw_missing_count": missing_raw,
                "duplicate_dates": dup_dates,
                "zero_or_negative_count": zero_neg,
                "sha256_prefix": sha,
                "retrieved_at": retrieved_at,
                "role": spec["role"],
            }
        )
        logger.info("Loaded %s (%s): %d monthly obs (%s to %s)", sid, col_name, n_obs, meta_rows[-1]["start_date"], meta_rows[-1]["end_date"])

    # Outer join on monthly grid from A32SVS min to A32SVS max (preserving source missingness, e.g. PCU3329133291 starts 2003-12)
    merged = pd.concat(series_frames, axis=1).sort_index().reset_index().rename(columns={"index": "date"})
    if "A32SVS" in merged.columns:
        max_target_dt = merged.loc[merged["A32SVS"].notna(), "date"].max()
        merged = merged[merged["date"] <= max_target_dt].copy()

    ordered_cols = ["date", "A32SVS", "steel", "nickel", "wti", "brent", "valve_ppi", "other_valve_ppi", "inventories", "unfilled_orders"]
    merged = merged[[c for c in ordered_cols if c in merged.columns]].reset_index(drop=True)

    meta_df = pd.DataFrame(meta_rows)
    merged.to_parquet(merged_path, index=False)
    meta_df.to_parquet(meta_path, index=False)
    (processed_dir / "monthly_build_manifest.json").write_text(
        json.dumps({"retrieved_at": retrieved_at, "rows": len(merged), "columns": list(merged.columns)}, indent=2),
        encoding="utf-8",
    )
    return merged, meta_df
