# Feedback Packet — `STEP0-RUN01-PROD`

- **Date (UTC):** `2026-12-12 18:48 UTC`
- **Environment:** `PROD`
- **Script:** `step0_sector_delimitation/scripts/run_01_query_v12_extraction.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.expansion_blocks` | `['zmp_stability', 'biped_upper_anatomy']` |
| `param.keywords` | `['humanoid', 'biped', 'anthropomorphic', 'two-legged', 'two-leg']` |
| `param.prefixes` | `['B25J', 'B62D57/032']` |
| `param.query_version` | `v2.0` |
| `param.strict_pi` | `True` |
| `param.truncated_from` | `2023` |
| `param.year_max` | `2025` |
| `param.year_min` | `2000` |
| `metric.both` | `3069` |
| `metric.cpc_branch` | `3140` |
| `metric.delta_audit_sample_rows` | `30` |
| `metric.delta_block_biped_upper_anatomy` | `97` |
| `metric.delta_block_zmp_stability` | `144` |
| `metric.ipc_branch` | `4411` |
| `metric.ipc_only` | `1342` |
| `metric.keyword_only_families_all_classes` | `38037` |
| `metric.seed_recall_broad_all` | `13/15` |
| `metric.seed_recall_strict_core` | `9/10` |
| `metric.seeds_not_in_patstat` | `none` |
| `metric.strict_pi` | `1` |
| `metric.total_in_window` | `4036` |
| `metric.total_unfiltered_years` | `4482` |
| `metric.truncated_count` | `1729` |
| `metric.v12_baseline_in_window` | `3801` |
| `metric.v20_delta_in_window` | `235` |
| `metric.validation_sample_rows` | `100` |

## 2. Generated Artifacts

- `step0_sector_delimitation/outputs/run_01_query_v12/prod/v12_families.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/seed_recall_report.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/missed_seed_diagnostics.json`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/top_applicants.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/known_players_check.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/validation_sample_to_label.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/prod/delta_v20_to_label.csv`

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
| EP2017042B1 | core | True | True | 18826038 |
| WO2022247171A1 | core | True | True | 77376052 |
| CN119283031B | core | True | True | 94165314 |
| JP5468974B2 | borderline | True | True | 45040758 |
| US8473102B2 | borderline | True | False | 43010835 |
| JP2008229847A | borderline | True | True | 39903231 |
| US12511598B1 | borderline | True | True | 98263358 |
| CN115503013B | borderline | True | True | 84510225 |

### Known Humanoid Players Check

| player | families |
| :--- | :--- |
| HONDA | 148 |
| UBTECH | 139 |
| SHENZHEN ZHUJI POWER TECHNOLOGY | 67 |
| ZHUJI POWER | 67 |
| TOYOTA | 63 |
| SAMSUNG | 51 |
| FIGURE AI | 51 |
| SONY | 49 |
| SOFTBANK | 44 |
| ZHIYUAN | 15 |
| XIAOMI | 10 |
| YUSHU TECHNOLOGY | 5 |
| HANGZHOU YUSHU | 5 |
| BOSTON DYNAMICS | 4 |
| UNITREE | 3 |
| AGILITY ROBOTICS | 1 |
| TESLA | 1 |
| FANUC | 0 |
| HALODI | 0 |
| 1X TECHNOLOGIES | 0 |

### Top 20 Applicants

| psn_name | country | families |
| :--- | :--- | :--- |
| HONDA MOTOR COMPANY | US | 146 |
| UBTECH ROBOTICS CORPORATION | CN | 134 |
| TSINGHUA UNIVERSITY | CN | 109 |
| HARBIN INSTITUTE OF TECHNOLOGY | CN | 97 |
| BEIJING INSTITUTE OF TECHNOLOGY | CN | 85 |
| SHANGHAI FOURIER INTELLIGENT TECHNOLOGY COMPANY |  | 75 |
| ZHEJIANG UNIVERSITY | CN | 69 |
| SHENZHEN ZHUJI POWER TECHNOLOGY CO., LTD. |  | 67 |
| GUANGZHOU LIGONG INDUSTRIAL COMPANY |  | 63 |
| TOYOTA MOTOR CORPORATION | JP | 62 |
| HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY | CN | 52 |
| SAMSUNG ELECTRONICS COMPANY | KR | 51 |
| CHINESE ACADEMY OF SCIENCES | CN | 47 |
| SONY CORPORATION | JP | 47 |
| FIGURE AI INC. | US | 44 |
| CHANGZHOU UNIVERSITY |  | 42 |
| ZHEJIANG LAB | CN | 39 |
| ALDEBARAN ROBOTICS | FR | 34 |
| SOUTH CHINA UNIVERSITY OF TECHNOLOGY |  | 32 |
| JIAXING UNIVERSITY |  | 29 |

_Showing first 20 of 30 rows (see CSV for full table)._

## 4. Decision Checklist Before Next Run

- [ ] Review 15-seed recall (expect Sony EP2017042B1 recovered via ZMP) and missed-seed diagnostics.
- [ ] Label the 30-family Query v2.0 delta audit (`delta_v20_to_label.csv`) to verify expansion precision.
- [ ] Launch upgraded Run 03 Contrastive Semantic Residual (`make step0-run03 ENV=PROD`).
