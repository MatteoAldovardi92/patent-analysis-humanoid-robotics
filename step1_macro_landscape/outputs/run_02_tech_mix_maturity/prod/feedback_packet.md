# Feedback Packet — `STEP1-RUN02-PROD`

- **Date (UTC):** `2026-12-13 11:07 UTC`
- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_02_technology_mix_and_maturity.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.cpc_zip` | `/tmp/CPCTitleList202608.zip` |
| `param.last_complete_year` | `2022` |
| `param.min_maturity_weight` | `5.0` |
| `param.year_min` | `2000` |
| `metric.distinct_cpc4_subclasses` | `133` |
| `metric.emerging_cpc4_subclasses` | `G06T, G06V, G09B` |
| `metric.hot_cpc4_subclasses` | `B25J, G05D, G06F, Y02P` |
| `metric.sector_relative_recency_R` | `0.7222` |
| `metric.top_cpc4` | `B25J` |
| `metric.top_cpc4_share_pct` | `56.206` |

## 2. Generated Artifacts

- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/prod/cpc4_fractional_shares_and_srta.csv`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/prod/wipo_5_sectors_shares.csv`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/prod/wipo_35_fields_shares_and_srta.csv`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/prod/cpc4_innovation_maturity_matrix.csv`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/prod/electrolux_5_pillars_coverage.csv`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/prod/fig_03_cpc4_and_wipo_sectors.png`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/prod/fig_04_innovation_maturity_matrix.png`

## 3. Empirical Tables & Samples for Review

### Top 12 CPC Subclasses: Fractional Share & SRTA

| cpc4 | sector_n_frac | sector_share_pct | patstat_share_pct | RTA | SRTA | official_definition | appln_share_pct |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| B25J | 948.2016233766233 | 56.206 | 0.3201 | 175.5773 | 0.9887 | MANIPULATORS; CHAMBERS PROVIDED WITH MANIPULATION DEVICES | 49.088 |
| B62D | 387.7857142857143 | 22.987 | 0.3663 | 62.7609 | 0.9686 | MOTOR VEHICLES; TRAILERS (legged & walking vehicles B62D 57/02-032) | 22.832 |
| G05B | 42.80119047619048 | 2.537 | 0.4913 | 5.1645 | 0.6756 | CONTROL OR REGULATING SYSTEMS IN GENERAL | 3.313 |
| G05D | 35.925432900432895 | 2.13 | 0.2873 | 7.4135 | 0.7623 | SYSTEMS FOR CONTROLLING OR REGULATING NON-ELECTRIC VARIABLES (navigation/SLAM) | 2.845 |
| Y10S | 32.40833333333333 | 1.921 | 0.1957 | 9.8152 | 0.8151 |  | 3.136 |
| G06N | 19.49285714285714 | 1.155 | 0.6939 | 1.6651 | 0.2496 | COMPUTING ARRANGEMENTS BASED ON SPECIFIC COMPUTATIONAL MODELS (ML/AI) | 2.073 |
| G06F | 18.71785714285714 | 1.11 | 5.7301 | 0.1936 | -0.6756 |  | 1.199 |
| Y02P | 17.333333333333332 | 1.027 | 1.6484 | 0.6233 | -0.232 |  | 0.585 |
| A63H | 11.9 | 0.705 | 0.0795 | 8.8752 | 0.7975 | TOYS, e.g. DOLLS, FIGURES | 0.952 |
| A61H | 10.25 | 0.608 | 0.2464 | 2.466 | 0.423 | PHYSICAL THERAPY APPARATUS (walking aids / rehabilitation exoskeletons) | 1.07 |
| Y10T | 9.033333333333333 | 0.535 | 0.4841 | 1.106 | 0.0503 |  | 1.288 |
| A61F | 8.516666666666666 | 0.505 | 0.499 | 1.0117 | 0.0058 | PROSTHESES; ORTHOPAEDIC OR NURSING APPLIANCES | 0.79 |

### WIPO 5 Macro Sectors (`TLS230` Rescaled)

| level | techn_sector | n_frac | share_pct |
| :--- | :--- | :--- | :--- |
| application | Mechanical engineering | 3201.76 | 81.39 |
| application | Instruments | 331.63 | 8.43 |
| application | Electrical engineering | 250.26 | 6.36 |
| application | Other fields | 134.35 | 3.42 |
| application | Chemistry | 16.0 | 0.41 |
| family | Mechanical engineering | 1971.82 | 85.51 |
| family | Instruments | 144.79 | 6.28 |
| family | Electrical engineering | 110.98 | 4.81 |
| family | Other fields | 73.46 | 3.19 |
| family | Chemistry | 4.95 | 0.21 |

### Top 10 WIPO 35 Fields & SRTA

| techn_field_nr | techn_sector | techn_field | sector_share_pct | SRTA |
| :--- | :--- | :--- | :--- | :--- |
| 25 | Mechanical engineering | Handling | 67.177 | 0.9105 |
| 32 | Mechanical engineering | Transport | 16.779 | 0.5921 |
| 12 | Instruments | Control | 3.867 | 0.2763 |
| 6 | Electrical engineering | Computer technology | 3.444 | -0.4405 |
| 33 | Other fields | Furniture, games | 2.895 | -0.0271 |
| 13 | Instruments | Medical technology | 1.573 | -0.4145 |
| 31 | Mechanical engineering | Mechanical elements | 1.202 | -0.3746 |
| 1 | Electrical engineering | Electrical machinery, apparatus, energy | 0.842 | -0.7823 |
| 10 | Instruments | Measurement | 0.793 | -0.7453 |
| 2 | Electrical engineering | Audio-visual technology | 0.245 | -0.8625 |

### Innovation Maturity Matrix (CPC Subclasses)

| cpc4 | cumulative_n_frac | log10_volume | relative_recency_R | recency_ratio_vs_sector | quadrant | official_definition |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| B25J | 948.202 | 2.9769 | 0.7426 | 1.0282 | 1. Current Hot Topics | MANIPULATORS; CHAMBERS PROVIDED WITH MANIPULATION DEVICES |
| B62D | 387.786 | 2.5886 | 0.7051 | 0.9763 | 3. Mature Sectors | MOTOR VEHICLES; TRAILERS (legged & walking vehicles B62D 57/02-032) |
| G05B | 42.801 | 1.6315 | 0.7169 | 0.9926 | 3. Mature Sectors | CONTROL OR REGULATING SYSTEMS IN GENERAL |
| G05D | 35.925 | 1.5554 | 0.7408 | 1.0257 | 1. Current Hot Topics | SYSTEMS FOR CONTROLLING OR REGULATING NON-ELECTRIC VARIABLES (navigation/SLAM) |
| Y10S | 32.408 | 1.5107 | 0.5088 | 0.7045 | 3. Mature Sectors |  |
| G06N | 19.493 | 1.2899 | 0.5834 | 0.8078 | 3. Mature Sectors | COMPUTING ARRANGEMENTS BASED ON SPECIFIC COMPUTATIONAL MODELS (ML/AI) |
| G06F | 18.718 | 1.2723 | 0.7266 | 1.006 | 1. Current Hot Topics |  |
| Y02P | 17.333 | 1.2389 | 0.8704 | 1.2052 | 1. Current Hot Topics |  |
| A63H | 11.9 | 1.0755 | 0.6556 | 0.9077 | 3. Mature Sectors | TOYS, e.g. DOLLS, FIGURES |
| A61H | 10.25 | 1.0107 | 0.6812 | 0.9432 | 4. Modest / Legacy | PHYSICAL THERAPY APPARATUS (walking aids / rehabilitation exoskeletons) |
| Y10T | 9.033 | 0.9558 | 0.3911 | 0.5416 | 4. Modest / Legacy |  |
| A61F | 8.517 | 0.9303 | 0.5257 | 0.7278 | 4. Modest / Legacy | PROSTHESES; ORTHOPAEDIC OR NURSING APPLIANCES |
| G06T | 7.008 | 0.8456 | 0.8046 | 1.1141 | 2. Emerging Interest | IMAGE DATA PROCESSING OR GENERATION, IN GENERAL |
| F16H | 6.25 | 0.7959 | 0.6128 | 0.8484 | 4. Modest / Legacy | GEARING (strain wave / planetary / cycloidal transmissions) |
| G06V | 6.192 | 0.7918 | 0.7324 | 1.0141 | 2. Emerging Interest | IMAGE OR VIDEO RECOGNITION OR UNDERSTANDING |

_Showing first 15 of 17 rows (see CSV for full table)._

### Electrolux 5 Mechatronic Pillars Coverage (`H1` vs `H2`)

| pillar_key | label | horizon | families | share_of_cohort_pct |
| :--- | :--- | :--- | :--- | :--- |
| P1_bipedal_locomotion | Pillar 1: Bipedal Locomotion & Dynamic Balance | H1 | 936 | 31.07 |
| P2_human_form_control | Pillar 2: Human-Form Morphology, Domestic Service & Control | H1_H2 | 1161 | 38.53 |
| P3_joints_dexterous_hands | Pillar 3: Articulated Joints & Dexterous Actuation | H2 | 879 | 29.17 |
| P4_tactile_safe_sensing | Pillar 4: Multimodal Sensory Perception & Human-Safe Interaction | H2 | 459 | 15.23 |
| P5_service_navigation | Pillar 5: Service Tasks & Autonomous Indoor Navigation | H2 | 833 | 27.65 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `cpc4_innovation_maturity_matrix.csv` to verify which subclasses sit in Hot vs. Emerging Interest quadrants.
- [ ] Confirm official CPC definitions populated cleanly from `CPCTitleList`.
- [ ] Review Electrolux H1 vs. H2 pillar weights before proceeding to Step 1 Run 03 (`make step1-run03 ENV=PROD`).
