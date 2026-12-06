# Event-Aware Demand Forecasting with Chronos-2

An evidence-driven monthly forecasting and scenario-planning MVP built with Amazon's **Chronos-2** (`amazon/chronos-2`), point-in-time FRED macroeconomic/industrial indicators, and a source-verified Event Registry.

> **Critical Proxy & Scope Caveats:**
> - `A32SVS` is the U.S. Census M3 nominal-dollar *Manufacturers' Value of Shipments: Fabricated Metal Products* series (Millions USD). It is an **industrial activity proxy**, **not** actual industrial valve demand or Bray International SKU sales.
> - This repository is an experimental research and planning MVP, **not** a production-validated valve forecasting system.
> - Historical FRED publication lags (`35d` Census M3, `20d` BLS/IMF, `2d` oil monthly mean) are conservative approximations; direct FRED CSV downloads do **not** reconstruct historical ALFRED vintages.

---

## 1. Business Problem & Objective
Industrial planners frequently need to assess how announced or enacted trade policies, tariffs, and supply shocks may shift demand ranges and uncertainty (`P10`/`P50`/`P90`) rather than relying on point-only forecasts. This project implements a reproducible monthly pipeline that:
1. Audits and normalizes industrial indicators with explicit point-in-time release lags.
2. Separates event announcement (`first_known_date`) from implementation (`effective_start_date`) in a source-verified Event Registry.
3. Validates historical lead/lag signals using log-changes and Benjamini-Hochberg FDR correction.
4. Benchmarks **Chronos-2** across Target-Only (Model A), Historical Covariates (Model B), and Known-Future Event Covariates (Model C).
5. Provides a 4-page Streamlit MVP for interactive scenario conditioning, historical analogues, and monitoring recommendations.

---

## 2. System Architecture

```mermaid
flowchart LR
    FRED["FRED CSVs (9 Series)"] --> Loader["Monthly Normalizer & PIT Lags"]
    Events["events/event_registry.csv"] --> EvFeat["Point-in-Time Event Features"]
    Loader --> SigVal["Signal Validation (Log-Changes + BH-FDR)"]
    Loader --> Bench["Rolling-Origin Chronos-2 Benchmark (A/B/C)"]
    EvFeat --> Bench
    Bench --> Scenario["Planner Scenario Engine (future_df)"]
    Scenario --> UI["4-Page Streamlit MVP"]
```

---

## 3. Data Sources & Target Definition
| Column | FRED ID | Description | Coverage | Approximated PIT Lag |
|---|---|---|---|---|
| `A32SVS` | `A32SVS` | Manufacturers' Value of Shipments: Fabricated Metal Products (Proxy Target) | `1992-01` – `2026-10` (418m) | 35 days |
| `steel` | `WPU1017` | PPI: Steel Mill Products | `1992-01` – `2026-10` (418m) | 20 days |
| `nickel` | `PNICKUSDM` | Global price of Nickel | `1992-01` – `2026-10` (418m) | 20 days |
| `wti` / `brent` | `DCOILWTICO` / `DCOILBRENTEU` | Crude Oil Prices (monthly average of daily) | `1992-01` – `2026-11` (419m) | 2 days |
| `valve_ppi` | `PCU3329133291` | PPI: Industrial Valve Manufacturing | `2003-12` – `2026-10` (275m) | 20 days |
| `other_valve_ppi` | `PCU332919332919` | PPI: Other Metal Valve & Pipe Fittings | `1992-01` – `2026-10` (418m) | 20 days |
| `inventories` | `A32STI` | Manufacturers' Total Inventories: Fabricated Metal | `1992-01` – `2026-10` (418m) | 35 days |
| `unfilled_orders` | `A32SUO` | Manufacturers' Unfilled Orders: Fabricated Metal | `1992-01` – `2026-10` (418m) | 35 days |

**Nominal-Dollar Inflation Context:**
- `A32SVS` (`1992-01` to `2026-10`): **`+240.48%`** (`13,104` → `44,616` USD M)
- `A32SVS` (`2018-01` to `2026-10`): **`+47.59%`**
- `WPU1017` Steel PPI (`2018-01` to `2026-10`): **`+113.49%`**
- `PCU3329133291` Industrial Valve Manufacturing PPI (`2018-01` to `2026-10`): **`+76.00%`**

---

## 4. Event Registry & Historical Signal Validation
- **Event Registry (`events/event_registry.csv`):** 4 `VERIFIED` events (`EVT-2018-SEC232`, `EVT-2020-COVID`, `EVT-2022-ENERGY`, `EVT-2024-SEC301`) with primary source URLs and separated `first_known_date` vs `effective_start_date`; 1 `UNVERIFIED` gradual episode (`EVT-2021-LOGISTICS`) excluded from backtests.
- **Gate 3 Signal Validation (Monthly Log-Changes + BH-FDR):** `steel` (`r=+0.2307`), `wti` (`+0.2621`), `brent` (`+0.2376`), `inventories` (`+0.2202`), and `unfilled_orders` (`+0.2228`) passed `GO` (`FDR p < 0.0001`); `valve_ppi` received `CONDITIONAL GO`; `nickel` and `other_valve_ppi` received `NO-GO`.

---

## 5. Chronos-2 Model A/B/C Benchmark (9 Origins, 3/6/12M Horizons)
| Horizon | Model | WQL | MASE | MAE (USD M) | 80% Coverage | Bias (%) |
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

- **Model B vs Model A:** Model B improves on Model A across all horizons (`3M: -34.83`, `6M: -62.21`, `12M: -111.32` USD M). The pooled paired-origin bootstrap difference across 3M, 6M, and 12M horizons is **`-86.37` USD M** (`95% CI: [-175.69, -8.52]`).
- **Model C vs Model B:** Model C **has not established a reliable point-forecast improvement** over Model B (`+75.21` USD M pooled, `95% CI: [-80.37, +305.02]`), though it delivers the closest-to-nominal **80% interval calibration** (`77.8%–85.2%`). Model C's interval coverage and scenario conditioning do **not** prove causal tariff effects.

---

## 6. Installation, Execution & Testing

```powershell
cd D:\Project-2

python -m venv .venv
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Reproduce Pipeline (requires network for FRED & Hugging Face `amazon/chronos-2`):**
```powershell
python scripts/build_monthly_dataset.py
python scripts/audit_event_aware_data.py
python scripts/build_event_registry.py
python scripts/run_event_signal_validation.py
python scripts/run_chronos_event_benchmark.py
```

**Run Tests & Launch Streamlit MVP:**
```powershell
# Full local test suite (7 tests; scenario test uses cached amazon/chronos-2)
python -m pytest -v

# Launch 4-page planner MVP
streamlit run app/main.py
```

---

## 7. Project Structure
- `app/` — 4-page Streamlit MVP (`Executive Overview`, `Event Timeline`, `Scenario Lab`, `Forecast Explainability`)
- `src/` — `ingestion/`, `data_quality/`, `events/`, `evaluation/`, `backtesting/`, `scenario_engine/`, `forecasting/`, `causal_inference/`, `utils/`
- `events/event_registry.csv` — Verified & audited historical event registry
- `scripts/` — Reproducible CLI pipeline scripts
- `tests/` — Offline unit tests + Chronos-2 scenario integration test
- `docs/` & `reports/` — Data dictionary, audit reports, and benchmark results

## 8. Limitations, Roadmap & References
- **Limitations:** `A32SVS` is nominal-dollar macro shipments; no ALFRED historical vintages; Scenario Engine produces conditional model responses, not causal elasticities.
- **Roadmap:** Connect ALFRED real-time vintages; expand verified event count; integrate internal ERP demand series.
- **References:** Amazon Science (`amazon/chronos-2`), U.S. Census M3 Survey, Federal Reserve Economic Data (FRED), USTR, Federal Register, WHO, IEA.
- **Contributing & License:** See [CONTRIBUTING.md](CONTRIBUTING.md) and [LICENSE](LICENSE) (MIT).
