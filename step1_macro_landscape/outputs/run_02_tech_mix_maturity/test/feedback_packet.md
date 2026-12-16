# Feedback Packet — `STEP1-RUN02-TEST`

- **Date (UTC):** `2026-11-29 15:22 UTC`
- **Environment:** `TEST`
- **Script:** `step1_macro_landscape/scripts/run_02_technology_mix_and_maturity.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.cpc_zip` | `/tmp/CPCTitleList202608.zip` |
| `param.last_complete_year` | `2022` |
| `param.min_maturity_weight` | `1.0` |
| `param.year_min` | `2000` |
| `metric.distinct_cpc4_subclasses` | `12` |
| `metric.emerging_cpc4_subclasses` | `none` |
| `metric.hot_cpc4_subclasses` | `B25J` |
| `metric.sector_relative_recency_R` | `0.5968` |
| `metric.top_cpc4` | `B25J` |
| `metric.top_cpc4_share_pct` | `51.136` |

## 2. Generated Artifacts

- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/test/cpc4_fractional_shares_and_srta.csv`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/test/wipo_5_sectors_shares.csv`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/test/wipo_35_fields_shares_and_srta.csv`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/test/cpc4_innovation_maturity_matrix.csv`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/test/electrolux_5_pillars_coverage.csv`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/test/fig_03_cpc4_and_wipo_sectors.png`
- `step1_macro_landscape/outputs/run_02_tech_mix_maturity/test/fig_04_innovation_maturity_matrix.png`

## 3. Empirical Tables & Samples for Review

### Top 12 CPC Subclasses: Fractional Share & SRTA

| cpc4 | sector_n_frac | sector_share_pct | patstat_share_pct | RTA | SRTA | official_definition | appln_share_pct |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| B25J | 5.625 | 51.136 | 0.2499 | 204.6645 | 0.9903 | MANIPULATORS; CHAMBERS PROVIDED WITH MANIPULATION DEVICES ({manipulators specially adap... | 49.653 |
| B62D | 3.0 | 27.273 | 0.2934 | 92.965 | 0.9787 | MOTOR VEHICLES; TRAILERS (steering, or guiding on a desired track, of agricultural mach... | 27.778 |
| A61L | 0.5 | 4.545 | 0.038 | 119.5798 | 0.9834 | METHODS OR APPARATUS FOR STERILISING MATERIALS OR OBJECTS IN GENERAL; DISINFECTION, STE... | 4.167 |
| G05D | 0.4583333333333333 | 4.167 | 0.3571 | 11.6696 | 0.8421 | SYSTEMS FOR CONTROLLING OR REGULATING NON-ELECTRIC VARIABLES | 3.819 |
| H02G | 0.3333333333333333 | 3.03 | 0.6026 | 5.0285 | 0.6682 | INSTALLATION OF ELECTRIC CABLES OR LINES, OR OF COMBINED OPTICAL AND ELECTRIC CABLES OR... | 2.778 |
| G05B | 0.3333333333333333 | 3.03 | 1.0159 | 2.9829 | 0.4978 | CONTROL OR REGULATING SYSTEMS IN GENERAL; FUNCTIONAL ELEMENTS OF SUCH SYSTEMS; MONITORI... | 5.556 |
| B64C | 0.125 | 1.136 | 0.8072 | 1.4077 | 0.1693 | AEROPLANES; HELICOPTERS | 1.042 |
| B64U | 0.125 | 1.136 | 0.1991 | 5.7084 | 0.7019 | UNMANNED AERIAL VEHICLES [UAV]; EQUIPMENT THEREFOR | 1.042 |
| G06F | 0.125 | 1.136 | 2.0544 | 0.5531 | -0.2877 | ELECTRIC DIGITAL DATA PROCESSING (computer systems based on specific computational mode... | 1.042 |
| G06Q | 0.125 | 1.136 | 1.721 | 0.6603 | -0.2046 | INFORMATION AND COMMUNICATION TECHNOLOGY [ICT] SPECIALLY ADAPTED FOR ADMINISTRATIVE, CO... | 1.042 |
| G07F | 0.125 | 1.136 | 0.0329 | 34.5907 | 0.9438 | COIN-FREED OR LIKE APPARATUS (coin sorting G07D3/00; coin testing G07D5/00; {handling c... | 1.042 |
| Y10S | 0.125 | 1.136 | 0.1955 | 5.8115 | 0.7064 | TECHNICAL SUBJECTS COVERED BY FORMER USPC CROSS-REFERENCE ART COLLECTIONS [XRACs] AND D... | 1.042 |

### WIPO 5 Macro Sectors (`TLS230` Rescaled)

| level | techn_sector | n_frac | share_pct |
| :--- | :--- | :--- | :--- |
| application | Mechanical engineering | 10.43 | 74.48 |
| application | Electrical engineering | 1.77 | 12.66 |
| application | Instruments | 1.6 | 11.43 |
| application | Other fields | 0.2 | 1.43 |
| family | Mechanical engineering | 10.01 | 76.97 |
| family | Instruments | 1.6 | 12.31 |
| family | Electrical engineering | 1.19 | 9.19 |
| family | Other fields | 0.2 | 1.54 |

### Top 10 WIPO 35 Fields & SRTA

| techn_field_nr | techn_sector | techn_field | sector_share_pct | SRTA |
| :--- | :--- | :--- | :--- | :--- |
| 25 | Mechanical engineering | Handling | 56.282 | 0.9199 |
| 32 | Mechanical engineering | Transport | 20.684 | 0.5174 |
| 12 | Instruments | Control | 7.692 | 0.5102 |
| 6 | Electrical engineering | Computer technology | 5.726 | 0.1064 |
| 13 | Instruments | Medical technology | 4.615 | 0.8398 |
| 7 | Electrical engineering | IT methods for management | 1.923 | -0.1019 |
| 1 | Electrical engineering | Electrical machinery, apparatus, energy | 1.538 | -0.8671 |
| 33 | Other fields | Furniture, games | 1.538 | 0.5959 |

### Innovation Maturity Matrix (CPC Subclasses)

| cpc4 | cumulative_n_frac | log10_volume | relative_recency_R | recency_ratio_vs_sector | quadrant | official_definition |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| B25J | 5.625 | 0.7501 | 0.6274 | 1.0512 | 1. Current Hot Topics | MANIPULATORS; CHAMBERS PROVIDED WITH MANIPULATION DEVICES ({manipulators specially adap... |
| B62D | 3.0 | 0.4771 | 0.5024 | 0.8418 | 4. Modest / Legacy | MOTOR VEHICLES; TRAILERS (steering, or guiding on a desired track, of agricultural mach... |

### Electrolux 5 Mechatronic Pillars Coverage (`H1` vs `H2`)

| pillar_key | label | horizon | families | share_of_cohort_pct |
| :--- | :--- | :--- | :--- | :--- |
| P1_bipedal_locomotion | Pillar 1: Bipedal Locomotion & Dynamic Balance | H1 | 7 | 63.64 |
| P2_human_form_control | Pillar 2: Human-Form Morphology, Domestic Service & Control | H1_H2 | 3 | 27.27 |
| P3_joints_dexterous_hands | Pillar 3: Articulated Joints & Dexterous Actuation | H2 | 2 | 18.18 |
| P4_tactile_safe_sensing | Pillar 4: Multimodal Sensory Perception & Human-Safe Interaction | H2 | 2 | 18.18 |
| P5_service_navigation | Pillar 5: Service Tasks & Autonomous Indoor Navigation | H2 | 6 | 54.55 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `cpc4_innovation_maturity_matrix.csv` to verify which subclasses sit in Hot vs. Emerging Interest quadrants.
- [ ] Confirm official CPC definitions populated cleanly from `CPCTitleList`.
- [ ] Review Electrolux H1 vs. H2 pillar weights before proceeding to Step 1 Run 03 (`make step1-run03 ENV=PROD`).
