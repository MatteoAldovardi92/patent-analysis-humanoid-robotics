# Feedback Packet — `STEP3-RUN02-PROD`

- **Date (UTC):** `2026-11-30 20:51 UTC`
- **Environment:** `PROD`
- **Script:** `step3_present_valuation/scripts/run_02_clarivate_4d_present_score.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.min_families` | `10` |
| `param.present_window` | `[2010, 2019]` |
| `param.primary_method` | `rrf` |
| `param.weights` | `{'influence': 0.4, 'globalization': 0.25, 'success': 0.2, 'volume': 0.15}` |
| `metric.mean_vs_rrf_spearman_r` | `0.9524` |
| `metric.min_sensitivity_spearman_r` | `0.8095` |
| `metric.scored_firms` | `8` |
| `metric.sector_blocking_families_flagged` | `213` |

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
| DISNEY | 12 | 0.01107 | 2.7812 | 1.0 | 1.25 | 137.15 | 2 | 87.27 | 1 | 87.27 |
| SOFTBANK / ALDEBARAN | 31 | 0.0286 | 1.7226 | 0.7241 | 10.355 | 198.3 | 1 | 86.5 | 2 | 86.5 |
| UBTECH ROBOTICS | 40 | 0.0369 | 1.6266 | 0.8625 | 1.5 | 123.26 | 3 | 78.88 | 3 | 78.88 |
| KAWASAKI HEAVY INDUSTRIES | 12 | 0.01107 | 0.6442 | 1.0 | 2.167 | 77.19 | 5 | 78.77 | 4 | 78.77 |
| UNION BROTHER MACHINERY | 10 | 0.00923 | 1.5165 | 0.9 | 2.1 | 100.26 | 4 | 74.45 | 5 | 74.45 |
| HONDA | 11 | 0.01015 | 0.8263 | 0.9091 | 1.545 | 73.98 | 6 | 72.45 | 6 | 72.45 |
| TOYOTA | 12 | 0.01107 | 0.6822 | 0.8333 | 1.333 | 66.28 | 7 | 66.92 | 7 | 66.92 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | 10 | 0.00923 | 0.1705 | 0.0 | 1.0 | 23.58 | 8 | 56.81 | 8 | 56.81 |

### Refinement Indicators (`blocking_share`, `ep_states`, `quadrilateral_share`)

| firm | volume_change_pp | fwd3_norm | fwd7_norm | applicant_share_ep | blocking_share | share_of_sector_blocking | family_success | ep_states | quadrilateral_share |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| DISNEY | -2.105 | 3.0492 | 2.789 | 0.0 | 0.1667 | 0.0094 | 1.0 | 10.0 | 0.0 |
| SOFTBANK / ALDEBARAN | -5.287 | 1.4043 | 1.9386 | 0.1944 | 0.3548 | 0.0516 | 0.5578 | 13.33 | 0.9355 |
| UBTECH ROBOTICS | 4.712 | 1.9001 | 0.7811 | 0.0 | 0.25 | 0.0469 | 0.8625 |  | 0.0 |
| KAWASAKI HEAVY INDUSTRIES | 1.479 | 0.3765 | 2.0308 | 0.6 | 0.1667 | 0.0094 | 0.7708 | 9.0 | 0.1667 |
| UNION BROTHER MACHINERY | 1.365 | 1.6893 | 1.0719 | 0.0 | 0.1 | 0.0047 | 0.9 |  | 0.0 |
| HONDA | -2.676 | 0.5083 | 0.9663 | 0.0 | 0.0909 | 0.0047 | 0.9091 |  | 0.0 |
| TOYOTA | -2.888 | 0.5946 | 0.6705 | 0.0 | 0.0833 | 0.0047 | 0.8333 |  | 0.0 |
| CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY | -2.02 | 0.0991 | 0.1495 |  | 0.1 | 0.0047 | 0.0 |  | 0.0 |

### Leave-One-Out (`LOO`) & Weight Sensitivity Spearman $r_s$ Suite

| variant | aggregation_method | spearman_r_vs_baseline | p_value | rank_1_firm | max_rank_shift_positions |
| :--- | :--- | :--- | :--- | :--- | :--- |
| baseline_impact_first | rrf | 1.0 | 0.0 | DISNEY | 0 |
| equal_weights | rrf | 0.9762 | 0.0 | DISNEY | 1 |
| size_first | rrf | 0.8571 | 0.0065 | SOFTBANK / ALDEBARAN | 2 |
| LOO_without_volume | rrf | 0.9286 | 0.0009 | DISNEY | 2 |
| LOO_without_influence | rrf | 0.8095 | 0.0149 | KAWASAKI HEAVY INDUSTRIES | 3 |
| LOO_without_success | rrf | 0.9524 | 0.0003 | SOFTBANK / ALDEBARAN | 1 |
| LOO_without_globalization | rrf | 0.9762 | 0.0 | DISNEY | 1 |
| refinement_quadrilateral_instead_of_offices | rrf | 1.0 | 0.0 | DISNEY | 0 |
| refinement_plus_blocking_patents | rrf | 0.9762 | 0.0 | SOFTBANK / ALDEBARAN | 1 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect divergences between `rank_mean` (rewards massive volume) and `rank_rrf` (rewards well-rounded quality).
- [ ] Verify LOO rank stability (`min_sensitivity_spearman_r`) and check high `blocking_share` firms for FTO threats.
- [ ] Proceed to Step 3 Run 03 (`make step3-run03 ENV=PROD`) for Mature 22 Patent Quality Indicators & PoliTo-Leonardo Profiles.
