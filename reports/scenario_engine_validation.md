# Scenario Engine Validation Report

## Test Scenario: Hypothetical 15% Steel Import Tariff (Effective 2027-01-01, 6-Month Horizon)

| date                |   baseline_p10 |   baseline_p50 |   baseline_p90 |   scenario_p10 |   scenario_p50 |   scenario_p90 |   diff_p50 |   width_change |
|:--------------------|---------------:|---------------:|---------------:|---------------:|---------------:|---------------:|-----------:|---------------:|
| 2026-11-01 00:00:00 |        44612.2 |        45280.4 |        45737.1 |        44596.9 |        45196.8 |        45576.3 |  -83.6797  |       -145.605 |
| 2026-12-01 00:00:00 |        44275.3 |        45326.7 |        45954.2 |        44493.9 |        45307.5 |        45834.4 |  -19.2344  |       -338.309 |
| 2027-01-01 00:00:00 |        43975.7 |        45397.9 |        46316.4 |        44275.6 |        45399   |        46159.4 |    1.13281 |       -456.949 |
| 2027-02-01 00:00:00 |        43931.6 |        45427   |        46716.9 |        44293.8 |        45464.4 |        46495.4 |   37.4805  |       -583.703 |
| 2027-03-01 00:00:00 |        43489.2 |        45467.5 |        47141.5 |        43977.5 |        45579.6 |        46943.7 |  112.012   |       -686.184 |
| 2027-04-01 00:00:00 |        43077.4 |        45375.8 |        47280.6 |        43787.6 |        45568.7 |        47118.3 |  192.875   |       -872.477 |

## Validation Notes
- Baseline and scenario forecasts are generated cleanly via Chronos-2 uture_df without hardcoded percentage multipliers.
- Historical analogues and monitoring recommendations are retrieved from events/event_registry.csv and Gate 3 validated FRED indicators.