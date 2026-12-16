# Feedback Packet — `STEP0-RUN01-TEST`

- **Date (UTC):** `2026-11-23 14:23 UTC`
- **Environment:** `TEST`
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
| `metric.both` | `10` |
| `metric.cpc_branch` | `11` |
| `metric.ipc_branch` | `12` |
| `metric.ipc_only` | `2` |
| `metric.keyword_only_families_all_classes` | `20` |
| `metric.seed_recall_broad_all` | `0/0` |
| `metric.seed_recall_strict_core` | `0/0` |
| `metric.seeds_not_in_patstat` | `CN114147745A, CN112051741B, EP2347868B1, US12691960B2, CN116551669B, US8924015B2, US7278501B2, EP2017042B1, WO2022247171A1, CN119283031B, JP5468974B2, US8473102B2, JP2008229847A, US12511598B1, CN115503013B` |
| `metric.strict_pi` | `1` |
| `metric.total_in_window` | `13` |
| `metric.total_unfiltered_years` | `13` |
| `metric.truncated_count` | `0` |
| `metric.validation_sample_rows` | `13` |

## 2. Generated Artifacts

- `step0_sector_delimitation/outputs/run_01_query_v12/test/v12_families.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/test/seed_recall_report.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/test/missed_seed_diagnostics.json`
- `step0_sector_delimitation/outputs/run_01_query_v12/test/top_applicants.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/test/known_players_check.csv`
- `step0_sector_delimitation/outputs/run_01_query_v12/test/validation_sample_to_label.csv`

## 3. Empirical Tables & Samples for Review

### 15-Seed Recall Report

| seed | label | in_patstat | found | docdb_family_id |
| :--- | :--- | :--- | :--- | :--- |
| CN114147745A | core | False | False |  |
| CN112051741B | core | False | False |  |
| EP2347868B1 | core | False | False |  |
| US12691960B2 | core | False | False |  |
| CN116551669B | core | False | False |  |
| US8924015B2 | core | False | False |  |
| US7278501B2 | core | False | False |  |
| EP2017042B1 | core | False | False |  |
| WO2022247171A1 | core | False | False |  |
| CN119283031B | core | False | False |  |
| JP5468974B2 | borderline | False | False |  |
| US8473102B2 | borderline | False | False |  |
| JP2008229847A | borderline | False | False |  |
| US12511598B1 | borderline | False | False |  |
| CN115503013B | borderline | False | False |  |

### Known Humanoid Players Check

| player | families |
| :--- | :--- |
| UBTECH | 1 |
| HONDA | 0 |
| SONY | 0 |
| TOYOTA | 0 |
| BOSTON DYNAMICS | 0 |
| AGILITY ROBOTICS | 0 |
| UNITREE | 0 |
| SAMSUNG | 0 |
| SOFTBANK | 0 |
| FIGURE AI | 0 |
| TESLA | 0 |
| XIAOMI | 0 |
| FANUC | 0 |
| SHENZHEN ZHUJI POWER TECHNOLOGY | 0 |
| ZHUJI POWER | 0 |
| ZHIYUAN | 0 |

### Top 20 Applicants

| psn_name | country | families |
| :--- | :--- | :--- |
| JAPAN SCIENCE AND TECHNOLOGY AGENCY | JP | 1 |
| REIL TORSTEN | DE | 1 |
| UNIVERSITY OF OXFORD | GB | 1 |
| REIL, TORSTEN | GB | 1 |
| TMSUK COMPANY | JP | 1 |
| TAKANISHI ATSUO | JP | 1 |
| TAISEI CORPORATION |  | 1 |
| ZHEJIANG UNIVERSITY |  | 1 |
| ZHOU DYLAN T X | US | 1 |
| ZHOU ANDREW H B | US | 1 |
| ZHOU TIGER T G | US | 1 |
| TSINGHUA UNIVERSITY |  | 1 |
| UBTECH ROBOTICS CORPORATION | CN | 1 |
| WUHAN UNIVERSITY OF SCIENCE AND TECHNOLOGY |  | 1 |
| WUHAN UNIVERSITY |  | 1 |
| NANJING YUNSHANG TECHNOLOGY COMPANY |  | 1 |
| LI SHANGQING |  | 1 |
| SHANDONG UNIVERSITY OF SCIENCE AND TECHNOLOGY |  | 1 |

## 4. Decision Checklist Before Next Run

- [ ] Review 15-seed recall and missed-seed diagnostics (e.g., Agility Robotics / Sony ZMP).
- [ ] Distribute `validation_sample_to_label.csv` across the 5-package double-blind split (`make label`).
- [ ] After manual gold-set labelling & adjudication (`make eval-labels`), launch Run 03 Semantic Search.
