# Feedback Packet — `STEP4-RUN03-PROD`

- **Date (UTC):** `2026-12-13 15:45 UTC`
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
| `metric.best_pr_auc_lift_vs_random` | `1.765` |
| `metric.best_test_pr_auc` | `0.3645` |
| `metric.firms_scored_family_b` | `44` |
| `metric.predict_recent_rows` | `2292` |
| `metric.test_humanoid_rows` | `518` |
| `metric.train_humanoid_rows` | `1226` |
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
| within_cohort_multimodal_sbert | Random_Forest | 518.0 | 0.2066 | 0.3645 | 1.765 | 0.7 | 0.0654 | 3.389 | 0.64 | 0.1495 | 3.098 | 0.48 | 0.2243 | 2.324 |
| within_cohort_tabular | Random_Forest | 518.0 | 0.2066 | 0.3263 | 1.58 | 0.7 | 0.0654 | 3.389 | 0.52 | 0.1215 | 2.517 | 0.4 | 0.1869 | 1.936 |
| within_cohort_multimodal_sbert | L2_Linear_Logit_SVM | 518.0 | 0.2066 | 0.3144 | 1.522 | 0.4 | 0.0374 | 1.936 | 0.52 | 0.1215 | 2.517 | 0.44 | 0.2056 | 2.13 |
| cpc_neighbor_transfer_tabular | Random_Forest | 518.0 | 0.2066 | 0.3133 | 1.517 | 0.5 | 0.0467 | 2.421 | 0.44 | 0.1028 | 2.13 | 0.42 | 0.1963 | 2.033 |
| within_cohort_tabular | Hist_Gradient_Boosting | 518.0 | 0.2066 | 0.3119 | 1.51 | 0.5 | 0.0467 | 2.421 | 0.44 | 0.1028 | 2.13 | 0.4 | 0.1869 | 1.936 |
| within_cohort_multimodal_sbert | Hist_Gradient_Boosting | 518.0 | 0.2066 | 0.3092 | 1.497 | 0.4 | 0.0374 | 1.936 | 0.44 | 0.1028 | 2.13 | 0.4 | 0.1869 | 1.936 |
| cpc_neighbor_transfer_tabular | L2_Linear_Logit_SVM | 518.0 | 0.2066 | 0.306 | 1.482 | 0.4 | 0.0374 | 1.936 | 0.52 | 0.1215 | 2.517 | 0.4 | 0.1869 | 1.936 |
| within_cohort_tabular | L2_Linear_Logit_SVM | 518.0 | 0.2066 | 0.3045 | 1.474 | 0.5 | 0.0467 | 2.421 | 0.48 | 0.1121 | 2.324 | 0.4 | 0.1869 | 1.936 |
| single_feature_baseline | baseline_n_inventors | 518.0 | 0.2066 | 0.3006 | 1.455 | 0.3 | 0.028 | 1.452 | 0.32 | 0.0748 | 1.549 | 0.42 | 0.1963 | 2.033 |
| cpc_neighbor_transfer_tabular | Hist_Gradient_Boosting | 518.0 | 0.2066 | 0.2937 | 1.422 | 0.4 | 0.0374 | 1.936 | 0.48 | 0.1121 | 2.324 | 0.36 | 0.1682 | 1.743 |
| single_feature_baseline | baseline_n_npl_cites | 518.0 | 0.2066 | 0.2647 | 1.281 | 0.3 | 0.028 | 1.452 | 0.44 | 0.1028 | 2.13 | 0.38 | 0.1776 | 1.84 |
| single_feature_baseline | baseline_early_family_size_t0 | 518.0 | 0.2066 | 0.2556 | 1.237 | 0.2 | 0.0187 | 0.968 | 0.24 | 0.0561 | 1.162 | 0.38 | 0.1776 | 1.84 |
| single_feature_baseline | baseline_originality | 518.0 | 0.2066 | 0.2266 | 1.097 | 0.3 | 0.028 | 1.452 | 0.24 | 0.0561 | 1.162 | 0.18 | 0.0841 | 0.871 |

### Explainability: Top t0 Features by Permutation PR-AUC Drop

| feature | permutation_pr_auc_drop | permutation_std | native_weight_or_gain |
| :--- | :--- | :--- | :--- |
| n_inventors | 0.02074 | 0.01322 | 0.06034 |
| sbert_pca_9 | 0.01837 | 0.00877 | 0.04981 |
| sbert_pca_5 | 0.0157 | 0.0033 | 0.03366 |
| originality | 0.01272 | 0.00632 | 0.0647 |
| early_family_size_t0 | 0.00921 | 0.00671 | 0.06364 |
| n_cpc4 | 0.00889 | 0.00657 | 0.04093 |
| sbert_pca_6 | 0.00852 | 0.00531 | 0.03255 |
| sbert_pca_16 | 0.00848 | 0.01311 | 0.04367 |
| n_backward_pat_cites | 0.00678 | 0.0195 | 0.12614 |
| sbert_pca_11 | 0.0054 | 0.00918 | 0.0354 |
| sbert_pca_3 | 0.00502 | 0.00407 | 0.03244 |
| sbert_pca_12 | 0.0038 | 0.00491 | 0.03353 |

### Family B Company Predictive Future Scorecard (`Mean`, `Sum`, `Top-Decile`, `Max/Top-3`)

| firm | recent_families | pred_mean | pred_sum | pred_top_decile_share | pred_max_top3 | score_mean | score_sum | score_top_decile_share | score_max_top3 | future_score_predictive_primary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| WANDERCRAFT | 5 | 0.5976 | 2.9882 | 0.6 | 0.6638 | 97.83 | 69.23 | 100.0 | 91.84 | 100.0 |
| TENCENT TECHNOLOGY SHENZHEN | 5 | 0.6036 | 3.0182 | 0.6 | 0.6829 | 100.0 | 71.43 | 100.0 | 93.75 | 100.0 |
| SHENZHEN YOUBIYE SCIENCE AND TECHNOLOGY | 6 | 0.537 | 3.2222 | 0.5 | 0.6389 | 95.74 | 75.0 | 95.74 | 90.0 | 95.74 |
| UBTECH ROBOTICS | 94 | 0.4804 | 45.1562 | 0.4574 | 0.7403 | 91.84 | 100.0 | 93.75 | 100.0 | 93.75 |
| APPTRONIK | 7 | 0.4596 | 3.2169 | 0.4286 | 0.5777 | 88.24 | 73.77 | 91.84 | 86.54 | 91.84 |
| LEJU ROBOTICS | 14 | 0.4915 | 6.8813 | 0.4286 | 0.6215 | 93.75 | 88.24 | 91.84 | 88.24 | 91.84 |
| XIAOMI ROBOTICS | 10 | 0.4566 | 4.5661 | 0.3 | 0.7337 | 86.54 | 80.36 | 88.24 | 97.83 | 88.24 |
| FIGURE AI | 51 | 0.4079 | 20.8006 | 0.2157 | 0.7005 | 77.59 | 95.74 | 86.54 | 95.74 | 86.54 |
| BEIJING ZHONGLIAN GUOCHENG TECHNOLOGY | 5 | 0.4545 | 2.2725 | 0.2 | 0.5088 | 84.91 | 60.81 | 84.91 | 73.77 | 84.91 |
| HANGZHOU YUSHU TECHNOLOGY | 5 | 0.4483 | 2.2413 | 0.2 | 0.5186 | 83.33 | 59.21 | 84.91 | 77.59 | 84.91 |
| BEIJING RENXING ROBOT INNOVATION CENTER | 11 | 0.4236 | 4.6595 | 0.1818 | 0.5399 | 80.36 | 81.82 | 81.82 | 80.36 | 81.82 |
| ABB SCHWEIZ | 6 | 0.469 | 2.8141 | 0.1667 | 0.5277 | 90.0 | 66.18 | 80.36 | 78.95 | 80.36 |
| WUHAN ZHENYOU TECHNOLOGY | 7 | 0.3697 | 2.5881 | 0.1429 | 0.4392 | 73.77 | 65.22 | 78.95 | 69.23 | 78.95 |
| NANJING TIANCHUANG INTELLIGENT TECHNOLOGY | 7 | 0.4175 | 2.9222 | 0.1429 | 0.4929 | 78.95 | 68.18 | 78.95 | 71.43 | 78.95 |
| SOFTBANK / ALDEBARAN | 15 | 0.344 | 5.16 | 0.1333 | 0.5482 | 66.18 | 83.33 | 76.27 | 81.82 | 76.27 |
| RENXING ROBOT SHANGHAI | 27 | 0.4238 | 11.4436 | 0.0741 | 0.5504 | 81.82 | 90.0 | 75.0 | 83.33 | 75.0 |
| NANJING TETRA ELECTRONIC TECHNOLOGY | 14 | 0.3903 | 5.464 | 0.0714 | 0.5084 | 76.27 | 86.54 | 73.77 | 72.58 | 73.77 |
| JIANGSU YUNMU ZHIZAO TECHNOLOGY | 14 | 0.3171 | 4.4391 | 0.0714 | 0.4194 | 55.56 | 78.95 | 73.77 | 68.18 | 73.77 |
| GUANGZHOU LIGONG INDUSTRIAL | 55 | 0.3515 | 19.3309 | 0.0182 | 0.5108 | 67.16 | 91.84 | 71.43 | 75.0 | 71.43 |
| FOURIER INTELLIGENCE | 91 | 0.3614 | 32.888 | 0.011 | 0.5506 | 71.43 | 97.83 | 70.31 | 84.91 | 70.31 |
| BEIJING INSPIRE ROBOTS TECHNOLOGY | 5 | 0.3668 | 1.8338 | 0.0 | 0.3793 | 72.58 | 55.56 | 69.23 | 61.64 | 69.23 |
| BEIJING DONGYI ARTIFICIAL INTELLIGENCE TECHNOLOGY | 9 | 0.2556 | 2.3006 | 0.0 | 0.2744 | 52.94 | 61.64 | 69.23 | 51.72 | 69.23 |
| AGIBOT (ZHIYUAN ROBOTICS) | 8 | 0.3003 | 2.4024 | 0.0 | 0.3512 | 54.88 | 62.5 | 69.23 | 58.44 | 69.23 |
| NANJING BIO INSPIRED INTELLIGENT TECHNOLOGY | 7 | 0.3549 | 2.4846 | 0.0 | 0.4454 | 68.18 | 63.38 | 69.23 | 70.31 | 69.23 |
| LIMX DYNAMICS (ZHUJI POWER) | 58 | 0.3427 | 19.8781 | 0.0 | 0.5143 | 64.29 | 93.75 | 69.23 | 76.27 | 69.23 |

### Sensitivity Across the 4 Firm Aggregation Operators (`Spearman r_s`)

| operator_a | operator_b | spearman_r | p_value |
| :--- | :--- | :--- | :--- |
| mean | sum | 0.4523 | 0.0021 |
| mean | top_decile_share | 0.8339 | 0.0 |
| mean | max_top3 | 0.8954 | 0.0 |
| sum | top_decile_share | 0.5241 | 0.0003 |
| sum | max_top3 | 0.702 | 0.0 |
| top_decile_share | max_top3 | 0.8629 | 0.0 |

## 4. Decision Checklist Before Next Run

- [ ] Verify whether CPC Hierarchy Neighboring or Multimodal SBERT improves held-out PR-AUC over within-cohort tabular baselines.
- [ ] Compare `score_sum` (scale incumbents) vs. `score_top_decile_share` and `score_max_top3` (focused H2 startups).
- [ ] Proceed to Step 4 Run 04 (`make step4-run04 ENV=PROD`) to synthesize Family A + Family B and build the 2D Magic Quadrant.
