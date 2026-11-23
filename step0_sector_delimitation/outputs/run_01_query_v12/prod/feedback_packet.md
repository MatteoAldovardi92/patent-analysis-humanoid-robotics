# Feedback Packet — `STEP0-RUN01-PROD`

- **Date (UTC):** `2026-11-23 14:33 UTC`
- **Environment:** `PROD`
- **Script:** `step0_sector_delimitation/scripts/run_01_query_v12_extraction.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.keywords` | `['humanoid', 'biped', 'anthropomorphic', 'two-legged', 'two-leg']` |
| `param.prefixes` | `['B25J', 'B62D57/032']` |
| `param.strict_pi` | `True` |
| `param.truncated_from` | `2023` |
| `param.year_max` | `2025` |
| `param.year_min` | `2000` |
| `metric.both` | `2926` |
| `metric.cpc_branch` | `2965` |
| `metric.ipc_branch` | `4189` |
| `metric.ipc_only` | `1263` |
| `metric.keyword_only_families_all_classes` | `7765` |
| `metric.seed_recall_broad_all` | `11/15` |
| `metric.seed_recall_strict_core` | `8/10` |
| `metric.seeds_not_in_patstat` | `none` |
| `metric.strict_pi` | `1` |
| `metric.total_in_window` | `3801` |
| `metric.total_unfiltered_years` | `4228` |
| `metric.truncated_count` | `1701` |
| `metric.validation_sample_rows` | `100` |

## 2. Generated Artifacts

- `step0_sector_delimitation/outputs/run_01_query_v12/prod/v12_families.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/seed_recall_report.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/missed_seed_diagnostics.json`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/top_applicants.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/known_players_check.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/validation_sample_to_label.csv`

## 3. Empirical Tables & Samples for Review

### 15-Seed Recall Report

| seed | label | in_patstat | found | docdb_family_id |
| :--- | :--- | :--- | :--- | :--- |
| CN114147745A | core | True | True | 80451274 |
| CN112051741B | core | True | True | 73604435 |
| EP2347868B1 | core | True | True | 43859720 |
| US12691960B2 | core | True | True | 89715935 |
| CN116551669B | core | True | True | 87488634 |
| US8924015B2 | core | True | True | 43731335 |
| US7278501B2 | core | True | False | 19065435 |
| EP2017042B1 | core | True | False | 18826038 |
| WO2022247171A1 | core | True | True | 77376052 |
| CN119283031B | core | True | True | 94165314 |
| JP5468974B2 | borderline | True | True | 45040758 |
| US8473102B2 | borderline | True | False | 43010835 |
| JP2008229847A | borderline | True | False | 39903231 |
| US12511598B1 | borderline | True | True | 98263358 |
| CN115503013B | borderline | True | True | 84510225 |

### Known Humanoid Players Check

| player | families |
| :--- | :--- |
| UBTECH | 119 |
| HONDA | 113 |
| SHENZHEN ZHUJI POWER TECHNOLOGY | 67 |
| ZHUJI POWER | 67 |
| FIGURE AI | 51 |
| SOFTBANK | 44 |
| SAMSUNG | 34 |
| TOYOTA | 34 |
| SONY | 20 |
| ZHIYUAN | 15 |
| XIAOMI | 9 |
| BOSTON DYNAMICS | 3 |
| UNITREE | 3 |
| AGILITY ROBOTICS | 0 |
| TESLA | 0 |
| FANUC | 0 |

### Top 20 Applicants

| psn_name | country | families |
| :--- | :--- | :--- |
| UBTECH ROBOTICS CORPORATION | CN | 114 |
| HONDA MOTOR COMPANY | US | 112 |
| TSINGHUA UNIVERSITY | CN | 108 |
| HARBIN INSTITUTE OF TECHNOLOGY | CN | 97 |
| BEIJING INSTITUTE OF TECHNOLOGY | CN | 84 |
| SHANGHAI FOURIER INTELLIGENT TECHNOLOGY COMPANY |  | 75 |
| SHENZHEN ZHUJI POWER TECHNOLOGY CO., LTD. |  | 67 |
| ZHEJIANG UNIVERSITY | CN | 67 |
| GUANGZHOU LIGONG INDUSTRIAL COMPANY |  | 63 |
| HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY | CN | 50 |
| CHINESE ACADEMY OF SCIENCES | CN | 45 |
| FIGURE AI INC. | US | 44 |
| CHANGZHOU UNIVERSITY |  | 42 |
| ZHEJIANG LAB | CN | 39 |
| TOYOTA MOTOR CORPORATION | JP | 34 |
| ALDEBARAN ROBOTICS | FR | 34 |
| SAMSUNG ELECTRONICS COMPANY | KR | 34 |
| SOUTH CHINA UNIVERSITY OF TECHNOLOGY |  | 32 |
| JIAXING UNIVERSITY |  | 29 |
| TIANJIN UNIVERSITY |  | 29 |

_Showing first 20 of 30 rows (see CSV for full table)._

## 4. Decision Checklist Before Next Run

- [ ] Review 15-seed recall and missed-seed diagnostics (e.g., Agility Robotics / Sony ZMP).
- [ ] Distribute `validation_sample_to_label.csv` across the 5-package double-blind split (`make label`).
- [ ] After manual gold-set labelling & adjudication (`make eval-labels`), launch Run 03 Semantic Search.
