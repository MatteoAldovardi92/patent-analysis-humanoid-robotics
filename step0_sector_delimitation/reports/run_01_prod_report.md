# Decision Report — `STEP0-RUN01-PROD` (`2026-11-23`)

> **Feedback Packet Source:** `step0_sector_delimitation/outputs/run_01_query_v12/prod/feedback_packet.md`

## 1. Run Summary & Observed Metrics

- **Environment:** `PROD`
- **Script:** `step0_sector_delimitation/scripts/run_01_query_v12_extraction.py`
- **Key Parameters:** `{"keywords": ["humanoid", "biped", "anthropomorphic", "two-legged", "two-leg"], "prefixes": ["B25J", "B62D57/032"], "strict_pi": true, "truncated_from": 2023, "year_max": 2025, "year_min": 2000}`
- **Observed Metrics:** `{"both": 2926, "cpc_branch": 2965, "ipc_branch": 4189, "ipc_only": 1263, "keyword_only_families_all_classes": 7765, "seed_recall_broad_all": "11/15", "seed_recall_strict_core": "8/10", "seeds_not_in_patstat": "none", "strict_pi": 1, "total_in_window": 3801, "total_unfiltered_years": 4228, "truncated_count": 1701, "validation_sample_rows": 100}`

## 2. Collaborative Review & Empirical Findings

- **Signal Quality & Precision:** _Pending post-run review._
- **Boundary / Anomaly Diagnostics:** _Pending post-run review._

## 3. Decisions Locked for Next Run

- **Config / Parameter Updates:** _Pending post-run decision._
- **Rationale:** _Pending post-run decision._
- **Next Run Gate:** `[ ] Approved to launch next run`
