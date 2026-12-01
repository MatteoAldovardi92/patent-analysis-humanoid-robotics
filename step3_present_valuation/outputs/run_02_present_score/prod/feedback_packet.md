# Feedback Packet — `STEP3-RUN02-PROD`

- **Date (UTC):** `2026-12-01 10:23 UTC`
- **Environment:** `PROD`
- **Script:** `step3_present_valuation/scripts/run_02_clarivate_4d_present_score.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.min_families` | `10` |
| `param.present_window` | `[2010, 2018]` |
| `param.primary_method` | `rrf` |
| `param.weights` | `{'influence': 0.4, 'globalization': 0.25, 'success': 0.2, 'volume': 0.15}` |
| `metric.mean_vs_rrf_spearman_r` | `1.0` |
| `metric.min_sensitivity_spearman_r` | `0.7714` |
| `metric.scored_firms` | `6` |
| `metric.sector_blocking_families_flagged` | `169` |

## 2. Generated Artifacts

- `step3_present_valuation/outputs/run_02_present_score/prod/clarivate_4d_present_scores.csv`
- `step3_present_valuation/outputs/run_02_present_score/prod/present_score_refinements_extras.csv`
- `step3_present_valuation/outputs/run_02_present_score/prod/loo_and_weight_sensitivity_spearman.csv`
- `step3_present_valuation/outputs/run_02_present_score/prod/mature_window_family_metrics.csv`
- `step3_present_valuation/outputs/run_02_present_score/prod/fig_02_present_score_mean_vs_rrf.png`

## 3. Empirical Tables & Samples for Review

### Clarivate 4D Present Value Leaderboard (`mean` vs `rrf`)

| firm | families_in_window | volume | influence | success | globalization | present_score_mean | rank_mean | present_score_rrf | rank_rrf | present_score_primary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SOFTBANK / ALDEBARAN | 31 | 0.03499 | 1.7226 | 0.7241 | 10.355 | 185.84 | 1 | 87.73 | 1 | 87.73 |
| DISNEY | 11 | 0.01242 | 2.7812 | 1.0 | 1.273 | 126.97 | 2 | 86.41 | 2 | 86.41 |
| UBTECH ROBOTICS | 19 | 0.02144 | 1.722 | 0.8421 | 1.684 | 104.2 | 3 | 79.24 | 3 | 79.24 |
| UNION BROTHER MACHINERY | 10 | 0.01129 | 1.5176 | 0.9 | 2.1 | 94.92 | 4 | 76.92 | 4 | 76.92 |
| TOYOTA | 12 | 0.01354 | 0.6822 | 0.8333 | 1.333 | 65.18 | 5 | 68.62 | 5 | 68.62 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | 10 | 0.01129 | 0.1705 | 0.0 | 1.0 | 22.89 | 6 | 59.13 | 6 | 59.13 |

### Refinement Indicators (`blocking_share`, `ep_states`, `quadrilateral_share`)

| firm | volume_change_pp | fwd3_norm | fwd7_norm | applicant_share_ep | blocking_share | share_of_sector_blocking | family_success | ep_states | quadrilateral_share |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SOFTBANK / ALDEBARAN | -5.135 | 1.4043 | 1.9387 | 0.1944 | 0.3548 | 0.0651 | 0.5578 | 13.33 | 0.9355 |
| DISNEY | -2.064 | 3.2879 | 2.789 | 0.0 | 0.1818 | 0.0118 | 1.0 | 10.0 | 0.0 |
| UBTECH ROBOTICS | 3.238 | 1.9055 | 0.7834 | 0.0 | 0.0526 | 0.0059 | 0.8421 |  | 0.0 |
| UNION BROTHER MACHINERY | 1.707 | 1.6872 | 1.0749 | 0.0 | 0.1 | 0.0059 | 0.9 |  | 0.0 |
| TOYOTA | -2.855 | 0.5946 | 0.6705 | 0.0 | 0.0833 | 0.0059 | 0.8333 |  | 0.0 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | -2.02 | 0.0991 | 0.1495 |  | 0.1 | 0.0059 | 0.0 |  | 0.0 |

### Leave-One-Out (`LOO`) & Weight Sensitivity Spearman $r_s$ Suite

| variant | aggregation_method | spearman_r_vs_baseline | p_value | rank_1_firm | max_rank_shift_positions |
| :--- | :--- | :--- | :--- | :--- | :--- |
| baseline_impact_first | rrf | 1.0 | 0.0 | SOFTBANK / ALDEBARAN | 0 |
| equal_weights | rrf | 1.0 | 0.0 | SOFTBANK / ALDEBARAN | 0 |
| size_first | rrf | 0.9429 | 0.0048 | SOFTBANK / ALDEBARAN | 1 |
| LOO_without_volume | rrf | 0.8857 | 0.0188 | DISNEY | 1 |
| LOO_without_influence | rrf | 0.7714 | 0.0724 | SOFTBANK / ALDEBARAN | 2 |
| LOO_without_success | rrf | 1.0 | 0.0 | SOFTBANK / ALDEBARAN | 0 |
| LOO_without_globalization | rrf | 0.9429 | 0.0048 | DISNEY | 1 |
| refinement_quadrilateral_instead_of_offices | rrf | 0.9429 | 0.0048 | DISNEY | 1 |
| refinement_plus_blocking_patents | rrf | 0.9429 | 0.0048 | SOFTBANK / ALDEBARAN | 1 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect divergences between `rank_mean` (rewards massive volume) and `rank_rrf` (rewards well-rounded quality).
- [ ] Verify LOO rank stability (`min_sensitivity_spearman_r`) and check high `blocking_share` firms for FTO threats.
- [ ] Proceed to Step 3 Run 03 (`make step3-run03 ENV=PROD`) for Mature 22 Patent Quality Indicators & PoliTo-Leonardo Profiles.
