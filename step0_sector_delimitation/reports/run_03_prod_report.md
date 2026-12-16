# Decision Report — `STEP0-RUN03-PROD` (`2026-11-25`)

> **Feedback Packet Source:** `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/feedback_packet.md`

## 1. Run Summary & Observed Metrics

- **Environment:** `PROD`
- **Script:** `step0_sector_delimitation/scripts/run_03_semantic_search_residual.py`
- **Key Parameters:** `{"gold_csv": "step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo.csv", "model_name": "graziasveva93/sbert-adapt-ub", "threshold_core_quantile": 0.25, "top_k_focal": 3}`
- **Observed Metrics:** `{"calibrated_theta": 0.8951, "candidate_pool_outside_v12": 6251, "gold_core_rows": 28, "gold_labelled_rows": 100, "gold_truncation_share": 0.01, "hybrid_seed_recall_broad_all": "15/15", "hybrid_seed_recall_strict_core": "10/10", "residual_audit_sample_rows": 30, "sbert_logreg_roc_auc": 0.5287, "sbert_topk_roc_auc": 0.602, "semantic_residual_families": 1723, "v12_families": 4228}`

## 2. Collaborative Review & Empirical Findings

- **Signal Quality & Precision:** _Pending post-run review._
- **Boundary / Anomaly Diagnostics:** _Pending post-run review._

## 3. Decisions Locked for Next Run

- **Config / Parameter Updates:** _Pending post-run decision._
- **Rationale:** _Pending post-run decision._
- **Next Run Gate:** `[ ] Approved to launch next run`
