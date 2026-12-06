# Contributing to Event-Aware Demand Forecasting with Chronos-2

## Branching & Pull Request Workflow

- **`main` is protected:** No direct pushes to `main`.
- Create focused feature branches from `main`:
  - `feature/data-quality`
  - `feature/event-registry`
  - `feature/chronos-benchmark`
  - `feature/scenario-engine`
  - `feature/streamlit-dashboard`
- All changes must be submitted via Pull Request and pass `python -m pytest -v` before merging.
- Collaborator contributions require at least one review approval.
- **Never** commit `.env`, API keys, tokens, or confidential/proprietary industrial ERP data.
- Keep commits focused and descriptive.
