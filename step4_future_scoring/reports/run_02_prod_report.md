# Decision Report — `STEP4-RUN02-PROD` (`2026-12-01`)

> **Feedback Packet Source:** `step4_future_scoring/outputs/run_02_econometric_future/prod/feedback_packet.md`

## 1. Run Summary & Observed Metrics

- **Environment:** `PROD`
- **Script:** `step4_future_scoring/scripts/run_02_econometric_and_rule_based_future.py`
- **Key Parameters:** `{"econometric_mature_window": [2005, 2019], "future_window": [2020, 2025], "hot_cpc4_subfields": ["Y02P", "F16H", "F16F"], "min_recent_families": 5, "prior_window": [2015, 2019]}`
- **Observed Metrics:** `{"boutique_startups_watchlist": 67, "expert_vs_econometric_weights_spearman_r": 0.7278, "firms_scored_family_a": 16, "logit_breakthrough_base_rate": 0.212, "logit_mcfadden_pseudo_r2": 0.0786, "n_mature_families": 1349, "ols_within_r2": 0.1718}`

## 2. Collaborative Review & Empirical Findings

- **Signal Quality & Precision:** _Pending post-run review._
- **Boundary / Anomaly Diagnostics:** _Pending post-run review._

## 3. Decisions Locked for Next Run

- **Config / Parameter Updates:** _Pending post-run decision._
- **Rationale:** _Pending post-run decision._
- **Next Run Gate:** `[ ] Approved to launch next run`
