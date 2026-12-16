# Step 3 — Run Decision Report Template (`run_0X_<env>_report.md`)

> **Workflow Rule:** After every Step 3 run, review `step3_present_valuation/outputs/run_0X_.../<env>/feedback_packet.md` together, complete **Sections 2 & 3**, and lock `present_window`, `min_families`, and `clarivate_weights` in `config/pipeline_config.yaml` before launching `Run 0X+1`.

## 1. Run Summary & Observed Metrics
*(Auto-populated on first run from `run_manifest.json`.)*

## 2. Collaborative Review & Empirical Findings
- **Calibration & Robustness:** *(Grant-lag `WINDOW`, `mean` vs. `rrf` rank divergences, LOO Spearman $r_s$ stability)*
- **Mature 22-Indicator Profiles:** *(`Legal Fortresses` vs. `R&D Pioneers`, Claim 1 breadth, `X|I` blocking threats)*

## 3. Decisions Locked for Next Run
- **Config Updates (`config/pipeline_config.yaml`):** *(Locked `present_window`, `min_families`, `clarivate_weights`)*
- **Next Run Gate:** `[ ] Approved to launch next run`
