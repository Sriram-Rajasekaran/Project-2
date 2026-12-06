# Event-Aware Chronos-2 MVP — Data Dictionary & Point-in-Time Rules

| Column | Source Series | Description | Units | Seasonal Adj. | Release Lag (Days) | PIT Rule |
|---|---|---|---|---|---|---|
| `date` | Calendar | Month-start timestamp (`YYYY-MM-01`) | ISO Date | — | — | Aligned month-start |
| `A32SVS` | FRED `A32SVS` | Manufacturers' Value of Shipments: Fabricated Metal Products (Proxy target ONLY) | Millions USD (Nominal) | SA | 35 | Available at origin `t` only if `month_end + 35d <= origin` |
| `steel` | FRED `WPU1017` | PPI: Steel Mill Products | Index 1982=100 | NSA | 20 | Approximated lag 20d |
| `nickel` | FRED `PNICKUSDM` | Global price of Nickel | USD / Metric Ton | NSA | 20 | Approximated lag 20d |
| `wti` | FRED `DCOILWTICO` | Crude Oil Prices: WTI (monthly mean of daily) | USD / Barrel | NSA | 2 | Approximated lag 2d after month-end |
| `brent` | FRED `DCOILBRENTEU` | Crude Oil Prices: Brent Europe (monthly mean of daily) | USD / Barrel | NSA | 2 | Approximated lag 2d after month-end |
| `valve_ppi` | FRED `PCU3329133291` | PPI: Industrial Valve Manufacturing (starts `2003-12-01`) | Index Dec 2003=100 | NSA | 20 | Approximated lag 20d |
| `other_valve_ppi` | FRED `PCU332919332919` | PPI: Other Metal Valve & Pipe Fittings | Index Dec 1982=100 | NSA | 20 | Approximated lag 20d |
| `inventories` | FRED `A32STI` | Manufacturers' Total Inventories: Fabricated Metal | Millions USD (Nominal) | SA | 35 | Approximated lag 35d |
| `unfilled_orders` | FRED `A32SUO` | Manufacturers' Unfilled Orders: Fabricated Metal | Millions USD (Nominal) | SA | 35 | Approximated lag 35d |
