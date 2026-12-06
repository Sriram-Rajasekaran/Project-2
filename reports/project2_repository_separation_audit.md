# Project-2 Repository Separation Audit

**Audit Date:** 2026-12-06  
**Source Workspace:** `D:\Bray` (Branch: `feature/event-aware-chronos2-mvp`, base `305a4da`)  
**Target Repository:** `https://github.com/Sriram-Rajasekaran/Project-2` (`private: False`, `size: 0` — empty)  

---

## 1. Existing Repository Structure (`D:\Bray`)
- **Branches:** `main` (`305a4da`), `phase-2/industrial-valve-causal-intelligence` (`f52e4b0`), `feature/event-aware-chronos2-mvp` (working tree).
- **Remotes:** `origin` (`SRIRAM-RSR/bray-demand-intelligence`), `upstream` (`Sriram-Rajasekaran/retail-demand-forecast`). No remotes were modified.

## 2. File Classification for Separation

### A. Event-Aware MVP Files (Include in `Project-2`)
- **App:** `app/pages_impl/mvp_pages.py`, `app/styles/theme.py`, `.streamlit/config.toml`, plus a clean standalone `app/main.py` (4 focused MVP pages).
- **Core Modules:**
  - `src/ingestion/monthly_industrial_loader.py`
  - `src/data_quality/monthly_audit.py`, `src/data_quality/signal_validation.py`
  - `src/events/event_registry.py`
  - `src/evaluation/probabilistic_metrics.py`
  - `src/backtesting/monthly_chronos_benchmark.py`
  - `src/scenario_engine/event_scenario.py`
- **Shared Minimal Utilities (Required Dependencies):**
  - `src/utils/logging_utils.py` (`get_logger`)
  - `src/forecasting/chronos2.py` (`get_chronos2_pipeline`)
  - `src/causal_inference/estimators.py` (`benjamini_hochberg_fdr` — or lightweight helper)
- **Data/Events/Docs/Scripts/Tests:**
  - `events/event_registry.csv`
  - `scripts/build_monthly_dataset.py`, `audit_event_aware_data.py`, `build_event_registry.py`, `run_event_signal_validation.py`, `run_chronos_event_benchmark.py`
  - `tests/test_event_aware_mvp.py`, `tests/test_dashboard_theme.py`
  - `docs/EVENT_AWARE_DATA_DICTIONARY.md`
  - `reports/event_aware_*.md`, `reports/dataset_readiness_report.md`, `reports/event_registry_validation.md`, `reports/historical_signal_validation.md`, `reports/chronos2_benchmark_report.md`, `reports/scenario_engine_validation.md`

### B. Unrelated Bray Phase 1 & Phase 2 Files (Exclude from `Project-2`)
- `UCI Online Retail II` ingestion, DuckDB lakehouse, SBC weekly SKU forecasting, LightGBM/Croston weekly baselines, Bray ERP adapter, Phase 2 taxonomy/KG/research registry/pilots, `mlflow.db`, `data/raw/*`, `data/bronze/*`, `data/silver/*`, `data/gold/*`, `data/industrial_proxies/*`, `reports/phase2_*.md`, `reports/executive_report.md`.

## 3. Recommended Separation Strategy
Create a **separate standalone directory** (`D:\Project-2`) with its own clean Git history (`git init -b main`), leaving `D:\Bray` and its remotes completely untouched.
