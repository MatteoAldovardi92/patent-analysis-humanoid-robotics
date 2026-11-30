# Feedback Packet — `STEP2-RUN01-PROD`

- **Date (UTC):** `2026-11-30 09:07 UTC`
- **Environment:** `PROD`
- **Script:** `step2_competitive_landscape/scripts/run_01_applicant_harmonization.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.groups_rules` | `20` |
| `param.last_complete_year` | `2022` |
| `param.method` | `cleanco` |
| `metric.consolidated_applicants` | `1836` |
| `metric.consolidated_firms_company` | `516` |
| `metric.gold_cleanco_f1` | `None` |
| `metric.merged_multi_variant_groups` | `44` |
| `metric.name_cleaning_method` | `cleanco` |
| `metric.raw_distinct_psn_names` | `1909` |
| `metric.verified_groups_rules_count` | `20` |

## 2. Generated Artifacts

- `step2_competitive_landscape/outputs/run_01_harmonization/prod/patstat_500_gold_benchmark.csv`
- `step2_competitive_landscape/outputs/run_01_harmonization/prod/raw_sector_applicants.csv`
- `step2_competitive_landscape/outputs/run_01_harmonization/prod/harmonized_applicant_family_links.csv`
- `step2_competitive_landscape/outputs/run_01_harmonization/prod/merged_subsidiary_variants_audit.csv`
- `step2_competitive_landscape/outputs/run_01_harmonization/prod/institutional_sector_breakdown.csv`
- `step2_competitive_landscape/outputs/run_01_harmonization/prod/top_200_assignees_for_groups_review.csv`

## 3. Empirical Tables & Samples for Review

### `PATSTAT_500` Entity Harmonization Benchmark (`T11`)

_No rows returned._

### Institutional Sector Breakdown (`psn_sector`, Complete Years)

| type | consolidated_applicants | family_ownership_links | distinct_families |
| :--- | :--- | :--- | :--- |
| firm | 379 | 931 | 869 |
| university | 226 | 876 | 866 |
| individual | 465 | 758 | 337 |
| unknown | 124 | 192 | 173 |
| government / non-profit | 51 | 127 | 119 |

### Top 30 Consolidated Assignees (Review for `config/groups_map.yaml`)

| applicant | type | ctry | families_all_years | first_year | last_year |
| :--- | :--- | :--- | :--- | :--- | :--- |
| UBTECH ROBOTICS | firm | CN | 119 | 2016 | 2025 |
| TSINGHUA UNIVERSITY | university | CN | 107 | 2001 | 2025 |
| FOURIER INTELLIGENCE | firm | CN | 91 | 2023 | 2025 |
| HARBIN INSTITUTE OF TECHNOLOGY | university | CN | 90 | 2004 | 2025 |
| BEIJING INSTITUTE OF TECHNOLOGY | university | CN | 78 | 2005 | 2025 |
| HONDA | firm | JP | 76 | 2000 | 2019 |
| ZHEJIANG UNIVERSITY | university | CN | 62 | 2009 | 2025 |
| LIMX DYNAMICS (ZHUJI POWER) | unknown |  | 58 | 2023 | 2025 |
| GUANGZHOU LIGONG INDUSTRIAL | firm |  | 55 | 2024 | 2025 |
| FIGURE AI | unknown | US | 51 | 2023 | 2025 |
| SOFTBANK / ALDEBARAN | firm | FR | 50 | 2008 | 2025 |
| CHANGZHOU UNIVERSITY | university |  | 42 | 2015 | 2025 |
| CHINESE ACADEMY OF SCIENCES | university | CN | 40 | 2007 | 2025 |
| ZHEJIANG LAB | unknown | CN | 39 | 2019 | 2024 |
| HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY | university | CN | 39 | 2006 | 2025 |
| TOYOTA | firm | JP | 34 | 2002 | 2022 |
| SAMSUNG | firm | KR | 34 | 2001 | 2024 |
| JIAXING UNIVERSITY | university |  | 29 | 2017 | 2025 |
| SOUTH CHINA UNIVERSITY OF TECHNOLOGY | university |  | 29 | 2008 | 2025 |
| SHANGHAI UNIVERSITY | university |  | 28 | 2009 | 2025 |
| RENXING ROBOT SHANGHAI | unknown |  | 27 | 2025 | 2025 |
| BEIJING UNIVERSITY OF TECHNOLOGY | university | CN | 27 | 2011 | 2025 |
| KAWADA INDUSTRIES | firm | JP | 25 | 2002 | 2018 |
| ZHEJIANG UNIVERSITY OF TECHNOLOGY | university | CN | 25 | 2009 | 2025 |
| JILIN UNIVERSITY | university |  | 22 | 2008 | 2025 |
| SHANDONG UNIVERSITY | university | CN | 20 | 2012 | 2025 |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | firm | JP | 20 | 2002 | 2022 |
| JAPAN SCIENCE AND TECHNOLOGY AGENCY | government / non-profit | JP | 19 | 2001 | 2005 |
| SONY | firm | JP | 18 | 2000 | 2018 |
| KAWASAKI HEAVY INDUSTRIES | firm | JP | 18 | 2002 | 2022 |

### Audit of Merged `psn_name` Variants (Top 25)

| applicant | psn_name | families |
| :--- | :--- | :--- |
| APPTRONIK | APPTRONIK | 7 |
| APPTRONIK | Apptronik, Inc. | 4 |
| APPTRONIK | Apptronik Inc. | 1 |
| ASEO | ASEO srl | 1 |
| ASEO | Aseo srl | 1 |
| BEYOND IMAGINATION | BEYOND IMAGINATION | 2 |
| BEYOND IMAGINATION | Beyond Imagination Inc. | 1 |
| BIONIT LABS | Bionit Labs S.r.l. | 3 |
| BIONIT LABS | BIONIT LABS SRL | 2 |
| BIONIT LABS | BIONIT LABS, LLC | 2 |
| BIONIT LABS | BIONIT LABS | 1 |
| BIONIT LABS | BionIT Labs S.r.l | 1 |
| DAIMLER TRUCK | DAIMLER TRUCK AG | 1 |
| DAIMLER TRUCK | Daimler Truck AG | 1 |
| EMAGE VISION | EMAGE VISION | 1 |
| EMAGE VISION | EMAGE VISION PTE LTD | 1 |
| FIGURE AI | FIGURE AI INC. | 44 |
| FIGURE AI | Figure AI Inc. | 13 |
| FIGURE AI | FIGURE AI | 2 |
| FOURIER INTELLIGENCE | SHANGHAI FOURIER INTELLIGENT TECHNOLOGY COMPANY | 75 |
| FOURIER INTELLIGENCE | SHANGHAI FOURIER INTELLIGENT TECHNOLOGY CO., LTD. | 16 |
| FOURIER INTELLIGENCE | FOURIER INTELLIGENCE INC. | 3 |
| GHOST ROBOTICS | GHOST ROBOTICS CORPORATION | 1 |
| GHOST ROBOTICS | Ghost Robotics Corporation | 1 |
| HANGZHOU YUSHU TECHNOLOGY | HANGZHOU YUSHU TECHNOLOGY CO.,LTD. | 4 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `top_200_assignees_for_groups_review.csv` for split corporate parents/subsidiaries or Chinese/English aliases.
- [ ] Add verified parent -> regex rules to `config/groups_map.yaml` and re-run `make step2-run01-cache ENV=PROD` to audit merges.
- [ ] Once `merged_subsidiary_variants_audit.csv` has zero false-positive merges, launch Step 2 Run 02 (`make step2-run02 ENV=PROD`).
