# Feedback Packet — `STEP3-RUN03-PROD`

- **Date (UTC):** `2026-12-13 14:41 UTC`
- **Environment:** `PROD`
- **Script:** `step3_present_valuation/scripts/run_03_mature_22_indicators_and_polito_profiles.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.present_window` | `[2010, 2018]` |
| `metric.claim_1_coverage_pct` | `0.31` |
| `metric.claim_1_valid_families` | `3` |
| `metric.commercial_blockbuster_patents` | `9` |
| `metric.legal_fortress_patents` | `30` |
| `metric.mature_patents_profiled` | `957` |
| `metric.median_claim_1_words` | `81.0` |
| `metric.rd_pioneer_patents` | `100` |

## 2. Generated Artifacts

- `step3_present_valuation/outputs/run_03_mature_profiles/prod/mature_22_indicators_and_polito_profiles.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/top_50_seminal_patents_fortress_vs_pioneer.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/firm_mature_polito_subscore_profiles.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/fig_03_polito_subscores_and_claim1_breadth.png`

## 3. Empirical Tables & Samples for Review

### Top 15 Seminal Mature Patents: PoliTo-Leonardo `(S_Tech, S_Legal, S_Econ)` & Archetype

| docdb_family_id | primary_firm | priority_year | cpc4 | S_Tech | S_Legal | S_Econ | PoliTo_Composite | patent_archetype | claim_1_words |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 55401446 | MBL | 2014 | B25J | 96.45 | 59.84 | 94.16 | 83.48 | R&D Pioneer | 175.0 |
| 43618099 | SOFTBANK / ALDEBARAN | 2010 | B25J | 88.04 | 55.01 | 96.1 | 79.72 | R&D Pioneer |  |
| 59056072 | MBL | 2015 | B25J | 92.66 | 65.03 | 78.26 | 78.65 | R&D Pioneer | 81.0 |
| 54698958 | ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 2014 | F15B | 85.22 | 64.62 | 84.98 | 78.27 | R&D Pioneer |  |
| 51894269 | ENGINEERING FUTURE TECHNOLOGIES | 2013 | B25J | 85.18 | 64.62 | 84.98 | 78.26 | R&D Pioneer |  |
| 43707816 | SOFTBANK / ALDEBARAN | 2010 | A63F | 84.68 | 57.02 | 91.14 | 77.61 | R&D Pioneer |  |
| 46785533 | SOFTBANK / ALDEBARAN | 2012 | G10L | 86.92 | 55.8 | 86.88 | 76.53 | R&D Pioneer |  |
| 51167815 | SOFTBANK / ALDEBARAN | 2014 | G05D | 82.87 | 56.53 | 90.11 | 76.5 | R&D Pioneer |  |
| 55719526 | GOERTEK | 2015 | B25J | 82.62 | 64.62 | 80.88 | 76.04 | R&D Pioneer |  |
| 51625212 | EKSO BIONICS | 2013 | A61H | 70.6 | 64.62 | 92.05 | 75.76 | Commercial Blockbuster |  |
| 50628738 | SOFTBANK / ALDEBARAN | 2014 | B25J | 91.36 | 56.53 | 78.89 | 75.59 | R&D Pioneer |  |
| 50628742 | SOFTBANK / ALDEBARAN | 2014 | G10L | 87.33 | 56.11 | 82.87 | 75.44 | R&D Pioneer |  |
| 51022794 | SOFTBANK / ALDEBARAN | 2014 | B25J | 85.83 | 56.58 | 83.42 | 75.28 | R&D Pioneer |  |
| 43829315 | SOFTBANK / ALDEBARAN | 2010 | B25J | 79.33 | 57.41 | 88.46 | 75.07 | R&D Pioneer |  |
| 43739001 | UNIVERSITY / INDIVIDUAL | 2010 | B05B | 77.36 | 56.65 | 89.09 | 74.37 | R&D Pioneer |  |

### Top 20 Corporate Portfolios on Mature PoliTo Sub-Scores

| firm | mature_families | S_Tech_mean | S_Legal_mean | S_Econ_mean | PoliTo_Composite_mean | fortress_share | pioneer_share |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SOFTBANK / ALDEBARAN | 31 | 69.351 | 49.1 | 83.557 | 67.336 | 0.0 | 0.677 |
| UBTECH ROBOTICS | 20 | 63.69 | 52.574 | 63.163 | 59.808 | 0.0 | 0.35 |
| TOYOTA | 20 | 45.424 | 58.574 | 48.121 | 50.706 | 0.0 | 0.05 |
| HONDA | 17 | 59.111 | 57.515 | 62.918 | 59.848 | 0.059 | 0.353 |
| SAMSUNG | 14 | 66.479 | 52.148 | 72.105 | 63.576 | 0.0 | 0.429 |
| DISNEY | 12 | 66.529 | 60.821 | 57.407 | 61.585 | 0.0 | 0.167 |
| UNION BROTHER MACHINERY | 10 | 62.953 | 55.606 | 71.341 | 63.3 | 0.0 | 0.1 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | 10 | 44.223 | 32.03 | 43.62 | 39.958 | 0.0 | 0.0 |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 6 | 58.773 | 52.13 | 59.902 | 56.935 | 0.0 | 0.333 |
| KAWASAKI HEAVY INDUSTRIES | 6 | 46.882 | 50.56 | 57.973 | 51.803 | 0.0 | 0.167 |
| SHANGHAI XPARTNER ROBOTICS | 6 | 45.812 | 34.47 | 55.475 | 45.252 | 0.0 | 0.0 |
| GOOGLE | 5 | 65.168 | 61.67 | 55.048 | 60.628 | 0.0 | 0.2 |
| HYUNDAI MOTOR | 5 | 50.036 | 57.542 | 53.04 | 53.54 | 0.0 | 0.0 |
| BEIJING GUANGNIAN WUXIAN SCIENCE TECHNOLOGY | 5 | 50.822 | 47.542 | 43.62 | 47.328 | 0.0 | 0.0 |
| SHENZHEN KUANG CHI HEZHONG TECHNOLOGY | 4 | 56.218 | 47.31 | 68.62 | 57.382 | 0.0 | 0.0 |
| CHONGQING ZUBU TECHNOLOGY | 4 | 52.332 | 59.17 | 47.58 | 53.028 | 0.0 | 0.0 |
| THK | 4 | 49.512 | 56.175 | 52.865 | 52.85 | 0.25 | 0.25 |
| SHENZHEN XINGZHE ROBOT TECHNOLOGY | 4 | 46.59 | 51.51 | 43.62 | 47.24 | 0.25 | 0.0 |
| KUNSHAN TAMI ROBOT | 4 | 49.485 | 36.19 | 43.62 | 43.1 | 0.0 | 0.0 |
| SHANGHAI KAIWO ROBOT TECHNOLOGY | 4 | 37.04 | 33.53 | 43.62 | 38.062 | 0.0 | 0.0 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `top_50_seminal_patents_fortress_vs_pioneer.csv` to separate Legal Fortresses (FTO barriers) from R&D Pioneers (technical foundations).
- [ ] Confirm Step 3 Present Valuation (`Gate 3`) is complete before launching Step 4 (`make step4-run01 ENV=PROD`) for Ex-Ante Future Scoring.
