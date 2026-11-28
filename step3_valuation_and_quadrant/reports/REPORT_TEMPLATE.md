# Step 3 — Run Decision Report Template (`run_0X_<env>_report.md`)

> **Workflow Rule:** After every Step 3 run, review `step3_valuation_and_quadrant/outputs/run_0X_.../<env>/feedback_packet.md` together, complete **Sections 2 & 3**, and lock `present_window`, `min_families`, and weights in `config/pipeline_config.yaml` before launching `Run 0X+1`.

## 1. Run Summary & Observed Metrics
*(Auto-populated on first run from `run_manifest.json`.)*

## 2. Collaborative Review & Empirical Findings
- **Calibration & Robustness:** *(Grant-lag `WINDOW`, `mean` vs. `rrf` rank divergences, LOO Spearman $r_s$ stability)*
- **Vision vs. Execution Profile:** *(Correlation between Present and Future Scores, Startup Watchlist standouts, Claim 1 breadth)*

## 3. Decisions Locked for Next Run
- **Config Updates (`config/pipeline_config.yaml`):** *(Locked `present_window`, `min_families`, `clarivate_weights`, `future_weights`)*
- **Next Run Gate:** `[ ] Approved to launch next run`
