# Event-Aware Demand Forecasting with Chronos-2 — MVP Final Report

**Branch:** `feature/event-aware-chronos2-mvp`  
**Model Checkpoint:** `amazon/chronos-2` (`chronos-forecasting 2.3.2`)  

---

## 1. Project Objective & Scope
Deliver an evidence-based, monthly **Event-Aware Demand Forecasting MVP** enabling planners to evaluate how known or announced future regulatory/tariff events affect forecast ranges (`P10`/`P50`/`P90`), interval width, and monitoring priorities.  
> **Proxy Caveat:** The target series `A32SVS` (*Manufacturers' Value of Shipments: Fabricated Metal Products*, nominal USD M) is an industry-level proxy—NOT Bray valve unit demand or SKU sales.

## 2. Architecture & Datasets Implemented
- **Monthly Normalized Dataset (`data/processed/merged_monthly_dataset.parquet`):** 418 monthly rows (`1992-01-01` to `2026-10-01`) across 9 FRED series (`A32SVS`, `steel`, `nickel`, `wti`, `brent`, `valve_ppi`, `other_valve_ppi`, `inventories`, `unfilled_orders`).
- **Point-in-Time Availability:** Approximated conservative publication lags (`35d` Census M3, `20d` BLS/IMF, `2d` oil monthly mean); incomplete current-month observations excluded.
- **Event Registry (`events/event_registry.csv`):** 4 `VERIFIED` historical events with primary source-verified `first_known_date` vs `effective_start_date` (`EVT-2018-SEC232`, `EVT-2020-COVID`, `EVT-2022-ENERGY`, `EVT-2024-SEC301`) and 1 `UNVERIFIED` gradual episode (`EVT-2021-LOGISTICS`, excluded from backtests).

## 3. Gate 3 Historical Signal Validation & Go/No-Go
On monthly log-percentage changes (`100 * d log`) with Benjamini-Hochberg FDR correction:
- **`GO`:** `steel` (`r=+0.2307`), `wti` (`r=+0.2621`), `brent` (`r=+0.2376`), `inventories` (`r=+0.2202`), `unfilled_orders` (`r=+0.2228`) — all `FDR p < 0.0001`.
- **`CONDITIONAL GO`:** `valve_ppi` (`PCU3329133291`, starts `2003-12-01`).
- **`NO-GO`:** `nickel` (`FDR p=0.0728`), `other_valve_ppi` (`FDR p=0.3326`).

## 4. Gate 4 Chronos-2 Rolling-Origin Benchmark (9 Origins, 3/6/12M Horizons)
| Horizon | Model | WQL | MASE | MAE | 80% Coverage | Bias (%) |
|---:|---|---:|---:|---:|---:|---:|
| 3M | `Chronos2_HistCov_B` | **0.01045** | **1.5295** | **460.50** | 70.37% | -0.03% |
| 3M | `Chronos2_EventAware_C` | 0.01082 | 1.6797 | 511.80 | **85.19%** | +0.52% |
| 3M | `Chronos2_TargetOnly_A` | 0.01200 | 1.6388 | 495.33 | 62.96% | +0.07% |
| 6M | `Chronos2_HistCov_B` | **0.01357** | **2.0736** | **627.46** | 70.37% | -0.48% |
| 6M | `Chronos2_EventAware_C` | 0.01406 | 2.2081 | 674.10 | **81.48%** | +0.05% |
| 6M | `Chronos2_TargetOnly_A` | 0.01636 | 2.2728 | 689.67 | 61.11% | -0.42% |
| 12M | `Chronos2_HistCov_B` | **0.02055** | **3.2088** | **985.17** | 68.52% | -1.78% |
| 12M | `Chronos2_EventAware_C` | 0.02125 | 3.5011 | 1080.64 | **77.78%** | -1.35% |
| 12M | `Chronos2_TargetOnly_A` | 0.02603 | 3.5661 | 1096.49 | 63.89% | -1.75% |

- **Paired Origin Bootstrap:** Model B significantly improves over Model A (`-86.37` USD M MAE, `95% CI: [-175.69, -8.52]`). Model C does not beat Model B on point MAE (`+75.21`, `95% CI: [-80.37, +305.02]`), but delivers the **closest-to-nominal 80% prediction interval calibration** (`77.8%–85.2%`).

## 5. Scenario Engine & Streamlit MVP
- Implemented in `src/scenario_engine/event_scenario.py` and 4 focused planner pages in `app/pages_impl/mvp_pages.py` (`MVP 1`–`MVP 4`), preserving all Phase 1 & Phase 2 pages.
- **Next Milestone:** Connect historical Bray ERP SKU/valve-family demand exports via `ERPAdapter` to replace the `A32SVS` industry proxy.
