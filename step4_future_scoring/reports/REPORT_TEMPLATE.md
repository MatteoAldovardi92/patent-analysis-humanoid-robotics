# Step 4 — Run Decision Report Template (`run_0X_<env>_report.md`)

> **Workflow Rule:** After every Step 4 run, review `step4_future_scoring/outputs/run_0X_.../<env>/feedback_packet.md` together, complete **Sections 2 & 3**, and verify `config/pipeline_config.yaml` (`step4`) before launching `Run 0X+1`.

## 1. Run Summary & Observed Metrics
*(Auto-populated on first run from `run_manifest.json`.)*

## 2. Collaborative Review & Empirical Findings
- **Zero-Leakage & Feature Signal:** *(Single-pass `NR` novelty share, hot `cpc4` subfields, econometric $t$-stats / Odds Ratios)*
- **Econometric vs. Predictive ML Comparison:** *(Held-out `PR-AUC` & `Lift@K`, transfer learning gain, firm aggregation sensitivity, Vision-Execution correlation)*

## 3. Decisions Locked for Next Run
- **Config Updates (`config/pipeline_config.yaml`):** *(Locked `future_window`, `future_weights`, `primary_firm_aggregation`, `consensus_future_blend`)*
- **Next Run Gate:** `[ ] Approved to launch next run`
