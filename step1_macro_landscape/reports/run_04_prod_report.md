# Decision Report — `STEP1-RUN04-PROD` (`2026-11-29`)

> **Feedback Packet Source:** `step1_macro_landscape/outputs/run_04_epab_bertopic/prod/feedback_packet.md`

## 1. Run Summary & Observed Metrics

- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_04_epab_fulltext_and_bertopic.py`
- **Key Parameters:** `{"include_patstat_abstracts": true, "min_cluster_size": 15, "model_name": "graziasveva93/sbert-adapt-ub", "random_state": 42}`
- **Observed Metrics:** `{"embedding_dim": 384, "ep_documents_with_claims_cached": 166, "max_seq_length": 512, "median_tokens": 235.0, "min_cluster_size_used": 15, "n_documents_encoded": 3767, "n_substantive_topics": 33, "outlier_topic_minus1_share": 0.2463, "truncation_share": 0.0048}`

## 2. Collaborative Review & Empirical Findings

- **Signal Quality & Precision:** _Pending post-run review._
- **Boundary / Anomaly Diagnostics:** _Pending post-run review._

## 3. Decisions Locked for Next Run

- **Config / Parameter Updates:** _Pending post-run decision._
- **Rationale:** _Pending post-run decision._
- **Next Run Gate:** `[ ] Approved to launch next run`
