# Feedback Packet — `STEP4-RUN01-PROD`

- **Date (UTC):** `2026-12-01 14:50 UTC`
- **Environment:** `PROD`
- **Script:** `step4_future_scoring/scripts/run_01_ex_ante_feature_store.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.future_window` | `[2020, 2025]` |
| `param.prior_window` | `[2015, 2019]` |
| `param.recomb_burn_in_year` | `2005` |
| `param.zero_leakage_verified` | `True` |
| `metric.families_extracted` | `3801` |
| `metric.novel_recomb_families` | `104` |
| `metric.recent_future_window_families` | `2224` |
| `metric.semantic_novelty_populated` | `3734` |

## 2. Generated Artifacts

- `step4_future_scoring/outputs/run_01_ex_ante_features/prod/ex_ante_patent_features_t0.csv`
- `step4_future_scoring/outputs/run_01_ex_ante_features/prod/historical_ex_post_targets.csv`
- `step4_future_scoring/outputs/run_01_ex_ante_features/prod/company_owners_harmonized.csv`
- `step4_future_scoring/outputs/run_01_ex_ante_features/prod/hot_subfield_acceleration_table.csv`
- `step4_future_scoring/outputs/run_01_ex_ante_features/prod/fig_01_ex_ante_novelty_and_subfield_surge.png`

## 3. Empirical Tables & Samples for Review

### Fastest-Accelerating CPC4 Subfields (`Future` vs `Prior` Window)

| cpc4 | families_prior_window | families_future_window | growth_ratio |
| :--- | :--- | :--- | :--- |
| Y02P | 1 | 27 | 14.0 |
| F16H | 1 | 21 | 11.0 |
| F16F | 0 | 7 | 8.0 |
| Y02A | 0 | 7 | 8.0 |
| B60F | 0 | 5 | 6.0 |
| H02J | 0 | 5 | 6.0 |
| G06N | 2 | 16 | 5.667 |
| H02K | 2 | 15 | 5.333 |
| A61G | 0 | 4 | 5.0 |
| G06T | 1 | 8 | 4.5 |
| A61L | 0 | 3 | 4.0 |
| G01C | 0 | 3 | 4.0 |
| G06Q | 0 | 3 | 4.0 |
| G06V | 3 | 14 | 3.75 |
| B60K | 1 | 6 | 3.5 |

## 4. Decision Checklist Before Next Run

- [ ] Confirm `novel_recomb` (`NR`) executed in single-pass BigQuery SQL and inspect top-growing `cpc4` subfields.
- [ ] Proceed to Step 4 Run 02 (`make step4-run02 ENV=PROD`) for Family A: Econometric Models & Rule-Based Future Scorecard.
