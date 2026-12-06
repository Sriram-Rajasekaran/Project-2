# Project-2 Model Validation Audit

**Target:** `A32SVS` (U.S. Census M3 *Manufacturers' Value of Shipments: Fabricated Metal Products*, nominal USD M — an industrial activity proxy, **NOT** actual Bray valve demand).  
**Checkpoint:** `amazon/chronos-2` (`chronos-forecasting 2.3.2`)

---

## 1. Point-in-Time & Leakage Audit
1. **Target & Covariate Release Lags (`monthly_chronos_benchmark.py`):**
   - At each origin `O`, `A32SVS` is filtered by `month_end + 35d <= O`.
   - Past-only covariates (`steel`, `wti`, `brent`, `inventories`, `unfilled_orders`) are masked when `month_end + release_lag_days > O` and filled only with the last actually released value as of `O`.
   - **Approximation Limitation:** Because direct FRED CSV endpoints do not provide historical ALFRED vintages, `release_lag_days` (`35d` M3, `20d` BLS/IMF, `2d` oil) are conservative approximations rather than exact historical vintage reconstructions.
2. **Known-Future Event Covariates (Model C):**
   - `build_monthly_event_features(..., as_of_origin=origin_dt, include_unverified=False)` enforces `first_known_date <= origin_dt` and excludes `UNVERIFIED` events (`EVT-2021-LOGISTICS`).
   - Announcement (`2018-03-08`, `2024-05-14`) and effective (`2018-03-23`, `2024-09-27`) dates are separated.
3. **Chronos-2 Covariate Schema:**
   - Model B passes `df` with past-only covariates and `future_df=None`.
   - Model C passes `df` with past covariates + historical event columns, and `future_df` with ONLY event columns (`event_active`, `event_severity`, `tariff_rate_pct`)—never future commodity prices or future orders.

## 2. Benchmark & Calibration Findings (9 Origins, 3/6/12M)
- **Model B vs Model A:** Model B consistently lowers WQL and MAE across all 3 horizons (`3M: 460.50 vs 495.33 [-34.83]`; `6M: 627.46 vs 689.67 [-62.21]`; `12M: 985.17 vs 1096.49 [-111.32]`). Pooled across all 3 horizons (`3M/6M/12M`) by origin, the paired-origin bootstrap difference is **`-86.37` USD M** (`95% CI: [-175.69, -8.52]`).
- **Model C vs Model B:** Model C **has NOT established a reliable point-forecast improvement** over Model B (pooled paired bootstrap diff: `+75.21` USD M, `95% CI: [-80.37, +305.02]`), though it delivers the closest-to-nominal **80% interval calibration** (`85.19%` at 3M, `81.48%` at 6M, `77.78%` at 12M).
- **Nominal-Dollar Inflation (2018-01-01 to 2026-10-01):** `A32SVS` rose `+47.59%` (`+240.48%` from `1992-01` to `2026-10`) alongside `+113.49%` Steel PPI (`WPU1017`) and `+76.00%` Valve PPI (`PCU3329133291`); nominal shipment growth reflects both price inflation and real volume.
- **Scenario Engine:** Uses Chronos-2 `future_df` conditioning directly—never a hardcoded tariff elasticity—and outputs are conditional model responses, not proven causal effects.
