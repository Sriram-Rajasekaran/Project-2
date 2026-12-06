# Event-Aware Chronos-2 MVP — Baseline Repository & Environment Audit

**Audit Date:** 2026-12-06  
**Repository Root:** `D:\Bray` (`SRIRAM-RSR/bray-demand-intelligence`)  
**Branch Created:** `feature/event-aware-chronos2-mvp` (branched from `main` at `305a4da`)  

---

## 1. Git State & History Verified
- `785faef` — Initial commit (Phase 1 baseline)
- `f52e4b0` — Phase 2 & 2.1: Industrial valve causal intelligence, research registry, KG, pilots, and hardening
- `305a4da` — Merge pull request #1 from `SRIRAM-RSR/phase-2/industrial-valve-causal-intelligence` (`main` fast-forwarded cleanly)
- **Working Tree:** Clean before branch creation; no uncommitted modifications to `public_data_loader.py` or any other file.
- **Remotes:** `origin` (`SRIRAM-RSR/bray-demand-intelligence`), `upstream` (`Sriram-Rajasekaran/retail-demand-forecast`).

---

## 2. Installed Chronos-2 & Environment
- **Package:** `chronos-forecasting == 2.3.2`
- **Model Checkpoint:** `amazon/chronos-2` (cached locally in HF Hub cache; CPU execution verified)
- **API Verified:** `Chronos2Pipeline.predict_df(df, future_df=..., id_column=..., timestamp_column=..., target=..., prediction_length=..., quantile_levels=..., context_length=..., batch_size=...)`
  - Supports **past-only covariates** (columns in `df` not in `future_df`) and **known-future covariates** (columns present in both `df` and `future_df`).
- **FRED Access:** `FRED_API_KEY` is not set; direct FRED CSV endpoints (`https://fred.stlouisfed.org/graph/fredgraph.csv?id=...`) return `200 OK` for all 9 target/driver/M3 series (`A32SVS`, `PNICKUSDM`, `WPU1017`, `DCOILWTICO`, `DCOILBRENTEU`, `PCU3329133291`, `PCU332919332919`, `A32STI`, `A32SUO`).

---

## 3. Existing Modules Reused vs Extended
- **Reused Intact:** `src/config.py`, `src/forecasting/chronos2.py` (model caching), `src/causal_inference/estimators.py` (BH-FDR), `app/styles/theme.py`, `src/validation/quality.py`.
- **New/Extended MVP Modules:**
  - `src/ingestion/monthly_industrial_loader.py` (FRED M3 + commodity + valve PPI loader with point-in-time availability)
  - `src/data_quality/monthly_audit.py` (data inventory, A32SVS target analysis, readiness status)
  - `src/events/event_registry.py` (verified `events/event_registry.csv` & point-in-time `monthly_event_features.parquet`)
  - `src/backtesting/monthly_chronos_benchmark.py` (Models A, B, C + Naive/SeasonalNaive/MovingAverage + WQL/MASE/80% coverage)
  - `src/scenario_engine/event_scenario.py` (Planner Scenario Engine + historical analogues + monitoring)
  - `app/pages_impl/mvp_pages.py` (4 focused planner pages integrated into `app/main.py`)

---

## 4. Baseline Test Status & Implementation Risks
- **Existing Tests:** `18 passed, 1 warning in 10.50s` (`python -m pytest -q`).
- **Key Risks:**
  1. `A32SVS` is nominal-dollar Fabricated Metal Shipments, NOT Bray valve demand.
  2. `PCU3329133291` starts in `2003-12-01` (shorter than `A32SVS` which starts in `1992-01-01`).
  3. Direct FRED CSV endpoints provide latest revised series rather than historical ALFRED vintages; conservative publication-lag approximation (`release_lag_days`) must be documented.
