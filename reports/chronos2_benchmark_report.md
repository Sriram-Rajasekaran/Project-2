# Chronos-2 Event-Aware Monthly Benchmark Report (Target: A32SVS)

- **Checkpoint:** `amazon/chronos-2` on `cpu` (`context_length=240`)
- **Origins (9):** 2017-07-01, 2018-04-01, 2019-04-01, 2020-04-01, 2021-04-01, 2022-04-01, 2023-04-01, 2024-06-01, 2025-04-01
- **Model B Past-Only Covariates:** steel, wti, brent, inventories, unfilled_orders
- **Model C Known-Future Event Covariates:** event_active, event_severity, tariff_rate_pct

## Model Leaderboard by Forecast Horizon

|   horizon | model_name            |     wql |   mase |     mae |    rmse |   coverage_80 |   mean_interval_width |   pct_bias |   n_origins |
|----------:|:----------------------|--------:|-------:|--------:|--------:|--------------:|----------------------:|-----------:|------------:|
|         3 | Chronos2_HistCov_B    | 0.01045 | 1.5295 |  460.5  |  948.89 |        0.7037 |               1257.22 |      -0.03 |           9 |
|         3 | Chronos2_EventAware_C | 0.01082 | 1.6797 |  511.8  |  964.29 |        0.8519 |               1463.16 |       0.52 |           9 |
|         3 | Chronos2_TargetOnly_A | 0.012   | 1.6388 |  495.33 |  969.36 |        0.6296 |               1175.34 |       0.07 |           9 |
|         3 | Naive                 | 0.01426 | 1.7647 |  535    | 1047.98 |        0.8148 |               2536.33 |      -0.15 |           9 |
|         3 | MovingAverage6M       | 0.01885 | 3.1101 |  956.72 | 1499.23 |        0.7778 |               2536.33 |      -1.04 |           9 |
|         3 | SeasonalNaive         | 0.04224 | 6.5709 | 2039.93 | 2919.81 |        0.2222 |               2536.33 |      -4.19 |           9 |
|         6 | Chronos2_HistCov_B    | 0.01357 | 2.0736 |  627.46 | 1035.07 |        0.7037 |               1831.12 |      -0.48 |           9 |
|         6 | Chronos2_EventAware_C | 0.01406 | 2.2081 |  674.1  | 1043.68 |        0.8148 |               2205.73 |       0.05 |           9 |
|         6 | Chronos2_TargetOnly_A | 0.01636 | 2.2728 |  689.67 | 1091.49 |        0.6111 |               1670.5  |      -0.42 |           9 |
|         6 | Naive                 | 0.01907 | 2.5733 |  783.61 | 1220.89 |        0.7778 |               3312.99 |      -0.7  |           9 |
|         6 | MovingAverage6M       | 0.02389 | 3.9338 | 1209.59 | 1729.48 |        0.7593 |               3312.99 |      -1.58 |           9 |
|         6 | SeasonalNaive         | 0.04159 | 6.9219 | 2146.15 | 2973.4  |        0.3519 |               3312.99 |      -4.23 |           9 |
|        12 | Chronos2_HistCov_B    | 0.02055 | 3.2088 |  985.17 | 1478.01 |        0.6852 |               2945.6  |      -1.78 |           9 |
|        12 | Chronos2_EventAware_C | 0.02125 | 3.5011 | 1080.64 | 1519.56 |        0.7778 |               3686.27 |      -1.35 |           9 |
|        12 | Naive                 | 0.02477 | 3.7548 | 1154.6  | 1691.95 |        0.7593 |               4473.01 |      -2.2  |           9 |
|        12 | Chronos2_TargetOnly_A | 0.02603 | 3.5661 | 1096.49 | 1642.21 |        0.6389 |               2688.69 |      -1.75 |           9 |
|        12 | MovingAverage6M       | 0.02946 | 5.0748 | 1568.23 | 2192.87 |        0.713  |               4473.01 |      -3.06 |           9 |
|        12 | SeasonalNaive         | 0.03841 | 6.6328 | 2055.56 | 2794.21 |        0.5185 |               4473.01 |      -4.37 |           9 |

## Paired Origin Bootstrap Comparisons (Mean MAE Difference, Negative = Improvement)
- **Model B vs Model A:** `{'n_origins': 9, 'mean_diff_b_minus_a': -86.37, 'ci_95_low': -175.69, 'ci_95_high': -8.52}`
- **Model C vs Model B:** `{'n_origins': 9, 'mean_diff_b_minus_a': 75.21, 'ci_95_low': -80.37, 'ci_95_high': 305.02}`
- **Model C vs Model A:** `{'n_origins': 9, 'mean_diff_b_minus_a': -11.15, 'ci_95_low': -218.6, 'ci_95_high': 224.29}`