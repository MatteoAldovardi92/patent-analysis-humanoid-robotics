# Feedback Packet — `STEP3-RUN03-PROD`

- **Date (UTC):** `2026-11-30 20:52 UTC`
- **Environment:** `PROD`
- **Script:** `step3_present_valuation/scripts/run_03_mature_22_indicators_and_polito_profiles.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.present_window` | `[2010, 2019]` |
| `metric.commercial_blockbuster_patents` | `11` |
| `metric.legal_fortress_patents` | `32` |
| `metric.mature_patents_profiled` | `1084` |
| `metric.median_claim_1_words` | `767.0` |
| `metric.rd_pioneer_patents` | `108` |

## 2. Generated Artifacts

- `step3_present_valuation/outputs/run_03_mature_profiles/prod/mature_22_indicators_and_polito_profiles.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/top_50_seminal_patents_fortress_vs_pioneer.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/firm_mature_polito_subscore_profiles.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/fig_03_polito_subscores_and_claim1_breadth.png`

## 3. Empirical Tables & Samples for Review

### Top 15 Seminal Mature Patents: PoliTo-Leonardo `(S_Tech, S_Legal, S_Econ)` & Archetype

| docdb_family_id | primary_firm | priority_year | cpc4 | S_Tech | S_Legal | S_Econ | PoliTo_Composite | patent_archetype | claim_1_words |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 55401446 | MBL | 2014 | B25J | 96.46 | 69.38 | 94.98 | 86.94 | R&D Pioneer | 175.0 |
| 54698958 | ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 2014 | F15B | 85.4 | 72.29 | 85.04 | 80.91 | R&D Pioneer | 453.0 |
| 59056072 | MBL | 2015 | B25J | 92.48 | 69.58 | 78.88 | 80.31 | R&D Pioneer | 81.0 |
| 43618099 | SOFTBANK / ALDEBARAN | 2010 | B25J | 88.15 | 54.43 | 96.58 | 79.72 | R&D Pioneer |  |
| 43707816 | SOFTBANK / ALDEBARAN | 2010 | A63F | 84.83 | 57.68 | 91.45 | 77.99 | R&D Pioneer | 1173.0 |
| 55458895 | ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 2014 | B25J | 86.32 | 61.91 | 84.66 | 77.63 | R&D Pioneer | 649.0 |
| 51625212 | EKSO BIONICS | 2013 | A61H | 70.71 | 69.22 | 92.16 | 77.36 | Commercial Blockbuster | 683.0 |
| 51894269 | ENGINEERING FUTURE TECHNOLOGIES | 2013 | B25J | 85.27 | 61.52 | 85.28 | 77.36 | R&D Pioneer | 1475.0 |
| 51022794 | SOFTBANK / ALDEBARAN | 2014 | B25J | 86.11 | 62.01 | 83.76 | 77.29 | R&D Pioneer | 774.0 |
| 73650685 | BEYOND IMAGINATION | 2019 | H04L | 75.46 | 69.46 | 86.38 | 77.1 | Commercial Blockbuster | 102.0 |
| 46785533 | SOFTBANK / ALDEBARAN | 2012 | G10L | 87.1 | 55.16 | 87.36 | 76.54 | R&D Pioneer |  |
| 50628738 | SOFTBANK / ALDEBARAN | 2014 | B25J | 84.53 | 65.57 | 79.4 | 76.5 | R&D Pioneer | 606.0 |
| 51167815 | SOFTBANK / ALDEBARAN | 2014 | G05D | 83.24 | 55.05 | 90.32 | 76.2 | R&D Pioneer | 1866.0 |
| 50628739 | SOFTBANK / ALDEBARAN | 2014 | G10L | 81.0 | 57.87 | 87.79 | 75.55 | R&D Pioneer | 527.0 |
| 50628742 | SOFTBANK / ALDEBARAN | 2014 | G10L | 87.57 | 55.32 | 83.14 | 75.34 | R&D Pioneer | 1515.0 |

### Top 20 Corporate Portfolios on Mature PoliTo Sub-Scores

| firm | mature_families | S_Tech_mean | S_Legal_mean | S_Econ_mean | PoliTo_Composite_mean | fortress_share | pioneer_share |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| UBTECH ROBOTICS | 40 | 61.425 | 54.381 | 57.689 | 57.831 | 0.0 | 0.225 |
| SOFTBANK / ALDEBARAN | 31 | 69.408 | 55.281 | 83.9 | 69.53 | 0.0 | 0.581 |
| DISNEY | 12 | 67.647 | 62.361 | 57.926 | 62.645 | 0.0 | 0.167 |
| KAWASAKI HEAVY INDUSTRIES | 12 | 52.084 | 53.689 | 59.962 | 55.245 | 0.0 | 0.167 |
| TOYOTA | 12 | 46.177 | 57.986 | 51.832 | 51.998 | 0.0 | 0.0 |
| HONDA | 11 | 58.158 | 55.614 | 65.205 | 59.659 | 0.091 | 0.545 |
| UNION BROTHER MACHINERY | 10 | 63.374 | 55.063 | 72.375 | 63.603 | 0.0 | 0.2 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | 10 | 43.905 | 31.55 | 44.3 | 39.919 | 0.0 | 0.0 |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 6 | 58.717 | 54.685 | 60.41 | 57.938 | 0.0 | 0.333 |
| SHANGHAI XPARTNER ROBOTICS | 6 | 45.895 | 33.978 | 56.245 | 45.372 | 0.0 | 0.0 |
| SAMSUNG | 5 | 71.6 | 57.794 | 75.116 | 68.168 | 0.0 | 0.6 |
| GOOGLE | 5 | 65.298 | 61.12 | 55.75 | 60.724 | 0.0 | 0.2 |
| BEIJING GUANGNIAN WUXIAN SCIENCE TECHNOLOGY | 5 | 50.902 | 47.006 | 44.3 | 47.404 | 0.0 | 0.0 |
| THK | 4 | 50.2 | 59.465 | 53.55 | 54.402 | 0.25 | 0.0 |
| GUILIN KAIGE INFORMATION TECHNOLOGY | 4 | 53.522 | 50.978 | 44.3 | 49.602 | 0.0 | 0.0 |
| SHENZHEN XINGZHE ROBOT TECHNOLOGY | 4 | 47.002 | 50.978 | 44.3 | 47.428 | 0.25 | 0.0 |
| KUNSHAN TAMI ROBOT | 4 | 49.228 | 35.692 | 44.3 | 43.073 | 0.0 | 0.0 |
| SHANGHAI KAIWO ROBOT TECHNOLOGY | 4 | 37.15 | 33.05 | 44.3 | 38.168 | 0.0 | 0.0 |
| SHENZHEN KUANG CHI HEZHONG TECHNOLOGY | 3 | 55.61 | 45.317 | 69.587 | 56.837 | 0.0 | 0.0 |
| X DEVELOPMENT | 3 | 63.167 | 61.12 | 44.3 | 56.197 | 0.0 | 0.0 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `top_50_seminal_patents_fortress_vs_pioneer.csv` to separate Legal Fortresses (FTO barriers) from R&D Pioneers (technical foundations).
- [ ] Confirm Step 3 Present Valuation (`Gate 3`) is complete before launching Step 4 (`make step4-run01 ENV=PROD`) for Ex-Ante Future Scoring.
