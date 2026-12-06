# Project-2 Reproducibility Audit

**Standalone Directory Tested:** `D:\Project-2`

## Setup & Execution Verification
1. `pip install -r requirements.txt` — minimal MVP dependencies (`chronos-forecasting>=2.0`, `torch`, `pandas`, `pyarrow`, `numpy`, `scipy`, `statsmodels`, `requests`, `streamlit`, `plotly`, `pytest`).
2. **Network-Dependent Steps:**
   - `python scripts/build_monthly_dataset.py` (downloads 9 FRED CSVs)
   - `python scripts/run_chronos_event_benchmark.py` (downloads `amazon/chronos-2` from Hugging Face Hub if not cached)
   - `test_scenario_input_validation_analogues_and_chronos2_response` (runs `Chronos2Pipeline`)
3. **Offline / Cached Unit Tests:**
   - `test_monthly_dataset_frequency_alignment_and_no_duplicates`
   - `test_point_in_time_event_registry_and_unverified_exclusion`
   - `test_probabilistic_metrics_wql_coverage_and_mase`
   - `test_mvp_benchmark_artifacts_and_dashboard_module_importable`
   - `tests/test_dashboard_theme.py`
4. **Pipeline Commands:**
   - `python scripts/audit_event_aware_data.py`
   - `python scripts/build_event_registry.py`
   - `python scripts/run_event_signal_validation.py`
   - `streamlit run app/main.py`
