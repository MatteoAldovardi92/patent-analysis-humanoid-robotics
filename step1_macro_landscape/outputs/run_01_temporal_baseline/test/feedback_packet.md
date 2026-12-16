# Feedback Packet — `STEP1-RUN01-TEST`

- **Date (UTC):** `2026-11-29 15:16 UTC`
- **Environment:** `TEST`
- **Script:** `step1_macro_landscape/scripts/run_01_temporal_dynamics_and_baseline.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.lagged_grant_window` | `[2010, 2017]` |
| `param.last_complete_year` | `2022` |
| `param.strict_pi` | `True` |
| `param.year_max` | `2025` |
| `param.year_min` | `2000` |
| `metric.cohort_source` | `/home/jovyan/lost+found/patent-analysis-humanoid-robotics/step0_sector_delimitation/outputs/run_01_query_v12/test/v12_families.csv` |
| `metric.complete_window` | `2000-2022` |
| `metric.patstat_family_cum_growth_pct` | `421.13` |
| `metric.sector_families_complete` | `13` |
| `metric.sector_family_cagr_pct` | `nan` |
| `metric.sector_family_cum_growth_pct` | `-100.0` |
| `metric.sector_pct_route_share_pct` | `0.0` |

## 2. Generated Artifacts

- `step1_macro_landscape/outputs/run_01_temporal_baseline/test/annual_volume_and_growth.csv`
- `step1_macro_landscape/outputs/run_01_temporal_baseline/test/growth_summary_vs_patstat.csv`
- `step1_macro_landscape/outputs/run_01_temporal_baseline/test/scope_profile_comparison.csv`
- `step1_macro_landscape/outputs/run_01_temporal_baseline/test/family_citation_skewness_by_year.csv`
- `step1_macro_landscape/outputs/run_01_temporal_baseline/test/fig_01_volume_and_pct_dual.png`
- `step1_macro_landscape/outputs/run_01_temporal_baseline/test/fig_02_cumulative_growth_vs_patstat.png`

## 3. Empirical Tables & Samples for Review

### Growth Summary vs. Global PATSTAT Baseline (Complete Window)

| level | scope | year_start | year_end_complete | n_start | n_end_complete | total_complete_window | cum_growth_pct | cagr_pct | pct_route_share_pct |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| family | Humanoid robotics | 2000 | 2022 | 2.0 | 0.0 | 13 | -100.0 |  | 0.0 |
| family | all patents | 2000 | 2022 | 2092.0 | 10902.0 | 178005 | 421.13 | 7.79 | 11.28 |
| application | Humanoid robotics | 2000 | 2022 | 2.0 | 0.0 | 14 | -100.0 |  | 0.0 |
| application | all patents | 2000 | 2022 | 1957.0 | 14162.0 | 242928 | 623.66 | 9.41 | 8.13 |

### Step 1 Scope Profile Benchmark (`T02 [cell 20]`)

| scope | level | n_complete | pct_share_pct | grant_rate_complete_pct | grant_rate_mature_window_pct | mean_family_size |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Humanoid robotics | family | 13 | 0.0 | 76.92 | 60.0 | 2.38 |
| Humanoid robotics | application | 14 | 0.0 | 71.43 | 50.0 | 2.79 |
| all patents | family | 178005 | 11.28 | 59.28 | 64.91 | 2.39 |
| all patents | application | 242928 | 8.13 | 56.31 | 61.94 | 3.97 |

### Family Forward-Citation Skewness by Priority Year (`T10 [cell 28]`)

| year | families | mean_citations | median_citations | share_cited_pct | max_citations |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2001.0 | 2.0 | 60.0 | 60.0 | 100.0 | 86.0 |
| 2003.0 | 1.0 | 45.0 | 45.0 | 100.0 | 45.0 |
| 2007.0 | 1.0 | 17.0 | 17.0 | 100.0 | 17.0 |
| 2009.0 | 1.0 | 10.0 | 10.0 | 100.0 | 10.0 |
| 2011.0 | 2.0 | 251.0 | 251.0 | 100.0 | 497.0 |
| 2017.0 | 3.0 | 12.0 | 10.0 | 100.0 | 17.0 |
| 2020.0 | 1.0 | 4.0 | 4.0 | 100.0 | 4.0 |
| 2021.0 | 2.0 | 1.0 | 1.0 | 50.0 | 2.0 |

## 4. Decision Checklist Before Next Run

- [ ] Verify empirical publication drop-off and confirm `last_complete_year: 2022` in `config/pipeline_config.yaml`.
- [ ] Compare Humanoid Robotics cumulative growth & PCT share against global PATSTAT (`ipr_type='PI'`).
- [ ] Proceed to Step 1 Run 02 (`make step1-run02 ENV=PROD`) for Technology Mix, SRTA & Innovation Maturity Matrix.
