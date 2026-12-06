# Historical Signal Validation Report (Target: A32SVS)

> **Methodology Note:** Raw level correlations (`pearson_level` ~0.8–0.9) are heavily inflated by common nominal-dollar trends and inflation. Decisions below are based on **monthly log-percentage changes** (`100 * d log`), subperiod stability (pre- vs post-2020), and **Benjamini-Hochberg FDR** correction.

## Best Leading / Contemporaneous Lag per Driver (Log-Changes)

| driver          |   best_leading_lag_m |   pearson_dlog |   spearman_dlog |   fdr_p_dlog |   pearson_level | same_sign_subperiods   | decision       |
|:----------------|---------------------:|---------------:|----------------:|-------------:|----------------:|:-----------------------|:---------------|
| steel           |                    0 |         0.2307 |          0.2303 |       0      |          0.9017 | True                   | GO             |
| nickel          |                    3 |         0.1188 |          0.1396 |       0.0728 |          0.5663 | True                   | NO-GO          |
| wti             |                    0 |         0.2621 |          0.0501 |       0      |          0.7091 | True                   | GO             |
| brent           |                    0 |         0.2376 |          0.0501 |       0      |          0.7153 | True                   | GO             |
| valve_ppi       |                    6 |         0.0532 |          0.096  |       0.7443 |          0.9342 | False                  | CONDITIONAL GO |
| other_valve_ppi |                    0 |         0.073  |          0.0851 |       0.3326 |          0.9696 | True                   | NO-GO          |
| inventories     |                    0 |         0.2202 |          0.1902 |       0      |          0.9798 | True                   | GO             |
| unfilled_orders |                    0 |         0.2228 |          0.2008 |       0      |          0.9641 | True                   | GO             |

## Full Lead/Lag Matrix (Lags -12 to +12)

| driver          |   driver_leads_target_months |   n_obs |   pearson_dlog |   spearman_dlog |   fdr_p_dlog | fdr_significant_05   |
|:----------------|-----------------------------:|--------:|---------------:|----------------:|-------------:|:---------------------|
| steel           |                          -12 |     405 |        -0.2095 |         -0.1142 |       0.0001 | True                 |
| steel           |                           -6 |     411 |         0.0507 |          0.0737 |       0.711  | False                |
| steel           |                           -3 |     414 |         0.1113 |          0.132  |       0.09   | False                |
| steel           |                            0 |     417 |         0.2307 |          0.2303 |       0      | True                 |
| steel           |                            3 |     414 |         0.1438 |          0.1726 |       0.0183 | True                 |
| steel           |                            6 |     411 |         0.0468 |          0.038  |       0.7134 | False                |
| steel           |                           12 |     405 |        -0.0139 |         -0.034  |       0.8733 | False                |
| nickel          |                          -12 |     405 |        -0.0339 |         -0.0581 |       0.7507 | False                |
| nickel          |                           -6 |     411 |        -0.0468 |         -0.0023 |       0.7134 | False                |
| nickel          |                           -3 |     414 |        -0.0056 |         -0.0007 |       0.9255 | False                |
| nickel          |                            0 |     417 |         0.0752 |          0.1005 |       0.3182 | False                |
| nickel          |                            3 |     414 |         0.1188 |          0.1396 |       0.0728 | False                |
| nickel          |                            6 |     411 |         0.0472 |          0.0395 |       0.7134 | False                |
| nickel          |                           12 |     405 |         0.0853 |          0.0358 |       0.2546 | False                |
| wti             |                          -12 |     405 |         0.0096 |         -0.0616 |       0.8784 | False                |
| wti             |                           -6 |     411 |        -0.0406 |          0.0044 |       0.7443 | False                |
| wti             |                           -3 |     414 |         0.0237 |          0.0491 |       0.8164 | False                |
| wti             |                            0 |     417 |         0.2621 |          0.0501 |       0      | True                 |
| wti             |                            3 |     414 |         0.0142 |          0.0248 |       0.8733 | False                |
| wti             |                            6 |     411 |         0.0946 |          0.0618 |       0.1718 | False                |
| wti             |                           12 |     405 |        -0.0109 |          0.0417 |       0.8733 | False                |
| brent           |                          -12 |     405 |        -0.012  |         -0.0838 |       0.8733 | False                |
| brent           |                           -6 |     411 |        -0.0341 |         -0.0047 |       0.7507 | False                |
| brent           |                           -3 |     414 |         0.035  |          0.0522 |       0.7507 | False                |
| brent           |                            0 |     417 |         0.2376 |          0.0501 |       0      | True                 |
| brent           |                            3 |     414 |         0.0306 |          0.0334 |       0.7888 | False                |
| brent           |                            6 |     411 |         0.1164 |          0.0764 |       0.0785 | False                |
| brent           |                           12 |     405 |         0.0222 |          0.0554 |       0.8164 | False                |
| valve_ppi       |                          -12 |     274 |         0.0512 |          0.0937 |       0.7443 | False                |
| valve_ppi       |                           -6 |     274 |         0.1347 |          0.2306 |       0.09   | False                |
| valve_ppi       |                           -3 |     274 |         0.1211 |          0.1883 |       0.1491 | False                |
| valve_ppi       |                            0 |     274 |         0.0429 |          0.0935 |       0.7507 | False                |
| valve_ppi       |                            3 |     271 |        -0.0199 |          0.0335 |       0.8733 | False                |
| valve_ppi       |                            6 |     268 |         0.0532 |          0.096  |       0.7443 | False                |
| valve_ppi       |                           12 |     262 |        -0.0489 |         -0.0783 |       0.7507 | False                |
| other_valve_ppi |                          -12 |     405 |         0.015  |          0.0273 |       0.8733 | False                |
| other_valve_ppi |                           -6 |     411 |         0.0262 |          0.1234 |       0.8164 | False                |
| other_valve_ppi |                           -3 |     414 |         0.0112 |          0.1486 |       0.8733 | False                |
| other_valve_ppi |                            0 |     417 |         0.073  |          0.0851 |       0.3326 | False                |
| other_valve_ppi |                            3 |     414 |        -0.0442 |          0.012  |       0.7391 | False                |
| other_valve_ppi |                            6 |     411 |        -0.023  |         -0.0219 |       0.8164 | False                |
| other_valve_ppi |                           12 |     405 |         0.029  |          0.0163 |       0.8045 | False                |
| inventories     |                          -12 |     405 |        -0.0026 |          0.1415 |       0.9582 | False                |
| inventories     |                           -6 |     411 |         0.248  |          0.2375 |       0      | True                 |
| inventories     |                           -3 |     414 |         0.343  |          0.2581 |       0      | True                 |
| inventories     |                            0 |     417 |         0.2202 |          0.1902 |       0      | True                 |
| inventories     |                            3 |     414 |         0.0797 |          0.1364 |       0.2955 | False                |
| inventories     |                            6 |     411 |         0.0254 |          0.0629 |       0.8164 | False                |
| inventories     |                           12 |     405 |        -0.025  |         -0.0328 |       0.8164 | False                |
| unfilled_orders |                          -12 |     405 |        -0.0164 |          0.0696 |       0.8733 | False                |
| unfilled_orders |                           -6 |     411 |         0.1105 |          0.1797 |       0.09   | False                |
| unfilled_orders |                           -3 |     414 |         0.2408 |          0.235  |       0      | True                 |
| unfilled_orders |                            0 |     417 |         0.2228 |          0.2008 |       0      | True                 |
| unfilled_orders |                            3 |     414 |         0.1428 |          0.1193 |       0.0183 | True                 |
| unfilled_orders |                            6 |     411 |         0.0766 |          0.1209 |       0.3182 | False                |
| unfilled_orders |                           12 |     405 |         0.0348 |          0.0832 |       0.7507 | False                |