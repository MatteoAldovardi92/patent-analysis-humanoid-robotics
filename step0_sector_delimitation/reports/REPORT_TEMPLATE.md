# Step 0 — Run Decision Report Template (`run_0X_<env>_report.md`)

> **Workflow Rule:** After every run, review `outputs/run_0X_.../<env>/feedback_packet.md` together, complete **Sections 3 & 4** below, and apply any agreed configuration changes before launching `Run 0X+1`.

## 1. Run Metadata & Observed Metrics
*(Auto-populated by the launcher script from `run_manifest.json`.)*

## 2. Key Empirical Tables & Diagnostics
*(Auto-populated summary tables / top samples from the run.)*

## 3. Collaborative Review & Analytical Findings
- **Signal Quality / Precision Observations:** *(What worked cleanly vs. what pulled noise?)*
- **Anomalies / Boundary Findings:** *(e.g., `A61H 3/` medical rehab overlap, quadruped vs. biped mix, truncation, cosine floor)*
- **Coverage / Recall Insights:** *(Any attorney euphemisms or missing CPC subgroups discovered?)*

## 4. Decisions Locked for Next Run (`Run 0X+1`)
- **Config / Parameter Changes:** *(Exact edits to `config/sector_config.yaml` or `config/focal_patents.yaml`)*
- **Rationale:** *(Why these changes follow from the empirical evidence above)*
- **Go / No-Go Gate:** `[ ] Ready to launch Run 0X+1` | `[ ] Re-run current stage with updated parameters`
