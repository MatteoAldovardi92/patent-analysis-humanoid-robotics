# Feedback Packet — `STEP3-RUN01-PROD`

- **Date (UTC):** `2026-12-13 15:15 UTC`
- **Environment:** `PROD`
- **Script:** `step3_present_valuation/scripts/run_01_grant_lag_and_panel_calibration.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.configured_present_window` | `[2010, 2018]` |
| `param.max_scored_firms` | `25` |
| `param.min_families_gate` | `8` |
| `param.suggested_empirical_window` | `[2010, 2018]` |
| `metric.scored_corporate_panel_firms` | `8` |
| `metric.total_families_in_configured_window` | `957` |
| `metric.young_startup_watchlist_firms` | `42` |

## 2. Generated Artifacts

- `step3_present_valuation/outputs/run_01_calibration/prod/priority_year_grant_and_citation_curve.csv`
- `step3_present_valuation/outputs/run_01_calibration/prod/min_families_gate_sensitivity.csv`
- `step3_present_valuation/outputs/run_01_calibration/prod/selected_corporate_panel.csv`
- `step3_present_valuation/outputs/run_01_calibration/prod/young_startup_watchlist.csv`
- `step3_present_valuation/outputs/run_01_calibration/prod/fig_01_ep_grant_lag_and_window.png`

## 3. Empirical Tables & Samples for Review

### EP Grant-Rate & Citation Completeness Curve by Priority Year

| priority_year | docdb_families | ep_applications | ep_grant_rate_pct | fwd3_complete_pct | fwd5_complete_pct | fwd7_complete_pct |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2010.0 | 87.0 | 11.0 | 63.64 | 100.0 | 100.0 | 100.0 |
| 2011.0 | 67.0 | 1.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| 2012.0 | 71.0 | 3.0 | 33.33 | 100.0 | 100.0 | 100.0 |
| 2013.0 | 60.0 | 4.0 | 75.0 | 100.0 | 100.0 | 100.0 |
| 2014.0 | 101.0 | 29.0 | 75.86 | 100.0 | 100.0 | 100.0 |
| 2015.0 | 98.0 | 7.0 | 42.86 | 100.0 | 100.0 | 99.0 |
| 2016.0 | 165.0 | 10.0 | 70.0 | 100.0 | 98.8 | 98.8 |
| 2017.0 | 160.0 | 2.0 | 50.0 | 100.0 | 100.0 | 84.4 |
| 2018.0 | 148.0 | 5.0 | 80.0 | 100.0 | 100.0 | 47.3 |
| 2019.0 | 210.0 | 8.0 | 12.5 | 100.0 | 87.1 | 0.0 |
| 2020.0 | 197.0 | 9.0 | 66.67 | 100.0 | 51.3 | 0.0 |
| 2021.0 | 188.0 | 6.0 | 16.67 | 91.5 | 0.0 | 0.0 |
| 2022.0 | 178.0 | 22.0 | 27.27 | 49.4 | 0.0 | 0.0 |
| 2023.0 | 243.0 | 12.0 | 16.67 | 0.0 | 0.0 | 0.0 |
| 2024.0 | 529.0 | 2.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2025.0 | 957.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |

### `MIN_FAMILIES` Portfolio Noise-Gate Sensitivity

| min_families_gate | firms_passing | window_families_covered | sector_window_coverage_pct |
| :--- | :--- | :--- | :--- |
| 5.0 | 14.0 | 158.0 | 16.51 |
| 8.0 | 8.0 | 125.0 | 13.06 |
| 10.0 | 8.0 | 125.0 | 13.06 |
| 15.0 | 4.0 | 88.0 | 9.2 |
| 20.0 | 3.0 | 71.0 | 7.42 |

### Selected `TOP` Corporate Panel (`>= MIN_FAMILIES` in Window)

| rank_by_volume | firm | window_families |
| :--- | :--- | :--- |
| 1 | SOFTBANK / ALDEBARAN | 31 |
| 2 | TOYOTA | 20 |
| 3 | UBTECH ROBOTICS | 20 |
| 4 | HONDA | 17 |
| 5 | SAMSUNG | 14 |
| 6 | DISNEY | 12 |
| 7 | CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | 10 |
| 8 | UNION BROTHER MACHINERY | 10 |

### Young Startup / Emerging Entrant Watchlist (`< MIN_FAMILIES` in Window, Active Recently)

| firm | first_sector_year | families_present_window | families_future_window |
| :--- | :--- | :--- | :--- |
| FOURIER INTELLIGENCE | 2023 | 0 | 91 |
| LIMX DYNAMICS (ZHUJI POWER) | 2023 | 0 | 58 |
| GUANGZHOU LIGONG INDUSTRIAL | 2024 | 0 | 55 |
| FIGURE AI | 2023 | 0 | 51 |
| RENXING ROBOT SHANGHAI | 2025 | 0 | 27 |
| JINGSHI TECHNOLOGY SHANGHAI | 2024 | 0 | 16 |
| LEJU ROBOTICS | 2020 | 0 | 14 |
| JIANGSU YUNMU ZHIZAO TECHNOLOGY | 2023 | 0 | 14 |
| NANJING TETRA ELECTRONIC TECHNOLOGY | 2024 | 0 | 14 |
| SONGYAN POWER BEIJING TECHNOLOGY | 2024 | 0 | 13 |
| BEIJING RENXING ROBOT INNOVATION CENTER | 2024 | 0 | 11 |
| SHENZHEN ZHONGQING ROBOT TECHNOLOGY | 2025 | 0 | 10 |
| XIAOMI ROBOTICS | 2022 | 0 | 10 |
| XPENG ROBOTICS | 2024 | 0 | 9 |
| BEIJING DONGYI ARTIFICIAL INTELLIGENCE TECHNOLOGY | 2025 | 0 | 9 |
| SHANGHAI QINGYUN ROBOT | 2021 | 0 | 9 |
| SHANGHAI XINFU TECHNOLOGY | 2025 | 0 | 9 |
| QITENG ROBOT | 2024 | 0 | 8 |
| JIUGUANG INTELLIGENT BEIJING TECHNOLOGY | 2024 | 0 | 8 |
| AGIBOT (ZHIYUAN ROBOTICS) | 2023 | 0 | 8 |

## 4. Decision Checklist Before Next Run

- [ ] Compare `configured_present_window=[2010, 2018]` against `suggested_empirical_window=[2010, 2018]` in `fig_01_ep_grant_lag_and_window.png`.
- [ ] Confirm `min_families` in `config/pipeline_config.yaml` balances statistical stability against panel breadth.
- [ ] Proceed to Step 3 Run 02 (`make step3-run02 ENV=PROD`) to compute the Clarivate 4D Present Value Score & LOO audit.
