# Feedback Packet — `STEP3-RUN03-PROD`

- **Date (UTC):** `2026-12-01 10:24 UTC`
- **Environment:** `PROD`
- **Script:** `step3_present_valuation/scripts/run_03_mature_22_indicators_and_polito_profiles.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.present_window` | `[2010, 2018]` |
| `metric.commercial_blockbuster_patents` | `9` |
| `metric.legal_fortress_patents` | `29` |
| `metric.mature_patents_profiled` | `886` |
| `metric.median_claim_1_words` | `790.0` |
| `metric.rd_pioneer_patents` | `84` |

## 2. Generated Artifacts

- `step3_present_valuation/outputs/run_03_mature_profiles/prod/mature_22_indicators_and_polito_profiles.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/top_50_seminal_patents_fortress_vs_pioneer.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/firm_mature_polito_subscore_profiles.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/fig_03_polito_subscores_and_claim1_breadth.png`

## 3. Empirical Tables & Samples for Review

### Top 15 Seminal Mature Patents: PoliTo-Leonardo `(S_Tech, S_Legal, S_Econ)` & Archetype

| docdb_family_id | primary_firm | priority_year | cpc4 | S_Tech | S_Legal | S_Econ | PoliTo_Composite | patent_archetype | claim_1_words |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 55401446 | MBL | 2014 | B25J | 96.58 | 70.69 | 94.33 | 87.2 | R&D Pioneer | 175.0 |
| 54698958 | ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 2014 | F15B | 85.34 | 73.54 | 84.65 | 81.18 | Commercial Blockbuster | 453.0 |
| 59056072 | MBL | 2015 | B25J | 92.75 | 70.63 | 78.3 | 80.56 | R&D Pioneer | 81.0 |
| 43618099 | SOFTBANK / ALDEBARAN | 2010 | B25J | 88.16 | 54.75 | 96.09 | 79.67 | R&D Pioneer |  |
| 43707816 | SOFTBANK / ALDEBARAN | 2010 | A63F | 84.84 | 58.11 | 90.89 | 77.95 | R&D Pioneer | 1173.0 |
| 55458895 | ATR ADVANCED TELECOMM RES INST | 2014 | B25J | 86.28 | 62.95 | 84.24 | 77.82 | R&D Pioneer | 649.0 |
| 51625212 | EKSO BIONICS | 2013 | A61H | 70.77 | 70.15 | 91.73 | 77.55 | Commercial Blockbuster | 683.0 |
| 51022794 | SOFTBANK / ALDEBARAN | 2014 | B25J | 86.0 | 62.87 | 83.18 | 77.35 | R&D Pioneer | 774.0 |
| 51894269 | ENGINEERING FUTURE TECHNOLOGIES S L | 2013 | B25J | 85.18 | 61.67 | 84.8 | 77.22 | R&D Pioneer | 1475.0 |
| 50628738 | SOFTBANK / ALDEBARAN | 2014 | B25J | 84.36 | 66.79 | 78.94 | 76.7 | R&D Pioneer | 606.0 |
| 46785533 | SOFTBANK / ALDEBARAN | 2012 | G10L | 87.07 | 55.55 | 86.8 | 76.47 | R&D Pioneer |  |
| 51167815 | SOFTBANK / ALDEBARAN | 2014 | G05D | 83.16 | 55.21 | 90.09 | 76.15 | R&D Pioneer | 1866.0 |
| 50628739 | SOFTBANK / ALDEBARAN | 2014 | G10L | 81.03 | 59.16 | 87.32 | 75.84 | R&D Pioneer | 527.0 |
| 50588609 | SOFTBANK / ALDEBARAN | 2014 | B25J | 83.77 | 48.79 | 93.23 | 75.26 | R&D Pioneer | 1362.0 |
| 43829315 | 奥尔德巴伦机器人股份公司 | 2010 | B25J | 79.69 | 57.22 | 88.84 | 75.25 | R&D Pioneer | 1393.0 |

### Top 20 Corporate Portfolios on Mature PoliTo Sub-Scores

| firm | mature_families | S_Tech_mean | S_Legal_mean | S_Econ_mean | PoliTo_Composite_mean | fortress_share | pioneer_share |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SOFTBANK / ALDEBARAN | 31 | 69.46 | 56.001 | 83.486 | 69.649 | 0.0 | 0.484 |
| UBTECH ROBOTICS | 19 | 63.741 | 52.282 | 63.354 | 59.793 | 0.0 | 0.368 |
| TOYOTA | 12 | 46.561 | 58.195 | 51.394 | 52.051 | 0.0 | 0.083 |
| DISNEY | 11 | 67.665 | 62.705 | 58.063 | 62.811 | 0.0 | 0.182 |
| UNION BROTHER MACHINERY | 10 | 63.517 | 55.266 | 71.702 | 63.496 | 0.0 | 0.2 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | 10 | 44.521 | 31.69 | 43.92 | 40.044 | 0.0 | 0.0 |
| HONDA | 9 | 59.032 | 55.703 | 64.866 | 59.866 | 0.111 | 0.556 |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 6 | 59.067 | 55.195 | 60.002 | 58.088 | 0.0 | 0.167 |
| KAWASAKI HEAVY INDUSTRIES | 6 | 47.213 | 51.955 | 58.117 | 52.428 | 0.0 | 0.0 |
| SHANGHAI XPARTNER ROBOTICS | 6 | 46.36 | 34.13 | 55.805 | 45.433 | 0.0 | 0.0 |
| SAMSUNG | 5 | 71.812 | 57.966 | 74.746 | 68.176 | 0.0 | 0.6 |
| GOOGLE | 5 | 65.448 | 61.33 | 55.302 | 60.692 | 0.0 | 0.2 |
| BEIJING GUANGNIAN WUXIAN SCIENCE TECHNOLOGY | 5 | 51.242 | 47.202 | 43.92 | 47.454 | 0.0 | 0.0 |
| THK | 4 | 50.293 | 59.93 | 53.095 | 54.438 | 0.25 | 0.0 |
| SHENZHEN XINGZHE ROBOT TECHNOLOGY | 4 | 46.872 | 51.17 | 43.92 | 47.32 | 0.25 | 0.0 |
| KUNSHAN TAMI ROBOT | 4 | 49.742 | 35.85 | 43.92 | 43.172 | 0.0 | 0.0 |
| SHANGHAI KAIWO ROBOT TECHNOLOGY | 4 | 37.382 | 33.19 | 43.92 | 38.162 | 0.0 | 0.0 |
| SHENZHEN KUANG CHI HEZHONG TECHNOLOGY | 3 | 56.08 | 45.453 | 69.1 | 56.88 | 0.0 | 0.0 |
| X DEVELOPMENT | 3 | 63.42 | 61.33 | 43.92 | 56.223 | 0.0 | 0.0 |
| DOUBLE GIKEN | 3 | 42.547 | 61.33 | 62.75 | 55.543 | 0.0 | 0.0 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `top_50_seminal_patents_fortress_vs_pioneer.csv` to separate Legal Fortresses (FTO barriers) from R&D Pioneers (technical foundations).
- [ ] Confirm Step 3 Present Valuation (`Gate 3`) is complete before launching Step 4 (`make step4-run01 ENV=PROD`) for Ex-Ante Future Scoring.
