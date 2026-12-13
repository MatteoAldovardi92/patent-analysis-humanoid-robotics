# Feedback Packet — `STEP3-RUN02-PROD`

- **Date (UTC):** `2026-12-13 14:40 UTC`
- **Environment:** `PROD`
- **Script:** `step3_present_valuation/scripts/run_02_clarivate_4d_present_score.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.min_families` | `8` |
| `param.present_window` | `[2010, 2018]` |
| `param.primary_method` | `rrf` |
| `param.weights` | `{'influence': 0.4, 'globalization': 0.25, 'success': 0.2, 'volume': 0.15}` |
| `metric.mean_vs_rrf_spearman_r` | `0.9524` |
| `metric.min_sensitivity_spearman_r` | `0.4762` |
| `metric.scored_firms` | `8` |
| `metric.sector_blocking_families_flagged` | `178` |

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
| DISNEY | 12 | 0.01254 | 2.6085 | 1.0 | 1.25 | 120.84 | 2 | 85.71 | 1 | 85.71 |
| SOFTBANK / ALDEBARAN | 31 | 0.03239 | 1.6949 | 0.7241 | 10.355 | 188.54 | 1 | 85.58 | 2 | 85.58 |
| SAMSUNG | 14 | 0.01463 | 2.3128 | 0.6 | 2.571 | 115.7 | 3 | 80.88 | 3 | 80.88 |
| UBTECH ROBOTICS | 20 | 0.0209 | 1.6446 | 0.85 | 1.7 | 101.65 | 4 | 75.81 | 4 | 75.81 |
| HONDA | 17 | 0.01776 | 1.0326 | 0.9412 | 1.706 | 84.75 | 6 | 73.71 | 5 | 73.71 |
| UNION BROTHER MACHINERY | 10 | 0.01045 | 1.4993 | 0.9 | 2.1 | 93.73 | 5 | 73.51 | 6 | 73.51 |
| TOYOTA | 20 | 0.0209 | 0.7285 | 0.85 | 1.2 | 72.0 | 7 | 67.5 | 7 | 67.5 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | 10 | 0.01045 | 0.1716 | 0.0 | 1.0 | 22.79 | 8 | 56.81 | 8 | 56.81 |

### Refinement Indicators (`blocking_share`, `ep_states`, `quadrilateral_share`)

| firm | volume_change_pp | fwd3_norm | fwd7_norm | applicant_share_ep | blocking_share | share_of_sector_blocking | family_success | ep_states | quadrilateral_share |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| DISNEY | -2.047 | 3.0395 | 2.6426 | 0.0 | 0.1667 | 0.0112 | 0.9167 | 10.0 | 0.0 |
| SOFTBANK / ALDEBARAN | -4.932 | 1.3899 | 1.9274 | 0.1944 | 0.3548 | 0.0618 | 0.5578 | 13.33 | 0.9355 |
| SAMSUNG | -3.09 | 1.7594 | 2.0563 | 0.0 | 0.0714 | 0.0056 | 0.7143 | 8.0 | 0.0714 |
| UBTECH ROBOTICS | 3.237 | 1.8305 | 0.7712 | 0.0 | 0.05 | 0.0056 | 0.85 |  | 0.0 |
| HONDA | -2.866 | 0.9349 | 0.9326 | 0.0 | 0.0588 | 0.0056 | 0.9412 |  | 0.0 |
| UNION BROTHER MACHINERY | 1.612 | 1.675 | 1.0583 | 0.0 | 0.1 | 0.0056 | 0.9 |  | 0.0 |
| TOYOTA | -4.975 | 0.6653 | 0.7295 | 0.0 | 0.05 | 0.0056 | 0.85 |  | 0.0 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | -1.98 | 0.0993 | 0.1504 |  | 0.1 | 0.0056 | 0.0 |  | 0.0 |

### Leave-One-Out (`LOO`) & Weight Sensitivity Spearman $r_s$ Suite

| variant | aggregation_method | spearman_r_vs_baseline | p_value | rank_1_firm | max_rank_shift_positions |
| :--- | :--- | :--- | :--- | :--- | :--- |
| baseline_impact_first | rrf | 1.0 | 0.0 | DISNEY | 0 |
| equal_weights | rrf | 0.9701 | 0.0001 | SOFTBANK / ALDEBARAN | 1 |
| size_first | rrf | 0.8095 | 0.0149 | SOFTBANK / ALDEBARAN | 3 |
| LOO_without_volume | rrf | 0.9048 | 0.002 | DISNEY | 2 |
| LOO_without_influence | rrf | 0.4762 | 0.2329 | SOFTBANK / ALDEBARAN | 4 |
| LOO_without_success | rrf | 0.9048 | 0.002 | SOFTBANK / ALDEBARAN | 2 |
| LOO_without_globalization | rrf | 0.9762 | 0.0 | DISNEY | 1 |
| refinement_quadrilateral_instead_of_offices | rrf | 1.0 | 0.0 | DISNEY | 0 |
| refinement_plus_blocking_patents | rrf | 0.9048 | 0.002 | SOFTBANK / ALDEBARAN | 2 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect divergences between `rank_mean` (rewards massive volume) and `rank_rrf` (rewards well-rounded quality).
- [ ] Verify LOO rank stability (`min_sensitivity_spearman_r`) and check high `blocking_share` firms for FTO threats.
- [ ] Proceed to Step 3 Run 03 (`make step3-run03 ENV=PROD`) for Mature 22 Patent Quality Indicators & PoliTo-Leonardo Profiles.
