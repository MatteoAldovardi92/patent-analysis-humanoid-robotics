# Feedback Packet — `STEP1-RUN01-PROD`

- **Date (UTC):** `2026-12-13 10:11 UTC`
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
| `metric.sector_families_complete` | `2307` |
| `metric.sector_family_cagr_pct` | `6.9` |
| `metric.sector_family_cum_growth_pct` | `334.15` |
| `metric.sector_pct_route_share_pct` | `14.52` |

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
| family | Humanoid robotics | 2000 | 2022 | 41.0 | 178.0 | 2307 | 334.15 | 6.9 | 14.52 |
| family | all patents | 2000 | 2022 | 800986.0 | 2196024.0 | 30988860 | 174.17 | 4.69 | 13.74 |
| application | Humanoid robotics | 2000 | 2022 | 23.0 | 252.0 | 3951 | 995.65 | 11.5 | 8.28 |
| application | all patents | 2000 | 2022 | 1492600.0 | 3332890.0 | 53396599 | 123.29 | 3.72 | 7.89 |

### Step 1 Scope Profile Benchmark (`T02 [cell 20]`)

| scope | level | n_complete | pct_share_pct | grant_rate_complete_pct | grant_rate_mature_window_pct | mean_family_size |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Humanoid robotics | family | 2307 | 14.52 | 65.11 | 62.55 | 1.76 |
| Humanoid robotics | application | 3951 | 8.28 | 60.92 | 59.02 | 4.73 |
| all patents | family | 30988860 | 13.74 | 53.82 | 54.35 | 1.74 |
| all patents | application | 53396599 | 7.89 | 51.58 | 52.96 | 4.79 |

### Family Forward-Citation Skewness by Priority Year (`T10 [cell 28]`)

| year | families | mean_citations | median_citations | share_cited_pct | max_citations |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2011.0 | 67.0 | 22.13 | 9.0 | 94.03 | 581.0 |
| 2012.0 | 71.0 | 11.15 | 6.0 | 90.14 | 82.0 |
| 2013.0 | 60.0 | 12.08 | 9.0 | 90.0 | 63.0 |
| 2014.0 | 101.0 | 17.85 | 7.0 | 91.09 | 355.0 |
| 2015.0 | 98.0 | 8.82 | 5.0 | 87.76 | 135.0 |
| 2016.0 | 165.0 | 7.61 | 4.0 | 83.03 | 50.0 |
| 2017.0 | 160.0 | 6.84 | 4.0 | 92.5 | 54.0 |
| 2018.0 | 148.0 | 6.61 | 4.0 | 85.81 | 43.0 |
| 2019.0 | 210.0 | 6.22 | 4.0 | 85.71 | 101.0 |
| 2020.0 | 197.0 | 4.66 | 3.0 | 76.14 | 28.0 |
| 2021.0 | 188.0 | 3.85 | 2.0 | 76.6 | 28.0 |
| 2022.0 | 178.0 | 3.08 | 2.0 | 75.84 | 34.0 |
| 2023.0 | 243.0 | 1.73 | 1.0 | 52.26 | 24.0 |
| 2024.0 | 529.0 | 1.3 | 1.0 | 51.42 | 22.0 |
| 2025.0 | 957.0 | 0.54 | 0.0 | 27.59 | 12.0 |

## 4. Decision Checklist Before Next Run

- [ ] Verify empirical publication drop-off and confirm `last_complete_year: 2022` in `config/pipeline_config.yaml`.
- [ ] Compare Humanoid Robotics cumulative growth & PCT share against global PATSTAT (`ipr_type='PI'`).
- [ ] Proceed to Step 1 Run 02 (`make step1-run02 ENV=PROD`) for Technology Mix, SRTA & Innovation Maturity Matrix.
