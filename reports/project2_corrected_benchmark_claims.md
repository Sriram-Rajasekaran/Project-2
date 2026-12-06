# Project-2 Corrected Benchmark & Growth Claims

All figures below were recalculated directly from `data/forecasts/event_aware_chronos_predictions.parquet` and `data/processed/merged_monthly_dataset.parquet`.

## 1. Reconciliation: 6M MAE Difference (`-62.21`) vs Paired Bootstrap (`-86.37`)
- **6M Horizon Only:** Model B MAE (`627.46`) − Model A MAE (`689.67`) = **`-62.21` USD M**.
- **3M Horizon Only:** Model B MAE (`460.50`) − Model A MAE (`495.33`) = **`-34.83` USD M**.
- **12M Horizon Only:** Model B MAE (`985.17`) − Model A MAE (`1,096.49`) = **`-111.32` USD M**.
- **Pooled Paired-Origin Bootstrap (`-86.37` USD M):** `paired_origin_bootstrap(eval_df, ...)` pools all 3 horizons (`3M, 6M, 12M` = 21 steps per origin) into a single origin-level mean absolute error before differencing across the 9 origins. Because 12M errors are larger and have 12 steps vs 3 steps at 3M, the pooled origin-level mean difference is **`-86.37` USD M** (`95% CI: [-175.69, -8.52]`). Both numbers are mathematically exact for their respective aggregation scopes.

## 2. Reconciliation: `A32SVS` Nominal Growth & Price Indices
- **1992-01-01 to 2026-10-01 (`A32SVS`):** `13,104` → `44,616` USD M = **`+240.48%`**.
- **2018-01-01 to 2026-10-01:**
  - `A32SVS` (Nominal Shipments): **`+47.59%`** (corrected from erroneous `+65.5%` in earlier `project2_model_validation_audit.md`).
  - `WPU1017` (Steel Mill Products PPI): **`+113.49%`** (corrected from `+50.1%`).
  - `PCU3329133291` (Industrial Valve Mfg PPI): **`+76.00%`** (corrected from `+75.0%`).
