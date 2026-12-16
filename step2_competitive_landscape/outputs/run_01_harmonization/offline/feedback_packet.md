# Feedback Packet — `STEP2-RUN01-OFFLINE`

- **Date (UTC):** `2026-12-13 14:03 UTC`
- **Environment:** `OFFLINE`
- **Script:** `step2_competitive_landscape/scripts/run_01_applicant_harmonization.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.groups_rules` | `20` |
| `param.last_complete_year` | `2022` |
| `param.method` | `cleanco` |
| `metric.gold_cleanco_f1` | `0.0051` |
| `metric.name_cleaning_method` | `cleanco` |
| `metric.verified_groups_rules_count` | `20` |

## 2. Generated Artifacts

- `step2_competitive_landscape/outputs/run_01_harmonization/offline/patstat_500_gold_benchmark.csv`

## 3. Empirical Tables & Samples for Review

### `PATSTAT_500` Entity Harmonization Benchmark (`T11`)

| method | true_groups | groups_found | precision | recall | F1 | v_measure |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Raw PATSTAT string (upper) | 481 | 3192 | 1.0 | 0.0 | 0.0 | 0.7449 |
| Method A: Legal-form dictionary (`T11`) | 481 | 3010 | 0.9952 | 0.0022 | 0.0045 | 0.7496 |
| Method B: `cleanco` + dictionary (`T11`) | 481 | 2993 | 0.9958 | 0.0026 | 0.0051 | 0.7502 |
| Method B + Verified `groups_map.yaml` | 481 | 2795 | 0.8551 | 0.0657 | 0.1221 | 0.7632 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `top_200_assignees_for_groups_review.csv` for split corporate parents/subsidiaries or Chinese/English aliases.
- [ ] Add verified parent -> regex rules to `config/groups_map.yaml` and re-run `make step2-run01 ENV=PROD CACHE=1` to audit merges.
- [ ] Once `merged_subsidiary_variants_audit.csv` has zero false-positive merges, launch Step 2 Run 02 (`make step2-run02 ENV=PROD`).
