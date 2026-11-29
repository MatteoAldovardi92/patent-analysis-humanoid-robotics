# Feedback Packet — `STEP1-RUN02-PROD`

- **Date (UTC):** `2026-11-29 15:24 UTC`
- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_02_technology_mix_and_maturity.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.cpc_zip` | `/tmp/CPCTitleList202608.zip` |
| `param.last_complete_year` | `2022` |
| `param.min_maturity_weight` | `5.0` |
| `param.year_min` | `2000` |
| `metric.distinct_cpc4_subclasses` | `129` |
| `metric.emerging_cpc4_subclasses` | `G06T, G06V` |
| `metric.hot_cpc4_subclasses` | `B25J, G05D, Y02P` |
| `metric.sector_relative_recency_R` | `0.7317` |
| `metric.top_cpc4` | `B25J` |
| `metric.top_cpc4_share_pct` | `58.283` |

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
| B25J | 897.5516233766233 | 58.283 | 0.3201 | 182.0629 | 0.9891 | MANIPULATORS; CHAMBERS PROVIDED WITH MANIPULATION DEVICES ({manipulators specially adap... | 51.187 |
| B62D | 324.3857142857143 | 21.064 | 0.3663 | 57.5113 | 0.9658 | MOTOR VEHICLES; TRAILERS (steering, or guiding on a desired track, of agricultural mach... | 19.43 |
| G05B | 35.351190476190474 | 2.296 | 0.4913 | 4.6727 | 0.6474 | CONTROL OR REGULATING SYSTEMS IN GENERAL; FUNCTIONAL ELEMENTS OF SUCH SYSTEMS; MONITORI... | 3.272 |
| G05D | 29.608766233766232 | 1.923 | 0.2873 | 6.6932 | 0.74 | SYSTEMS FOR CONTROLLING OR REGULATING NON-ELECTRIC VARIABLES | 2.769 |
| Y10S | 27.374999999999996 | 1.778 | 0.1957 | 9.0822 | 0.8016 | TECHNICAL SUBJECTS COVERED BY FORMER USPC CROSS-REFERENCE ART COLLECTIONS [XRACs] AND D... | 3.182 |
| G06N | 17.742857142857144 | 1.152 | 0.6939 | 1.6603 | 0.2482 | COMPUTING ARRANGEMENTS BASED ON SPECIFIC COMPUTATIONAL MODELS | 2.145 |
| G06F | 17.21785714285714 | 1.118 | 5.7301 | 0.1951 | -0.6735 | ELECTRIC DIGITAL DATA PROCESSING (computer systems based on specific computational mode... | 1.29 |
| Y02P | 17.0 | 1.104 | 1.6484 | 0.6697 | -0.1978 | CLIMATE CHANGE MITIGATION TECHNOLOGIES IN THE PRODUCTION OR PROCESSING OF GOODS | 0.666 |
| A63H | 10.7 | 0.695 | 0.0795 | 8.742 | 0.7947 | TOYS, e.g. TOPS, DOLLS, HOOPS OR BUILDING BLOCKS | 0.955 |
| A61H | 9.75 | 0.633 | 0.2464 | 2.5696 | 0.4397 | PHYSICAL THERAPY APPARATUS, e.g. DEVICES FOR LOCATING OR STIMULATING REFLEX POINTS IN T... | 1.222 |
| Y10T | 9.033333333333333 | 0.587 | 0.4841 | 1.2116 | 0.0957 | TECHNICAL SUBJECTS COVERED BY FORMER US CLASSIFICATION | 1.491 |
| A61F | 8.35 | 0.542 | 0.499 | 1.0866 | 0.0415 | FILTERS IMPLANTABLE INTO BLOOD VESSELS; PROSTHESES; DEVICES PROVIDING PATENCY TO, OR PR... | 0.909 |

### WIPO 5 Macro Sectors (`TLS230` Rescaled)

| level | techn_sector | n_frac | share_pct |
| :--- | :--- | :--- | :--- |
| application | Mechanical engineering | 2775.77 | 81.12 |
| application | Instruments | 277.01 | 8.09 |
| application | Electrical engineering | 229.71 | 6.71 |
| application | Other fields | 123.62 | 3.61 |
| application | Chemistry | 15.89 | 0.46 |
| family | Mechanical engineering | 1798.83 | 85.7 |
| family | Instruments | 123.35 | 5.88 |
| family | Electrical engineering | 103.24 | 4.92 |
| family | Other fields | 68.63 | 3.27 |
| family | Chemistry | 4.95 | 0.24 |

### Top 10 WIPO 35 Fields & SRTA

| techn_field_nr | techn_sector | techn_field | sector_share_pct | SRTA |
| :--- | :--- | :--- | :--- | :--- |
| 25 | Mechanical engineering | Handling | 67.801 | 0.9113 |
| 32 | Mechanical engineering | Transport | 16.21 | 0.5808 |
| 12 | Instruments | Control | 3.47 | 0.2256 |
| 6 | Electrical engineering | Computer technology | 3.46 | -0.4386 |
| 33 | Other fields | Furniture, games | 2.974 | -0.0136 |
| 13 | Instruments | Medical technology | 1.609 | -0.4051 |
| 31 | Mechanical engineering | Mechanical elements | 1.302 | -0.3394 |
| 1 | Electrical engineering | Electrical machinery, apparatus, energy | 0.901 | -0.7687 |
| 10 | Instruments | Measurement | 0.746 | -0.7583 |
| 34 | Other fields | Other consumer goods | 0.267 | -0.7717 |

### Innovation Maturity Matrix (CPC Subclasses)

| cpc4 | cumulative_n_frac | log10_volume | relative_recency_R | recency_ratio_vs_sector | quadrant | official_definition |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| B25J | 897.552 | 2.9531 | 0.7488 | 1.0234 | 1. Current Hot Topics | MANIPULATORS; CHAMBERS PROVIDED WITH MANIPULATION DEVICES ({manipulators specially adap... |
| B62D | 324.386 | 2.5111 | 0.7257 | 0.9918 | 3. Mature Sectors | MOTOR VEHICLES; TRAILERS (steering, or guiding on a desired track, of agricultural mach... |
| G05B | 35.351 | 1.5484 | 0.7086 | 0.9684 | 3. Mature Sectors | CONTROL OR REGULATING SYSTEMS IN GENERAL; FUNCTIONAL ELEMENTS OF SUCH SYSTEMS; MONITORI... |
| G05D | 29.609 | 1.4714 | 0.7383 | 1.0091 | 1. Current Hot Topics | SYSTEMS FOR CONTROLLING OR REGULATING NON-ELECTRIC VARIABLES |
| Y10S | 27.375 | 1.4374 | 0.5123 | 0.7002 | 3. Mature Sectors | TECHNICAL SUBJECTS COVERED BY FORMER USPC CROSS-REFERENCE ART COLLECTIONS [XRACs] AND D... |
| G06N | 17.743 | 1.249 | 0.6193 | 0.8464 | 3. Mature Sectors | COMPUTING ARRANGEMENTS BASED ON SPECIFIC COMPUTATIONAL MODELS |
| G06F | 17.218 | 1.236 | 0.7167 | 0.9795 | 3. Mature Sectors | ELECTRIC DIGITAL DATA PROCESSING (computer systems based on specific computational mode... |
| Y02P | 17.0 | 1.2304 | 0.8704 | 1.1896 | 1. Current Hot Topics | CLIMATE CHANGE MITIGATION TECHNOLOGIES IN THE PRODUCTION OR PROCESSING OF GOODS |
| A63H | 10.7 | 1.0294 | 0.6675 | 0.9123 | 4. Modest / Legacy | TOYS, e.g. TOPS, DOLLS, HOOPS OR BUILDING BLOCKS |
| A61H | 9.75 | 0.989 | 0.6849 | 0.9361 | 4. Modest / Legacy | PHYSICAL THERAPY APPARATUS, e.g. DEVICES FOR LOCATING OR STIMULATING REFLEX POINTS IN T... |
| Y10T | 9.033 | 0.9558 | 0.3911 | 0.5346 | 4. Modest / Legacy | TECHNICAL SUBJECTS COVERED BY FORMER US CLASSIFICATION |
| A61F | 8.35 | 0.9217 | 0.5249 | 0.7173 | 4. Modest / Legacy | FILTERS IMPLANTABLE INTO BLOOD VESSELS; PROSTHESES; DEVICES PROVIDING PATENCY TO, OR PR... |
| G06T | 6.842 | 0.8352 | 0.8031 | 1.0975 | 2. Emerging Interest | IMAGE DATA PROCESSING OR GENERATION, IN GENERAL |
| G06V | 6.192 | 0.7918 | 0.7324 | 1.001 | 2. Emerging Interest | IMAGE OR VIDEO RECOGNITION OR UNDERSTANDING |
| F16H | 6.0 | 0.7782 | 0.6075 | 0.8303 | 4. Modest / Legacy | GEARING |

### Electrolux 5 Mechatronic Pillars Coverage (`H1` vs `H2`)

| pillar_key | label | horizon | families | share_of_cohort_pct |
| :--- | :--- | :--- | :--- | :--- |
| P1_bipedal_locomotion | Pillar 1: Bipedal Locomotion & Dynamic Balance | H1 | 804 | 28.33 |
| P2_human_form_control | Pillar 2: Human-Form Morphology, Domestic Service & Control | H1_H2 | 1071 | 37.74 |
| P3_joints_dexterous_hands | Pillar 3: Articulated Joints & Dexterous Actuation | H2 | 862 | 30.37 |
| P4_tactile_safe_sensing | Pillar 4: Multimodal Sensory Perception & Human-Safe Interaction | H2 | 410 | 14.45 |
| P5_service_navigation | Pillar 5: Service Tasks & Autonomous Indoor Navigation | H2 | 773 | 27.24 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `cpc4_innovation_maturity_matrix.csv` to verify which subclasses sit in Hot vs. Emerging Interest quadrants.
- [ ] Confirm official CPC definitions populated cleanly from `CPCTitleList`.
- [ ] Review Electrolux H1 vs. H2 pillar weights before proceeding to Step 1 Run 03 (`make step1-run03 ENV=PROD`).
