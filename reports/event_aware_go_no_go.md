# Event-Aware Chronos-2 Go / No-Go Checkpoint

## Covariate Decisions

| driver          | decision       | rationale                                                                                         |
|:----------------|:---------------|:--------------------------------------------------------------------------------------------------|
| steel           | GO             | Passes |r|>=0.20 screening & BH-FDR on log-changes at lag=0m (r=+0.231, same sign pre/post 2020). |
| nickel          | NO-GO          | Weak log-change correlation at leading lags (best r=+0.119 at lag=3m, FDR p=0.0728).              |
| wti             | GO             | Passes |r|>=0.20 screening & BH-FDR on log-changes at lag=0m (r=+0.262, same sign pre/post 2020). |
| brent           | GO             | Passes |r|>=0.20 screening & BH-FDR on log-changes at lag=0m (r=+0.238, same sign pre/post 2020). |
| valve_ppi       | CONDITIONAL GO | Starts 2003-12 (143 missing pre-2003 months); best non-negative lag=6m (r=+0.053).                |
| other_valve_ppi | NO-GO          | Weak log-change correlation at leading lags (best r=+0.073 at lag=0m, FDR p=0.3326).              |
| inventories     | GO             | Passes |r|>=0.20 screening & BH-FDR on log-changes at lag=0m (r=+0.220, same sign pre/post 2020). |
| unfilled_orders | GO             | Passes |r|>=0.20 screening & BH-FDR on log-changes at lag=0m (r=+0.223, same sign pre/post 2020). |

## Overall Experiment Gate Decision
- **Model A (Target-Only Chronos-2):** **GO** (mandatory baseline).
- **Model B (Historical Covariates):** **CONDITIONAL GO** — test validated/conditional covariates with strict point-in-time lags (`release_lag_days`) in rolling-origin ablation against Model A.
- **Model C (Historical + Known-Future Verified Events):** **CONDITIONAL GO** — test verified discrete events (`VERIFIED` only, `first_known_date <= origin`) in Model C ablation; if Model C does not beat Model A/B, report honestly.