# Feedback Packet — `STEP3-RUN03-PROD`

- **Date (UTC):** `2026-12-01 14:44 UTC`
- **Environment:** `PROD`
- **Script:** `step3_present_valuation/scripts/run_03_mature_22_indicators_and_polito_profiles.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.present_window` | `[2010, 2018]` |
| `metric.claim_1_coverage_pct` | `0.34` |
| `metric.claim_1_valid_families` | `3` |
| `metric.commercial_blockbuster_patents` | `4` |
| `metric.legal_fortress_patents` | `29` |
| `metric.mature_patents_profiled` | `886` |
| `metric.median_claim_1_words` | `81.0` |
| `metric.rd_pioneer_patents` | `96` |

## 2. Generated Artifacts

- `step3_present_valuation/outputs/run_03_mature_profiles/prod/mature_22_indicators_and_polito_profiles.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/top_50_seminal_patents_fortress_vs_pioneer.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/firm_mature_polito_subscore_profiles.csv`
- `step3_present_valuation/outputs/run_03_mature_profiles/prod/fig_03_polito_subscores_and_claim1_breadth.png`

## 3. Empirical Tables & Samples for Review

### Top 15 Seminal Mature Patents: PoliTo-Leonardo `(S_Tech, S_Legal, S_Econ)` & Archetype

| docdb_family_id | primary_firm | priority_year | cpc4 | S_Tech | S_Legal | S_Econ | PoliTo_Composite | patent_archetype | claim_1_words |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 55401446 | MBL | 2014 | B25J | 96.58 | 60.14 | 94.33 | 83.68 | R&D Pioneer | 175.0 |
| 43618099 | SOFTBANK / ALDEBARAN | 2010 | B25J | 88.16 | 55.39 | 96.09 | 79.88 | R&D Pioneer |  |
| 59056072 | MBL | 2015 | B25J | 92.75 | 65.35 | 78.3 | 78.8 | R&D Pioneer | 81.0 |
| 54698958 | ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 2014 | F15B | 85.34 | 64.99 | 84.65 | 78.33 | R&D Pioneer |  |
| 51894269 | ENGINEERING FUTURE TECHNOLOGIES S L | 2013 | B25J | 85.18 | 64.99 | 84.8 | 78.32 | R&D Pioneer |  |
| 43707816 | SOFTBANK / ALDEBARAN | 2010 | A63F | 84.84 | 57.52 | 90.89 | 77.75 | R&D Pioneer |  |
| 51167815 | SOFTBANK / ALDEBARAN | 2014 | G05D | 83.16 | 56.99 | 90.09 | 76.75 | R&D Pioneer |  |
| 46785533 | SOFTBANK / ALDEBARAN | 2012 | G10L | 87.07 | 56.19 | 86.8 | 76.69 | R&D Pioneer |  |
| 55719526 | GOERTEK | 2015 | B25J | 82.85 | 64.99 | 80.46 | 76.1 | R&D Pioneer |  |
| 51625212 | EKSO BIONICS | 2013 | A61H | 70.77 | 64.99 | 91.73 | 75.83 | Commercial Blockbuster |  |
| 50628742 | SOFTBANK / ALDEBARAN | 2014 | G10L | 87.48 | 56.62 | 82.61 | 75.57 | R&D Pioneer |  |
| 43829315 | 奥尔德巴伦机器人股份公司 | 2010 | B25J | 79.69 | 57.88 | 88.84 | 75.47 | R&D Pioneer |  |
| 51022794 | SOFTBANK / ALDEBARAN | 2014 | B25J | 86.0 | 57.04 | 83.18 | 75.41 | R&D Pioneer |  |
| 43739001 | UNIVERSITY / INDIVIDUAL | 2010 | B05B | 77.6 | 57.12 | 89.08 | 74.6 | R&D Pioneer |  |
| 44359864 | SOFTBANK / ALDEBARAN | 2010 | B25J | 74.36 | 57.88 | 90.91 | 74.38 | R&D Pioneer |  |

### Top 20 Corporate Portfolios on Mature PoliTo Sub-Scores

| firm | mature_families | S_Tech_mean | S_Legal_mean | S_Econ_mean | PoliTo_Composite_mean | fortress_share | pioneer_share |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SOFTBANK / ALDEBARAN | 31 | 69.46 | 49.561 | 83.486 | 67.503 | 0.0 | 0.677 |
| UBTECH ROBOTICS | 19 | 63.741 | 52.922 | 63.354 | 60.005 | 0.0 | 0.368 |
| TOYOTA | 12 | 46.561 | 58.782 | 51.394 | 52.246 | 0.0 | 0.083 |
| DISNEY | 11 | 67.665 | 62.926 | 58.063 | 62.885 | 0.0 | 0.182 |
| UNION BROTHER MACHINERY | 10 | 63.517 | 55.906 | 71.702 | 63.708 | 0.0 | 0.2 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | 10 | 44.521 | 32.33 | 43.92 | 40.256 | 0.0 | 0.0 |
| HONDA | 9 | 59.032 | 56.343 | 64.866 | 60.082 | 0.111 | 0.556 |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 6 | 59.067 | 52.453 | 60.002 | 57.175 | 0.0 | 0.333 |
| KAWASAKI HEAVY INDUSTRIES | 6 | 47.213 | 50.89 | 58.117 | 52.073 | 0.0 | 0.167 |
| SHANGHAI XPARTNER ROBOTICS | 6 | 46.36 | 34.77 | 55.805 | 45.643 | 0.0 | 0.0 |
| SAMSUNG | 5 | 71.812 | 58.178 | 74.746 | 68.246 | 0.0 | 0.6 |
| GOOGLE | 5 | 65.448 | 61.97 | 55.302 | 60.906 | 0.0 | 0.2 |
| BEIJING GUANGNIAN WUXIAN SCIENCE TECHNOLOGY | 5 | 51.242 | 47.842 | 43.92 | 47.67 | 0.0 | 0.0 |
| THK | 4 | 50.293 | 56.512 | 53.095 | 53.3 | 0.25 | 0.25 |
| SHENZHEN XINGZHE ROBOT TECHNOLOGY | 4 | 46.872 | 51.81 | 43.92 | 47.535 | 0.25 | 0.0 |
| KUNSHAN TAMI ROBOT | 4 | 49.742 | 36.49 | 43.92 | 43.382 | 0.0 | 0.0 |
| SHANGHAI KAIWO ROBOT TECHNOLOGY | 4 | 37.382 | 33.83 | 43.92 | 38.38 | 0.0 | 0.0 |
| SHENZHEN KUANG CHI HEZHONG TECHNOLOGY | 3 | 56.08 | 46.143 | 69.1 | 57.107 | 0.0 | 0.0 |
| X DEVELOPMENT | 3 | 63.42 | 61.97 | 43.92 | 56.437 | 0.0 | 0.0 |
| DOUBLE GIKEN | 3 | 42.547 | 61.97 | 62.75 | 55.753 | 0.0 | 0.0 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `top_50_seminal_patents_fortress_vs_pioneer.csv` to separate Legal Fortresses (FTO barriers) from R&D Pioneers (technical foundations).
- [ ] Confirm Step 3 Present Valuation (`Gate 3`) is complete before launching Step 4 (`make step4-run01 ENV=PROD`) for Ex-Ante Future Scoring.
