# Dataset Readiness & A32SVS Target Audit Report

> **Critical Scope Note:** `A32SVS` is nominal U.S. Census M3 *Manufacturers' Value of Shipments: Fabricated Metal Products* (Millions USD). It is an industrial activity proxy only—NOT Bray valve sales, SKU demand, or physical valve volume.

## 1. Series Inventory & Readiness Status

| series_id       | col_name        | start_date   | end_date   |   obs_count |   missing_in_1992_grid |   missing_pct |   release_lag_days | status                 | notes                                                                                 |
|:----------------|:----------------|:-------------|:-----------|------------:|-----------------------:|--------------:|-------------------:|:-----------------------|:--------------------------------------------------------------------------------------|
| A32SVS          | A32SVS          | 1992-01-01   | 2026-10-01 |         418 |                      0 |          0    |                 35 | READY                  | Full 1992-2026 coverage; approximated PIT lag=35d (no ALFRED vintages)                |
| WPU1017         | steel           | 1992-01-01   | 2026-10-01 |         418 |                      0 |          0    |                 20 | READY                  | Full 1992-2026 coverage; approximated PIT lag=20d (no ALFRED vintages)                |
| PNICKUSDM       | nickel          | 1992-01-01   | 2026-10-01 |         418 |                      0 |          0    |                 20 | READY                  | Full 1992-2026 coverage; approximated PIT lag=20d (no ALFRED vintages)                |
| DCOILWTICO      | wti             | 1992-01-01   | 2026-11-01 |         419 |                      0 |          0    |                  2 | READY                  | Full 1992-2026 coverage; approximated PIT lag=2d (no ALFRED vintages)                 |
| DCOILBRENTEU    | brent           | 1992-01-01   | 2026-11-01 |         419 |                      0 |          0    |                  2 | READY                  | Full 1992-2026 coverage; approximated PIT lag=2d (no ALFRED vintages)                 |
| PCU3329133291   | valve_ppi       | 2003-12-01   | 2026-10-01 |         275 |                    143 |         34.21 |                 20 | READY_WITH_LIMITATIONS | Starts 2003-12-01 (143 missing months vs 1992 A32SVS start); approximated PIT lag=20d |
| PCU332919332919 | other_valve_ppi | 1992-01-01   | 2026-10-01 |         418 |                      0 |          0    |                 20 | READY                  | Full 1992-2026 coverage; approximated PIT lag=20d (no ALFRED vintages)                |
| A32STI          | inventories     | 1992-01-01   | 2026-10-01 |         418 |                      0 |          0    |                 35 | READY                  | Full 1992-2026 coverage; approximated PIT lag=35d (no ALFRED vintages)                |
| A32SUO          | unfilled_orders | 1992-01-01   | 2026-10-01 |         418 |                      0 |          0    |                 35 | READY                  | Full 1992-2026 coverage; approximated PIT lag=35d (no ALFRED vintages)                |

## 2. A32SVS Target Diagnostics (1992–2026)
- **Coverage:** `1992-01-01` to `2026-10-01` (**418** monthly observations, **0** missing).
- **Long-Term Nominal Change:** `13,104` → `44,616` USD M (**+240.5%**).
- **Autocorrelation:** `lag_1=0.9981`, `lag_3=0.9944`, `lag_6=0.9844`, `lag_12=0.9575` (strong persistence).
- **2018 Section 232 Period (2018–2019):** `{'start': '2018-01-01', 'end': '2019-12-01', 'min': 30230.0, 'max': 32198.0, 'mean': 31623.6, 'pct_change_span': 3.69}`
- **2020 COVID Shock (2020):** `{'start': '2020-01-01', 'end': '2020-12-01', 'min': 26378.0, 'max': 31321.0, 'mean': 29670.7, 'pct_change_span': -0.16}`
- **2021 Logistics Period (2021):** `{'start': '2021-01-01', 'end': '2021-12-01', 'min': 31552.0, 'max': 37522.0, 'mean': 34095.6, 'pct_change_span': 18.44}`
- **2022 Commodity/Energy Shock (2022):** `{'start': '2022-01-01', 'end': '2022-12-01', 'min': 37894.0, 'max': 39434.0, 'mean': 38849.5, 'pct_change_span': 3.02}`
- **Nominal vs Price Sensitivity (2018–2026):** `A32SVS nominal = +47.6%`, `Steel PPI = +113.5%`, `Valve PPI = +76.0%`. Nominal shipment growth partly reflects metals/valve price inflation rather than pure physical volume.
- **MoM Outliers (|z| >= 3.0):** `[{'date': '2001-05-01', 'A32SVS': 23238.0, 'pct_chg': 10.368083590596067}, {'date': '2001-06-01', 'A32SVS': 20803.0, 'pct_chg': -10.47852655133833}, {'date': '2004-03-01', 'A32SVS': 21651.0, 'pct_chg': 7.609343936381707}, {'date': '2008-12-01', 'A32SVS': 26248.0, 'pct_chg': -7.1130299384245195}, {'date': '2020-04-01', 'A32SVS': 26378.0, 'pct_chg': -12.32466928139334}, {'date': '2020-06-01', 'A32SVS': 28910.0, 'pct_chg': 6.165766956777197}]`

## 3. Point-in-Time Availability Rule
- Direct FRED CSV endpoints serve the latest revised series without historical ALFRED vintages.
- All historical backtests enforce conservative approximated publication lags (`35` days for Census M3 `A32SVS`/`A32STI`/`A32SUO`, `20` days for BLS/IMF `WPU1017`/`PNICKUSDM`/`PCU*`, `2` days for completed monthly oil averages).