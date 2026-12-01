# Feedback Packet — `STEP4-RUN03-PROD`

- **Date (UTC):** `2026-12-01 14:52 UTC`
- **Environment:** `PROD`
- **Script:** `step4_future_scoring/scripts/run_03_predictive_ml_and_multimodal.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.predict_window` | `[2020, 2025]` |
| `param.primary_firm_aggregation` | `top_decile_share` |
| `param.target_horizon_years` | `3` |
| `param.target_top_quantile` | `0.8` |
| `param.test_window` | `[2017, 2019]` |
| `param.train_window` | `[2000, 2016]` |
| `param.transfer_cohort_rows` | `6000` |
| `metric.best_pr_auc_lift_vs_random` | `1.823` |
| `metric.best_test_pr_auc` | `0.3786` |
| `metric.firms_scored_family_b` | `16` |
| `metric.predict_recent_rows` | `2224` |
| `metric.test_humanoid_rows` | `491` |
| `metric.train_humanoid_rows` | `1086` |
| `metric.transfer_robotics_rows` | `6000` |
| `metric.winning_ml_model` | `Random_Forest` |
| `metric.winning_ml_track` | `within_cohort_multimodal_sbert` |

## 2. Generated Artifacts

- `step4_future_scoring/outputs/run_03_predictive_ml/prod/ml_temporal_benchmark_pr_auc_and_lift.csv`
- `step4_future_scoring/outputs/run_03_predictive_ml/prod/ml_feature_explainability_permutation.csv`
- `step4_future_scoring/outputs/run_03_predictive_ml/prod/recent_patents_predicted_breakthroughs.csv`
- `step4_future_scoring/outputs/run_03_predictive_ml/prod/company_predictive_future_scorecard.csv`
- `step4_future_scoring/outputs/run_03_predictive_ml/prod/firm_aggregation_operators_concordance.csv`
- `step4_future_scoring/outputs/run_03_predictive_ml/prod/fig_03_predictive_ml_lift_and_explainability.png`

## 3. Empirical Tables & Samples for Review

### Held-Out Temporal ML Benchmark: PR-AUC, Precision@K & Lift vs. Single-Feature Baselines

| track | model | n_eval | base_rate | pr_auc | pr_auc_lift_vs_random | precision_at_10 | recall_at_10 | lift_at_10 | precision_at_25 | recall_at_25 | lift_at_25 | precision_at_50 | recall_at_50 | lift_at_50 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| within_cohort_multimodal_sbert | Random_Forest | 491.0 | 0.2077 | 0.3786 | 1.823 | 0.8 | 0.0784 | 3.851 | 0.6 | 0.1471 | 2.888 | 0.46 | 0.2255 | 2.214 |
| within_cohort_multimodal_sbert | L2_Linear_Logit_SVM | 491.0 | 0.2077 | 0.34 | 1.637 | 0.7 | 0.0686 | 3.37 | 0.52 | 0.1275 | 2.503 | 0.4 | 0.1961 | 1.925 |
| cpc_neighbor_transfer_tabular | Random_Forest | 491.0 | 0.2077 | 0.335 | 1.613 | 0.6 | 0.0588 | 2.888 | 0.52 | 0.1275 | 2.503 | 0.38 | 0.1863 | 1.829 |
| within_cohort_tabular | Random_Forest | 491.0 | 0.2077 | 0.328 | 1.579 | 0.7 | 0.0686 | 3.37 | 0.52 | 0.1275 | 2.503 | 0.4 | 0.1961 | 1.925 |
| within_cohort_tabular | L2_Linear_Logit_SVM | 491.0 | 0.2077 | 0.3261 | 1.57 | 0.5 | 0.049 | 2.407 | 0.52 | 0.1275 | 2.503 | 0.38 | 0.1863 | 1.829 |
| cpc_neighbor_transfer_tabular | L2_Linear_Logit_SVM | 491.0 | 0.2077 | 0.3221 | 1.55 | 0.5 | 0.049 | 2.407 | 0.6 | 0.1471 | 2.888 | 0.38 | 0.1863 | 1.829 |
| within_cohort_tabular | Hist_Gradient_Boosting | 491.0 | 0.2077 | 0.3152 | 1.517 | 0.6 | 0.0588 | 2.888 | 0.4 | 0.098 | 1.925 | 0.4 | 0.1961 | 1.925 |
| single_feature_baseline | baseline_n_inventors | 491.0 | 0.2077 | 0.3099 | 1.492 | 0.4 | 0.0392 | 1.925 | 0.4 | 0.098 | 1.925 | 0.4 | 0.1961 | 1.925 |
| cpc_neighbor_transfer_tabular | Hist_Gradient_Boosting | 491.0 | 0.2077 | 0.3071 | 1.478 | 0.4 | 0.0392 | 1.925 | 0.52 | 0.1275 | 2.503 | 0.38 | 0.1863 | 1.829 |
| within_cohort_multimodal_sbert | Hist_Gradient_Boosting | 491.0 | 0.2077 | 0.3054 | 1.47 | 0.4 | 0.0392 | 1.925 | 0.4 | 0.098 | 1.925 | 0.36 | 0.1765 | 1.733 |
| single_feature_baseline | baseline_n_npl_cites | 491.0 | 0.2077 | 0.2878 | 1.386 | 0.5 | 0.049 | 2.407 | 0.48 | 0.1176 | 2.311 | 0.42 | 0.2059 | 2.022 |
| single_feature_baseline | baseline_early_family_size_t0 | 491.0 | 0.2077 | 0.2528 | 1.217 | 0.2 | 0.0196 | 0.963 | 0.28 | 0.0686 | 1.348 | 0.38 | 0.1863 | 1.829 |
| single_feature_baseline | baseline_originality | 491.0 | 0.2077 | 0.2247 | 1.082 | 0.3 | 0.0294 | 1.444 | 0.24 | 0.0588 | 1.155 | 0.22 | 0.1078 | 1.059 |

### Explainability: Top t0 Features by Permutation PR-AUC Drop

| feature | permutation_pr_auc_drop | permutation_std | native_weight_or_gain |
| :--- | :--- | :--- | :--- |
| n_inventors | 0.0251 | 0.01187 | 0.06224 |
| sbert_pca_14 | 0.0158 | 0.00611 | 0.03733 |
| sbert_pca_9 | 0.0157 | 0.00491 | 0.03473 |
| sbert_pca_1 | 0.01456 | 0.01241 | 0.04572 |
| n_cpc4 | 0.01338 | 0.01404 | 0.03802 |
| sbert_pca_7 | 0.01037 | 0.00917 | 0.05095 |
| sbert_pca_11 | 0.01021 | 0.00215 | 0.03115 |
| sbert_pca_12 | 0.00966 | 0.00669 | 0.04017 |
| sbert_pca_5 | 0.00919 | 0.00863 | 0.03747 |
| originality | 0.00846 | 0.00972 | 0.07575 |
| sbert_pca_8 | 0.00744 | 0.0065 | 0.03811 |
| sbert_pca_2 | 0.00723 | 0.00446 | 0.02616 |

### Family B Company Predictive Future Scorecard (`Mean`, `Sum`, `Top-Decile`, `Max/Top-3`)

| firm | recent_families | pred_mean | pred_sum | pred_top_decile_share | pred_max_top3 | score_mean | score_sum | score_top_decile_share | score_max_top3 | future_score_predictive_primary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| WANDERCRAFT | 5 | 0.5975 | 2.9876 | 0.6 | 0.6911 | 100.0 | 73.91 | 100.0 | 94.44 | 100.0 |
| LEJU ROBOTICS | 12 | 0.4854 | 5.8254 | 0.5 | 0.6484 | 89.47 | 85.0 | 94.44 | 89.47 | 94.44 |
| BEIJING ZHONGLIAN GUOCHENG TECHNOLOGY | 5 | 0.4875 | 2.4373 | 0.4 | 0.565 | 94.44 | 65.38 | 89.47 | 85.0 | 89.47 |
| UBTECH ROBOTICS | 79 | 0.4514 | 35.6637 | 0.3797 | 0.8101 | 85.0 | 100.0 | 85.0 | 100.0 | 85.0 |
| APPTRONIK | 7 | 0.4268 | 2.9873 | 0.2857 | 0.532 | 80.95 | 70.83 | 80.95 | 73.91 | 80.95 |
| SOFTBANK / ALDEBARAN | 13 | 0.37 | 4.8106 | 0.0769 | 0.5326 | 70.83 | 77.27 | 77.27 | 77.27 | 77.27 |
| NANJING TETRA ELECTRONIC TECHNOLOGY | 14 | 0.347 | 4.8576 | 0.0714 | 0.4943 | 62.96 | 80.95 | 73.91 | 68.0 | 73.91 |
| FOURIER INTELLIGENCE | 75 | 0.3659 | 27.4426 | 0.0533 | 0.5618 | 68.0 | 94.44 | 70.83 | 80.95 | 70.83 |
| GUANGZHOU LIGONG INDUSTRIAL | 55 | 0.3906 | 21.4826 | 0.0364 | 0.5293 | 73.91 | 89.47 | 68.0 | 70.83 | 68.0 |
| BEIJING INSPIRE ROBOTS TECHNOLOGY | 5 | 0.3382 | 1.6909 | 0.0 | 0.3637 | 60.71 | 56.67 | 65.38 | 58.62 | 65.38 |
| NANJING BIO INSPIRED INTELLIGENT TECHNOLOGY | 6 | 0.3487 | 2.0924 | 0.0 | 0.4546 | 65.38 | 60.71 | 65.38 | 65.38 | 65.38 |
| QINGDAO CHOHO INDUSTRIAL | 5 | 0.2981 | 1.4904 | 0.0 | 0.3142 | 56.67 | 54.84 | 65.38 | 54.84 | 65.38 |
| SHENZHEN SANKATEC TECHNOLOGY | 8 | 0.2922 | 2.3375 | 0.0 | 0.3266 | 54.84 | 62.96 | 65.38 | 56.67 | 65.38 |
| SHENZHEN EVERWIN PRECISION TECHNOLOGY | 5 | 0.2824 | 1.4118 | 0.0 | 0.299 | 53.12 | 53.12 | 65.38 | 53.12 | 65.38 |
| RENZULLI EDUTAINMENT | 5 | 0.4119 | 2.0596 | 0.0 | 0.446 | 77.27 | 58.62 | 65.38 | 62.96 | 65.38 |
| XPENG ROBOTICS | 9 | 0.3088 | 2.7792 | 0.0 | 0.3903 | 58.62 | 68.0 | 65.38 | 60.71 | 65.38 |

### Sensitivity Across the 4 Firm Aggregation Operators (`Spearman r_s`)

| operator_a | operator_b | spearman_r | p_value |
| :--- | :--- | :--- | :--- |
| mean | sum | 0.5382 | 0.0315 |
| mean | top_decile_share | 0.8474 | 0.0 |
| mean | max_top3 | 0.8941 | 0.0 |
| sum | top_decile_share | 0.6663 | 0.0048 |
| sum | max_top3 | 0.7941 | 0.0002 |
| top_decile_share | max_top3 | 0.9119 | 0.0 |

## 4. Decision Checklist Before Next Run

- [ ] Verify whether CPC Hierarchy Neighboring or Multimodal SBERT improves held-out PR-AUC over within-cohort tabular baselines.
- [ ] Compare `score_sum` (scale incumbents) vs. `score_top_decile_share` and `score_max_top3` (focused H2 startups).
- [ ] Proceed to Step 4 Run 04 (`make step4-run04 ENV=PROD`) to synthesize Family A + Family B and build the 2D Magic Quadrant.
