# Decision Report — `STEP4-RUN03-PROD` (`2026-12-01`)

> **Feedback Packet Source:** `step4_future_scoring/outputs/run_03_predictive_ml/prod/feedback_packet.md`

## 1. Run Summary & Observed Metrics

- **Environment:** `PROD`
- **Script:** `step4_future_scoring/scripts/run_03_predictive_ml_and_multimodal.py`
- **Key Parameters:** `{"predict_window": [2020, 2025], "primary_firm_aggregation": "top_decile_share", "target_horizon_years": 3, "target_top_quantile": 0.8, "test_window": [2017, 2019], "train_window": [2000, 2016], "transfer_cohort_rows": 6000}`
- **Observed Metrics:** `{"best_pr_auc_lift_vs_random": 1.823, "best_test_pr_auc": 0.3786, "firms_scored_family_b": 16, "predict_recent_rows": 2224, "test_humanoid_rows": 491, "train_humanoid_rows": 1086, "transfer_robotics_rows": 6000, "winning_ml_model": "Random_Forest", "winning_ml_track": "within_cohort_multimodal_sbert"}`

## 2. Collaborative Review & Empirical Findings

- **Signal Quality & Precision:** _Pending post-run review._
- **Boundary / Anomaly Diagnostics:** _Pending post-run review._

## 3. Decisions Locked for Next Run

- **Config / Parameter Updates:** _Pending post-run decision._
- **Rationale:** _Pending post-run decision._
- **Next Run Gate:** `[ ] Approved to launch next run`
