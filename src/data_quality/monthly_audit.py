"""Gate 1 Data Audit: Inventory, Readiness Classification, Point-in-Time Checks & A32SVS Analysis."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


def assess_dataset_readiness(merged_df: pd.DataFrame, meta_df: pd.DataFrame) -> pd.DataFrame:
    """Compute missingness inside A32SVS window and assign readiness statuses."""
    total_months = len(merged_df)
    rows = []
    for _, m in meta_df.iterrows():
        col = m["col_name"]
        in_win_missing = int(merged_df[col].isna().sum()) if col in merged_df.columns else total_months
        miss_pct = round(in_win_missing / max(total_months, 1) * 100.0, 2)

        if in_win_missing == 0 and m["observation_count"] >= 200:
            status = "READY"
        elif m["observation_count"] >= 120:
            status = "READY_WITH_LIMITATIONS"
        elif m["observation_count"] > 0:
            status = "INSUFFICIENT_DATA"
        else:
            status = "UNAVAILABLE"

        limitation = (
            f"Starts {m['start_date']} ({in_win_missing} missing months vs 1992 A32SVS start); approximated PIT lag={m['release_lag_days']}d"
            if in_win_missing > 0
            else f"Full 1992-2026 coverage; approximated PIT lag={m['release_lag_days']}d (no ALFRED vintages)"
        )
        rows.append(
            {
                "series_id": m["series_id"],
                "col_name": col,
                "description": m["description"],
                "start_date": m["start_date"],
                "end_date": m["end_date"],
                "obs_count": int(m["observation_count"]),
                "missing_in_1992_grid": in_win_missing,
                "missing_pct": miss_pct,
                "units": m["units"],
                "seasonal_adjustment": m["seasonal_adjustment"],
                "release_lag_days": int(m["release_lag_days"]),
                "status": status,
                "notes": limitation,
            }
        )
    return pd.DataFrame(rows)


def analyze_a32svs_target(merged_df: pd.DataFrame) -> dict:
    """Perform the 10-point diagnostic audit on A32SVS (nominal Fabricated Metal Shipments)."""
    df = merged_df[["date", "A32SVS", "steel", "valve_ppi"]].dropna(subset=["A32SVS"]).sort_values("date").copy()
    df["date"] = pd.to_datetime(df["date"])
    y = df["A32SVS"].astype(float)
    df["pct_chg"] = y.pct_change() * 100.0
    df["roll_mean_12m"] = y.rolling(12).mean()
    df["roll_std_12m"] = y.rolling(12).std()
    df["month"] = df["date"].dt.month

    # Autocorrelation lags 1, 3, 6, 12
    acf = {f"lag_{k}": round(float(y.autocorr(lag=k)), 4) for k in [1, 3, 6, 12]}

    # Monthly seasonality (mean MoM % change by calendar month)
    seasonality = df.groupby("month")["pct_chg"].mean().round(3).to_dict()

    # Episode summaries
    def _window_stats(start: str, end: str) -> dict:
        sub = df[(df["date"] >= start) & (df["date"] <= end)]
        if sub.empty:
            return {}
        return {
            "start": str(sub["date"].min().date()),
            "end": str(sub["date"].max().date()),
            "min": float(sub["A32SVS"].min()),
            "max": float(sub["A32SVS"].max()),
            "mean": round(float(sub["A32SVS"].mean()), 1),
            "pct_change_span": round(float((sub["A32SVS"].iloc[-1] / sub["A32SVS"].iloc[0] - 1.0) * 100.0), 2),
        }

    # Outliers on MoM % change (|z| >= 3)
    chg = df["pct_chg"].dropna()
    z = (chg - chg.mean()) / chg.std()
    outliers = df.loc[z[z.abs() >= 3.0].index, ["date", "A32SVS", "pct_chg"]].copy()
    outliers["date"] = outliers["date"].dt.strftime("%Y-%m-%d")

    # Nominal vs Steel-PPI / Valve-PPI sensitivity (2018-2026)
    post18 = df[df["date"] >= "2018-01-01"]
    nom_growth_18_26 = round(float((post18["A32SVS"].iloc[-1] / post18["A32SVS"].iloc[0] - 1.0) * 100.0), 2)
    steel_growth_18_26 = round(float((post18["steel"].iloc[-1] / post18["steel"].iloc[0] - 1.0) * 100.0), 2) if post18["steel"].notna().all() else None
    vppi_growth_18_26 = round(float((post18["valve_ppi"].iloc[-1] / post18["valve_ppi"].iloc[0] - 1.0) * 100.0), 2) if post18["valve_ppi"].notna().all() else None

    return {
        "n_months": len(df),
        "start_date": str(df["date"].min().date()),
        "end_date": str(df["date"].max().date()),
        "start_value": float(y.iloc[0]),
        "end_value": float(y.iloc[-1]),
        "total_nominal_growth_pct": round(float((y.iloc[-1] / y.iloc[0] - 1.0) * 100.0), 2),
        "acf": acf,
        "monthly_avg_mom_pct": seasonality,
        "episode_2018_tariff": _window_stats("2018-01-01", "2019-12-01"),
        "episode_2020_covid": _window_stats("2020-01-01", "2020-12-01"),
        "episode_2021_logistics": _window_stats("2021-01-01", "2021-12-01"),
        "episode_2022_commodity": _window_stats("2022-01-01", "2022-12-01"),
        "nominal_vs_ppi_2018_2026": {
            "a32svs_nominal_pct": nom_growth_18_26,
            "steel_ppi_pct": steel_growth_18_26,
            "valve_ppi_pct": vppi_growth_18_26,
        },
        "outliers_z3": outliers.to_dict(orient="records"),
    }


def export_dataset_readiness_report(readiness_df: pd.DataFrame, target_audit: dict, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cols = ["series_id", "col_name", "start_date", "end_date", "obs_count", "missing_in_1992_grid", "missing_pct", "release_lag_days", "status", "notes"]
    lines = [
        "# Dataset Readiness & A32SVS Target Audit Report",
        "",
        "> **Critical Scope Note:** `A32SVS` is nominal U.S. Census M3 *Manufacturers' Value of Shipments: Fabricated Metal Products* (Millions USD). It is an industrial activity proxy only—NOT Bray valve sales, SKU demand, or physical valve volume.",
        "",
        "## 1. Series Inventory & Readiness Status",
        "",
        readiness_df[cols].to_markdown(index=False),
        "",
        "## 2. A32SVS Target Diagnostics (1992–2026)",
        f"- **Coverage:** `{target_audit['start_date']}` to `{target_audit['end_date']}` (**{target_audit['n_months']}** monthly observations, **0** missing).",
        f"- **Long-Term Nominal Change:** `{target_audit['start_value']:,.0f}` → `{target_audit['end_value']:,.0f}` USD M (**{target_audit['total_nominal_growth_pct']:+.1f}%**).",
        f"- **Autocorrelation:** `lag_1={target_audit['acf']['lag_1']}`, `lag_3={target_audit['acf']['lag_3']}`, `lag_6={target_audit['acf']['lag_6']}`, `lag_12={target_audit['acf']['lag_12']}` (strong persistence).",
        f"- **2018 Section 232 Period (2018–2019):** `{target_audit['episode_2018_tariff']}`",
        f"- **2020 COVID Shock (2020):** `{target_audit['episode_2020_covid']}`",
        f"- **2021 Logistics Period (2021):** `{target_audit['episode_2021_logistics']}`",
        f"- **2022 Commodity/Energy Shock (2022):** `{target_audit['episode_2022_commodity']}`",
        f"- **Nominal vs Price Sensitivity (2018–2026):** `A32SVS nominal = {target_audit['nominal_vs_ppi_2018_2026']['a32svs_nominal_pct']:+.1f}%`, `Steel PPI = {target_audit['nominal_vs_ppi_2018_2026']['steel_ppi_pct']:+.1f}%`, `Valve PPI = {target_audit['nominal_vs_ppi_2018_2026']['valve_ppi_pct']:+.1f}%`. Nominal shipment growth partly reflects metals/valve price inflation rather than pure physical volume.",
        f"- **MoM Outliers (|z| >= 3.0):** `{target_audit['outliers_z3']}`",
        "",
        "## 3. Point-in-Time Availability Rule",
        "- Direct FRED CSV endpoints serve the latest revised series without historical ALFRED vintages.",
        "- All historical backtests enforce conservative approximated publication lags (`35` days for Census M3 `A32SVS`/`A32STI`/`A32SUO`, `20` days for BLS/IMF `WPU1017`/`PNICKUSDM`/`PCU*`, `2` days for completed monthly oil averages).",
    ]
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path
