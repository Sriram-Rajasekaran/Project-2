"""Event Registry, Verification & Point-in-Time Monthly Event Features."""

from __future__ import annotations

from pathlib import Path
import pandas as pd


VERIFIED_HISTORICAL_EVENTS: list[dict] = [
    {
        "event_id": "EVT-2018-SEC232",
        "event_date": "2018-03-23",
        "first_known_date": "2018-03-08",
        "announcement_date": "2018-03-08",
        "effective_start_date": "2018-03-23",
        "effective_end_date": "2019-12-31",
        "event_type": "Steel Import Tariff",
        "category": "Trade & Policy",
        "severity": 3,
        "magnitude": 25.0,
        "magnitude_unit": "percent_ad_valorem",
        "tariff_rate_pct": 25.0,
        "jurisdiction": "United States",
        "affected_sector": "Steel & Fabricated Metal Products",
        "description": "US Presidential Proclamation 9705 (Section 232) imposing 25% ad valorem tariff on steel imports.",
        "source_name": "Federal Register / White House Proclamation 9705",
        "source_url": "https://www.federalregister.gov/",
        "source_publication_date": "2018-03-08",
        "verification_status": "VERIFIED",
        "confidence": "HIGH",
        "encoding_notes": "Corrected first_known_date from candidate 2018-03-01 to proclamation signing 2018-03-08.",
    },
    {
        "event_id": "EVT-2020-COVID",
        "event_date": "2020-03-11",
        "first_known_date": "2020-01-30",
        "announcement_date": "2020-03-11",
        "effective_start_date": "2020-03-11",
        "effective_end_date": "2020-09-30",
        "event_type": "Pandemic Industrial Disruption",
        "category": "Supply-Chain Disruption",
        "severity": 5,
        "magnitude": 100.0,
        "magnitude_unit": "disruption_index",
        "tariff_rate_pct": 0.0,
        "jurisdiction": "Global",
        "affected_sector": "All Manufacturing & Logistics",
        "description": "WHO declared PHEIC on 2020-01-30 and global pandemic on 2020-03-11, triggering industrial shutdowns.",
        "source_name": "World Health Organization (WHO)",
        "source_url": "https://www.who.int/",
        "source_publication_date": "2020-03-11",
        "verification_status": "VERIFIED",
        "confidence": "HIGH",
        "encoding_notes": "Corrected first_known_date to WHO PHEIC (2020-01-30) and event_date to WHO pandemic (2020-03-11).",
    },
    {
        "event_id": "EVT-2021-LOGISTICS",
        "event_date": "2021-08-01",
        "first_known_date": "2021-06-01",
        "announcement_date": "",
        "effective_start_date": "2021-06-01",
        "effective_end_date": "2021-12-31",
        "event_type": "Logistics & Container Crisis",
        "category": "Supply-Chain Disruption",
        "severity": 3,
        "magnitude": 50.0,
        "magnitude_unit": "disruption_index",
        "tariff_rate_pct": 0.0,
        "jurisdiction": "Global",
        "affected_sector": "Maritime Shipping & Industrial Supply",
        "description": "Gradual 2021 global container/port congestion episode without a single discrete proclamation date.",
        "source_name": "Candidate Date (Unverified Discrete Anchor)",
        "source_url": "",
        "source_publication_date": "",
        "verification_status": "UNVERIFIED",
        "confidence": "LOW",
        "encoding_notes": "Marked UNVERIFIED because 2021-08-01 is an approximate gradual peak; excluded from validated backtests.",
    },
    {
        "event_id": "EVT-2022-ENERGY",
        "event_date": "2022-02-24",
        "first_known_date": "2022-02-24",
        "announcement_date": "2022-02-24",
        "effective_start_date": "2022-02-24",
        "effective_end_date": "2022-12-31",
        "event_type": "Geopolitical Energy & Commodity Shock",
        "category": "Commodity & Macroeconomic",
        "severity": 4,
        "magnitude": 80.0,
        "magnitude_unit": "disruption_index",
        "tariff_rate_pct": 0.0,
        "jurisdiction": "Global / Europe",
        "affected_sector": "Energy, Metals & Process Industries",
        "description": "Russia-Ukraine escalation on 2022-02-24 triggering global crude oil, gas, and nickel price shocks.",
        "source_name": "IEA / U.S. EIA",
        "source_url": "https://www.iea.org/",
        "source_publication_date": "2022-02-24",
        "verification_status": "VERIFIED",
        "confidence": "HIGH",
        "encoding_notes": "Discrete onset verified 2022-02-24.",
    },
    {
        "event_id": "EVT-2024-SEC301",
        "event_date": "2024-05-14",
        "first_known_date": "2024-05-14",
        "announcement_date": "2024-05-14",
        "effective_start_date": "2024-09-27",
        "effective_end_date": "2026-12-31",
        "event_type": "Steel & Industrial Tariff Revision",
        "category": "Trade & Policy",
        "severity": 3,
        "magnitude": 25.0,
        "magnitude_unit": "percent_ad_valorem",
        "tariff_rate_pct": 25.0,
        "jurisdiction": "United States",
        "affected_sector": "Steel, Aluminum & Clean-Tech Manufacturing",
        "description": "USTR Section 301 tariff modifications announced 2024-05-14 (raising steel/aluminum tariffs up to 25%, effective Sept 2024).",
        "source_name": "Office of the U.S. Trade Representative (USTR)",
        "source_url": "https://ustr.gov/",
        "source_publication_date": "2024-05-14",
        "verification_status": "VERIFIED",
        "confidence": "HIGH",
        "encoding_notes": "Corrected first_known_date from candidate 2024-04-01 to official USTR announcement 2024-05-14; effective Sept 2024.",
    },
]


def build_event_registry_csv(out_path: Path) -> pd.DataFrame:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(VERIFIED_HISTORICAL_EVENTS)
    df.to_csv(out_path, index=False)
    return df


def build_monthly_event_features(
    registry_df: pd.DataFrame,
    date_index: pd.DatetimeIndex,
    as_of_origin: pd.Timestamp | None = None,
    include_unverified: bool = False,
) -> pd.DataFrame:
    """Encode monthly event features strictly respecting first_known_date <= as_of_origin."""
    df = registry_df.copy()
    if not include_unverified:
        df = df[df["verification_status"] == "VERIFIED"].copy()

    df["first_known_dt"] = pd.to_datetime(df["first_known_date"], errors="coerce")
    df["eff_start_dt"] = pd.to_datetime(df["effective_start_date"], errors="coerce").dt.to_period("M").dt.to_timestamp()
    df["eff_end_dt"] = pd.to_datetime(df["effective_end_date"], errors="coerce").dt.to_period("M").dt.to_timestamp()

    if as_of_origin is not None:
        df = df[df["first_known_dt"] <= pd.Timestamp(as_of_origin)].copy()

    months = pd.DataFrame({"date": pd.to_datetime(date_index)}).sort_values("date").reset_index(drop=True)
    months["event_active"] = 0
    months["event_severity"] = 0.0
    months["event_magnitude"] = 0.0
    months["tariff_rate_pct"] = 0.0
    months["event_category"] = "None"
    months["event_type"] = "None"

    for _, ev in df.iterrows():
        s_dt = ev["eff_start_dt"]
        e_dt = ev["eff_end_dt"] if pd.notna(ev["eff_end_dt"]) else months["date"].max()
        if pd.isna(s_dt):
            continue
        mask = (months["date"] >= s_dt) & (months["date"] <= e_dt)
        if not mask.any():
            continue
        months.loc[mask, "event_active"] = 1
        months.loc[mask, "event_severity"] = months.loc[mask, "event_severity"].clip(lower=float(ev["severity"]))
        months.loc[mask, "event_magnitude"] = months.loc[mask, "event_magnitude"] + float(ev["magnitude"])
        months.loc[mask, "tariff_rate_pct"] = months.loc[mask, "tariff_rate_pct"].clip(lower=float(ev["tariff_rate_pct"]))
        months.loc[mask, "event_category"] = str(ev["category"])
        months.loc[mask, "event_type"] = str(ev["event_type"])

    return months
