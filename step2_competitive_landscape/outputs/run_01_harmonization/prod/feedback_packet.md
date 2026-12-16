# Feedback Packet — `STEP2-RUN01-PROD`

- **Date (UTC):** `2026-12-13 14:07 UTC`
- **Environment:** `PROD`
- **Script:** `step2_competitive_landscape/scripts/run_01_applicant_harmonization.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.groups_rules` | `20` |
| `param.last_complete_year` | `2022` |
| `param.method` | `cleanco` |
| `metric.consolidated_applicants` | `1923` |
| `metric.consolidated_firms_company` | `904` |
| `metric.gold_cleanco_f1` | `None` |
| `metric.merged_multi_variant_groups` | `47` |
| `metric.name_cleaning_method` | `cleanco` |
| `metric.raw_distinct_psn_names` | `2004` |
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
| firm | 468 | 1186 | 1096 |
| university | 247 | 926 | 915 |
| individual | 508 | 913 | 403 |
| government / non-profit | 58 | 168 | 158 |
| unknown | 43 | 57 | 43 |

### Top 30 Consolidated Assignees (Review for `config/groups_map.yaml`)

| applicant | type | ctry | families_all_years | first_year | last_year |
| :--- | :--- | :--- | :--- | :--- | :--- |
| UBTECH ROBOTICS | firm | CN | 139 | 2016 | 2025 |
| TSINGHUA UNIVERSITY | university | CN | 108 | 2001 | 2025 |
| HONDA | firm | JP | 102 | 2000 | 2019 |
| FOURIER INTELLIGENCE | firm | CN | 91 | 2023 | 2025 |
| HARBIN INSTITUTE OF TECHNOLOGY | university | CN | 90 | 2004 | 2025 |
| BEIJING INSTITUTE OF TECHNOLOGY | university | CN | 79 | 2005 | 2025 |
| ZHEJIANG UNIVERSITY | university | CN | 64 | 2009 | 2025 |
| TOYOTA | firm | JP | 63 | 2002 | 2023 |
| LIMX DYNAMICS (ZHUJI POWER) | firm |  | 58 | 2023 | 2025 |
| GUANGZHOU LIGONG INDUSTRIAL | firm |  | 55 | 2024 | 2025 |
| SAMSUNG | firm | KR | 51 | 2001 | 2024 |
| FIGURE AI | firm | US | 51 | 2023 | 2025 |
| SOFTBANK / ALDEBARAN | firm | FR | 50 | 2008 | 2025 |
| SONY | firm | JP | 45 | 2000 | 2020 |
| CHINESE ACADEMY OF SCIENCES | university | CN | 42 | 2007 | 2025 |
| CHANGZHOU UNIVERSITY | university |  | 42 | 2015 | 2025 |
| HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY | university | CN | 41 | 2006 | 2025 |
| ZHEJIANG LAB | government / non-profit | CN | 39 | 2019 | 2024 |
| JIAXING UNIVERSITY | university |  | 29 | 2017 | 2025 |
| SOUTH CHINA UNIVERSITY OF TECHNOLOGY | university |  | 29 | 2008 | 2025 |
| SHANGHAI UNIVERSITY | university |  | 28 | 2009 | 2025 |
| RENXING ROBOT SHANGHAI | firm |  | 27 | 2025 | 2025 |
| BEIJING UNIVERSITY OF TECHNOLOGY | university | CN | 27 | 2011 | 2025 |
| ZHEJIANG UNIVERSITY OF TECHNOLOGY | university | CN | 26 | 2009 | 2025 |
| KAWADA INDUSTRIES | firm | JP | 25 | 2002 | 2018 |
| JILIN UNIVERSITY | university |  | 22 | 2008 | 2025 |
| SHANDONG UNIVERSITY | university | CN | 22 | 2012 | 2025 |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | firm | JP | 20 | 2002 | 2022 |
| JAPAN SCIENCE AND TECHNOLOGY AGENCY | government / non-profit | JP | 20 | 2001 | 2006 |
| YAMAGUCHI JINICHI | individual | JP | 18 | 2000 | 2003 |

### Audit of Merged `psn_name` Variants (Top 25)

| applicant | psn_name | families |
| :--- | :--- | :--- |
| ANYBOTICS | ANYBOTICS AG | 1 |
| ANYBOTICS | ANYbotics AG | 1 |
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
| BOSTON DYNAMICS | BOSTON DYNAMICS | 4 |
| BOSTON DYNAMICS | Boston Dynamics, Inc. | 1 |
| DAIMLER TRUCK | DAIMLER TRUCK AG | 1 |
| DAIMLER TRUCK | Daimler Truck AG | 1 |
| FIGURE AI | FIGURE AI INC. | 44 |
| FIGURE AI | Figure AI Inc. | 13 |
| FIGURE AI | FIGURE AI | 2 |
| FOURIER INTELLIGENCE | SHANGHAI FOURIER INTELLIGENT TECHNOLOGY COMPANY | 75 |
| FOURIER INTELLIGENCE | SHANGHAI FOURIER INTELLIGENT TECHNOLOGY CO., LTD. | 16 |
| FOURIER INTELLIGENCE | FOURIER INTELLIGENCE INC. | 3 |
| GHOST ROBOTICS | GHOST ROBOTICS CORPORATION | 1 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `top_200_assignees_for_groups_review.csv` for split corporate parents/subsidiaries or Chinese/English aliases.
- [ ] Add verified parent -> regex rules to `config/groups_map.yaml` and re-run `make step2-run01 ENV=PROD CACHE=1` to audit merges.
- [ ] Once `merged_subsidiary_variants_audit.csv` has zero false-positive merges, launch Step 2 Run 02 (`make step2-run02 ENV=PROD`).
