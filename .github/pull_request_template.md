## Summary
<!-- Describe what this PR changes and why. -->

## Type of Change
- [ ] Data ingestion / point-in-time availability
- [ ] Event registry / verification
- [ ] Chronos-2 forecasting / backtesting
- [ ] Scenario engine / Streamlit MVP
- [ ] Documentation / tests

## Checklist
- [ ] `python -m pytest -v` passes locally
- [ ] No `.env`, API keys, or confidential data included
- [ ] Point-in-time availability (`first_known_date`, `release_lag_days`) preserved
- [ ] `A32SVS` proxy caveat and non-causal scenario framing respected
