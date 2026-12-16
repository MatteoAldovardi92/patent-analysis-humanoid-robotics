# Feedback Packet — `STEP3-RUN03-PROD`

- **Date (UTC):** `2026-12-15 08:41 UTC`
- **Environment:** `PROD`
- **Script:** `step3_present_valuation/scripts/run_03_mature_22_indicators_and_polito_profiles.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.present_window` | `[2010, 2018]` |
| `metric.claim_1_coverage_pct` | `6.58` |
| `metric.claim_1_ep_coverage_pct` | `100.0` |
| `metric.claim_1_valid_families` | `63` |
| `metric.commercial_blockbuster_patents` | `10` |
| `metric.ep_mature_families_with_claims` | `63` |
| `metric.legal_fortress_patents` | `36` |
| `metric.mature_patents_profiled` | `957` |
| `metric.median_claim_1_words` | `211.0` |
| `metric.rd_pioneer_patents` | `92` |

## 2. Generated Artifacts

- `step3_present_valuation/outputs/run_03_mature_profiles/prod/mature_22_indicators_and_polito_profiles.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/top_50_seminal_patents_fortress_vs_pioneer.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/firm_mature_polito_subscore_profiles.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/fig_03_polito_subscores_and_claim1_breadth.png`

## 3. Empirical Tables & Samples for Review

### Top 15 Seminal Mature Patents: PoliTo-Leonardo `(S_Tech, S_Legal, S_Econ)` & Archetype

| docdb_family_id | primary_firm | priority_year | cpc4 | S_Tech | S_Legal | S_Econ | PoliTo_Composite | patent_archetype | claim_1_words |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 51894269 | ENGINEERING FUTURE TECHNOLOGIES S L | 2013 | B25J | 85.18 | 70.59 | 84.98 | 80.25 | R&D Pioneer | 89.0 |
| 43618099 | SOFTBANK / ALDEBARAN | 2010 | B25J | 88.04 | 56.29 | 96.1 | 80.14 | R&D Pioneer |  |
| 43707816 | SOFTBANK / ALDEBARAN | 2010 | A63F | 84.68 | 64.6 | 91.14 | 80.14 | R&D Pioneer | 176.0 |
| 50628738 | SOFTBANK / ALDEBARAN | 2014 | B25J | 91.36 | 67.05 | 78.89 | 79.1 | R&D Pioneer | 106.0 |
| 44359864 | SOFTBANK / ALDEBARAN | 2010 | B25J | 74.05 | 66.71 | 91.09 | 77.28 | Commercial Blockbuster | 129.0 |
| 46785533 | SOFTBANK / ALDEBARAN | 2012 | G10L | 86.92 | 57.28 | 86.88 | 77.03 | R&D Pioneer |  |
| 51167815 | SOFTBANK / ALDEBARAN | 2014 | G05D | 82.87 | 56.86 | 90.11 | 76.61 | R&D Pioneer | 327.0 |
| 55401446 | MBL | 2014 | B25J | 96.45 | 38.7 | 94.16 | 76.44 | R&D Pioneer | 1726.0 |
| 43829315 | SOFTBANK / ALDEBARAN | 2010 | B25J | 79.33 | 60.23 | 88.46 | 76.01 | R&D Pioneer | 211.0 |
| 50628742 | SOFTBANK / ALDEBARAN | 2014 | G10L | 87.33 | 57.78 | 82.87 | 75.99 | R&D Pioneer | 321.0 |
| 51625212 | EKSO BIONICS | 2013 | A61H | 70.6 | 63.58 | 92.05 | 75.41 | Commercial Blockbuster | 157.0 |
| 62157527 | UNIVERSITY / INDIVIDUAL | 2017 | G06F | 85.0 | 64.62 | 75.24 | 74.95 | R&D Pioneer |  |
| 51022794 | SOFTBANK / ALDEBARAN | 2014 | B25J | 85.83 | 54.26 | 83.42 | 74.5 | R&D Pioneer | 198.0 |
| 49947228 | UNIVERSITY / INDIVIDUAL | 2012 | G05D | 82.89 | 64.62 | 75.59 | 74.37 | R&D Pioneer |  |
| 43739001 | UNIVERSITY / INDIVIDUAL | 2010 | B05B | 77.36 | 56.55 | 89.09 | 74.33 | R&D Pioneer | 273.0 |

### Top 20 Corporate Portfolios on Mature PoliTo Sub-Scores

| firm | mature_families | S_Tech_mean | S_Legal_mean | S_Econ_mean | PoliTo_Composite_mean | fortress_share | pioneer_share |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SOFTBANK / ALDEBARAN | 31 | 69.351 | 50.771 | 83.557 | 67.893 | 0.0 | 0.581 |
| UBTECH ROBOTICS | 20 | 63.69 | 53.25 | 63.163 | 60.034 | 0.0 | 0.3 |
| TOYOTA | 20 | 45.424 | 60.75 | 48.121 | 51.432 | 0.0 | 0.05 |
| HONDA | 17 | 59.111 | 59.426 | 62.918 | 60.486 | 0.059 | 0.294 |
| SAMSUNG | 14 | 66.479 | 56.056 | 72.105 | 64.88 | 0.0 | 0.429 |
| DISNEY | 12 | 66.529 | 63.838 | 57.407 | 62.592 | 0.083 | 0.167 |
| UNION BROTHER MACHINERY | 10 | 62.953 | 57.04 | 71.341 | 63.778 | 0.0 | 0.1 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | 10 | 44.223 | 27.57 | 43.62 | 38.471 | 0.0 | 0.0 |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 6 | 58.773 | 48.39 | 59.902 | 55.688 | 0.0 | 0.333 |
| KAWASAKI HEAVY INDUSTRIES | 6 | 46.882 | 47.845 | 57.973 | 50.897 | 0.0 | 0.167 |
| SHANGHAI XPARTNER ROBOTICS | 6 | 45.812 | 30.62 | 55.475 | 43.968 | 0.0 | 0.0 |
| GOOGLE | 5 | 65.168 | 64.62 | 55.048 | 61.612 | 0.0 | 0.0 |
| HYUNDAI MOTOR | 5 | 50.036 | 59.46 | 53.04 | 54.178 | 0.0 | 0.0 |
| BEIJING GUANGNIAN WUXIAN SCIENCE TECHNOLOGY | 5 | 50.822 | 46.96 | 43.62 | 47.134 | 0.0 | 0.0 |
| SHENZHEN KUANG CHI HEZHONG TECHNOLOGY | 4 | 56.218 | 46.342 | 68.62 | 57.06 | 0.0 | 0.0 |
| THK | 4 | 49.512 | 59.42 | 52.865 | 53.935 | 0.25 | 0.25 |
| CHONGQING ZUBU TECHNOLOGY | 4 | 52.332 | 61.495 | 47.58 | 53.802 | 0.0 | 0.0 |
| SHENZHEN XINGZHE ROBOT TECHNOLOGY | 4 | 46.59 | 51.92 | 43.62 | 47.378 | 0.25 | 0.0 |
| KUNSHAN TAMI ROBOT | 4 | 49.485 | 32.77 | 43.62 | 41.96 | 0.0 | 0.0 |
| SHANGHAI KAIWO ROBOT TECHNOLOGY | 4 | 37.04 | 29.445 | 43.62 | 36.7 | 0.0 | 0.0 |

### Representative EP Claim 1 XML Extraction Examples (Sample)

| docdb_family_id | parse_source | n_claims | claim_1_words | claim_1_snippet |
| :--- | :--- | :--- | :--- | :--- |
| 48747904 | epab_claims_raw | 6 | 44 | A humanoid torso mechanism, characterised in that it simulates the actual movement of t... |
| 51059387 | epab_claims_raw | 12 | 48 | A method of executing a standby mode in a robot, comprising the steps of: measuring one... |
| 66331503 | epab_claims_raw | 13 | 53 | A method comprising: receiving a model of a patient; identifying a kinematic measure fo... |
| 70724799 | epab_claims_raw | 10 | 61 | A humanoid robot comprising: a heat discharge garment that covers the humanoid robot; a... |
| 43901257 | epab_claims_raw | 15 | 62 | A control method of a robot having an upper body and a lower body, comprising: starting... |
| 51022793 | epab_claims_raw | 16 | 63 | A computer-implemented method of determining a collision between an object and a robot,... |
| 45469618 | epab_claims_raw | 16 | 67 | A data-driven biped control apparatus, comprising: a balancing maintenance module to ge... |
| 50023658 | epab_claims_raw | 6 | 71 | A lower limb of an exoskeleton or bipedal robot, comprising a thigh segment (1; 101; 20... |
| 51703350 | epab_claims_raw | 9 | 82 | Multidimensional input device (1) comprising an anthropomorphic arm (2) with a handpiec... |
| 51830411 | epab_claims_raw | 11 | 82 | An equipment item comprising a key (60) and a humanoid-type robot (10') comprising seve... |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `top_50_seminal_patents_fortress_vs_pioneer.csv` to separate Legal Fortresses (FTO barriers) from R&D Pioneers (technical foundations).
- [ ] Confirm Step 3 Present Valuation (`Gate 3`) is complete before launching Step 4 (`make step4-run01 ENV=PROD`) for Ex-Ante Future Scoring.
