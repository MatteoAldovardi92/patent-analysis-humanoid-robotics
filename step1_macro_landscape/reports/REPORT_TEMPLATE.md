# Step 1 — Run Decision Report Template (`run_0X_<env>_report.md`)

> **Workflow Rule:** After every Step 1 run, review `step1_macro_landscape/outputs/run_0X_.../<env>/feedback_packet.md` together, complete **Sections 2 & 3**, and lock any parameter adjustments in `config/pipeline_config.yaml` before launching `Run 0X+1`.

## 1. Run Summary & Observed Metrics
*(Auto-populated on first run from `run_manifest.json`.)*

## 2. Collaborative Review & Empirical Findings
- **Macro Trend / Mix Signal:** *(Key growth, CPC/WIPO share, geographic, or `BERTopic` insight)*
- **Truncation & Data-Hygiene Audit:** *(EPC Art. 93 cutoff, missing `person_ctry_code` borrowing impact, `B1` abstract handling)*

## 3. Decisions Locked for Next Run
- **Parameter Updates (`config/pipeline_config.yaml`):** *(e.g. `last_complete_year`, `sector_stop_words`, `min_cluster_size`)*
- **Next Run Gate:** `[ ] Approved to launch next run`
