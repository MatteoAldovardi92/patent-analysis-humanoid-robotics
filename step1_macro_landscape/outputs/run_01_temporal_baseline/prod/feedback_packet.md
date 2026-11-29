# Feedback Packet — `STEP1-RUN01-PROD`

- **Date (UTC):** `2026-11-29 15:18 UTC`
- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_01_temporal_dynamics_and_baseline.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.lagged_grant_window` | `[2010, 2017]` |
| `param.last_complete_year` | `2022` |
| `param.strict_pi` | `True` |
| `param.year_max` | `2025` |
| `param.year_min` | `2000` |
| `metric.cohort_source` | `/home/jovyan/lost+found/patent-analysis-humanoid-robotics/step0_sector_delimitation/outputs/frozen/prod/step0_master_families.csv` |
| `metric.complete_window` | `2000-2022` |
| `metric.patstat_family_cum_growth_pct` | `174.17` |
| `metric.sector_families_complete` | `2100` |
| `metric.sector_family_cagr_pct` | `7.5` |
| `metric.sector_family_cum_growth_pct` | `391.18` |
| `metric.sector_pct_route_share_pct` | `13.48` |

## 2. Generated Artifacts

- `step1_macro_landscape/outputs/run_01_temporal_baseline/prod/annual_volume_and_growth.csv`
- `step1_macro_landscape/outputs/run_01_temporal_baseline/prod/growth_summary_vs_patstat.csv`
- `step1_macro_landscape/outputs/run_01_temporal_baseline/prod/scope_profile_comparison.csv`
- `step1_macro_landscape/outputs/run_01_temporal_baseline/prod/family_citation_skewness_by_year.csv`
- `step1_macro_landscape/outputs/run_01_temporal_baseline/prod/fig_01_volume_and_pct_dual.png`
- `step1_macro_landscape/outputs/run_01_temporal_baseline/prod/fig_02_cumulative_growth_vs_patstat.png`

## 3. Empirical Tables & Samples for Review

### Growth Summary vs. Global PATSTAT Baseline (Complete Window)

| level | scope | year_start | year_end_complete | n_start | n_end_complete | total_complete_window | cum_growth_pct | cagr_pct | pct_route_share_pct |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| family | Humanoid robotics | 2000 | 2022 | 34.0 | 167.0 | 2100 | 391.18 | 7.5 | 13.48 |
| family | all patents | 2000 | 2022 | 800986.0 | 2196024.0 | 30988860 | 174.17 | 4.69 | 13.74 |
| application | Humanoid robotics | 2000 | 2022 | 22.0 | 224.0 | 3437 | 918.18 | 11.12 | 7.91 |
| application | all patents | 2000 | 2022 | 1492600.0 | 3332890.0 | 53396599 | 123.29 | 3.72 | 7.89 |

### Step 1 Scope Profile Benchmark (`T02 [cell 20]`)

| scope | level | n_complete | pct_share_pct | grant_rate_complete_pct | grant_rate_mature_window_pct | mean_family_size |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Humanoid robotics | family | 2100 | 13.48 | 63.9 | 61.26 | 1.68 |
| Humanoid robotics | application | 3437 | 7.91 | 59.97 | 58.05 | 4.23 |
| all patents | family | 30988860 | 13.74 | 53.82 | 54.35 | 1.74 |
| all patents | application | 53396599 | 7.89 | 51.58 | 52.96 | 4.79 |

### Family Forward-Citation Skewness by Priority Year (`T10 [cell 28]`)

| year | families | mean_citations | median_citations | share_cited_pct | max_citations |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2011.0 | 55.0 | 22.89 | 7.0 | 94.55 | 581.0 |
| 2012.0 | 65.0 | 10.92 | 6.0 | 89.23 | 82.0 |
| 2013.0 | 52.0 | 12.65 | 9.0 | 88.46 | 63.0 |
| 2014.0 | 99.0 | 17.95 | 7.0 | 90.91 | 355.0 |
| 2015.0 | 91.0 | 8.78 | 5.0 | 86.81 | 135.0 |
| 2016.0 | 154.0 | 7.42 | 4.0 | 81.82 | 50.0 |
| 2017.0 | 153.0 | 6.9 | 4.0 | 92.16 | 54.0 |
| 2018.0 | 140.0 | 6.49 | 4.0 | 85.71 | 43.0 |
| 2019.0 | 198.0 | 6.21 | 4.0 | 85.35 | 101.0 |
| 2020.0 | 180.0 | 4.13 | 2.0 | 74.44 | 25.0 |
| 2021.0 | 176.0 | 3.8 | 2.0 | 76.14 | 28.0 |
| 2022.0 | 167.0 | 3.12 | 2.0 | 74.85 | 34.0 |
| 2023.0 | 230.0 | 1.79 | 1.0 | 53.04 | 24.0 |
| 2024.0 | 520.0 | 1.31 | 1.0 | 51.73 | 22.0 |
| 2025.0 | 951.0 | 0.54 | 0.0 | 27.55 | 12.0 |

## 4. Decision Checklist Before Next Run

- [ ] Verify empirical publication drop-off and confirm `last_complete_year: 2022` in `config/pipeline_config.yaml`.
- [ ] Compare Humanoid Robotics cumulative growth & PCT share against global PATSTAT (`ipr_type='PI'`).
- [ ] Proceed to Step 1 Run 02 (`make step1-run02 ENV=PROD`) for Technology Mix, SRTA & Innovation Maturity Matrix.
