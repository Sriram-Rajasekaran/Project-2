# Project-2 GitHub Migration Plan

**Target Repository:** `https://github.com/Sriram-Rajasekaran/Project-2.git`  
**Remote State Verified:** Public (`private: False`), **empty** (`size: 0`, 0 refs).  
**Source Directory:** `D:\Project-2` (standalone working copy separated from `D:\Bray`).

## Safe Migration Strategy
1. Keep `D:\Bray` and its `origin` (`SRIRAM-RSR/bray-demand-intelligence`) and `upstream` (`Sriram-Rajasekaran/retail-demand-forecast`) remotes completely untouched.
2. Initialize `D:\Project-2` as an independent Git repository (`git init -b main`) with `.gitignore` excluding `data/raw/`, `data/processed/`, `data/forecasts/`, `.env`, `*.db`, `*.log`.
3. Create a clean initial commit on `main` (never force-pushing or rewriting history).
4. Add `origin https://github.com/Sriram-Rajasekaran/Project-2.git` inside `D:\Project-2` and push `main` **only after explicit user approval**.
5. Enable branch protection on `main` and invite the collaborator with Write permission via GitHub Settings -> Collaborators.
