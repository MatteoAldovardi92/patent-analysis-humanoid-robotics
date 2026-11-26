# Decision Report — `STEP0-RUN04-PROD` (`2026-11-26`)

> **Feedback Packet Source:** `step0_sector_delimitation/outputs/run_04_freeze/prod/feedback_packet.md`

## 1. Run Summary & Observed Metrics

- **Environment:** `PROD`
- **Script:** `step0_sector_delimitation/scripts/run_04_residual_audit_and_freeze.py`
- **Key Parameters:** `{"residual_labeled": "step0_sector_delimitation/outputs/run_03_semantic_residual/prod/semantic_residual_labeled_matteo.csv", "strategy": "v12_only"}`
- **Observed Metrics:** `{"broad_ci_high": 0.7262, "broad_ci_low": 0.392, "broad_precision": 0.5667, "freeze_strategy": "v12_only", "master_families": 3801, "n_borderline": 16, "n_core": 1, "n_labelled": 30, "n_no": 13, "semantic_residual_added": 0, "strict_ci_high": 0.1667, "strict_ci_low": 0.0059, "strict_precision": 0.0333, "v12_families": 3801}`

## 2. Collaborative Review & Empirical Findings

- **Signal Quality & Precision:** _Pending post-run review._
- **Boundary / Anomaly Diagnostics:** _Pending post-run review._

## 3. Decisions Locked for Next Run

- **Config / Parameter Updates:** _Pending post-run decision._
- **Rationale:** _Pending post-run decision._
- **Next Run Gate:** `[ ] Approved to launch next run`
