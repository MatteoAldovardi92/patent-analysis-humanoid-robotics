# Feedback Packet — `STEP4-RUN03-PROD`

- **Date (UTC):** `2026-12-14 10:03 UTC`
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
| `metric.best_pr_auc_lift_vs_random` | `1.721` |
| `metric.best_test_pr_auc` | `0.3555` |
| `metric.firms_scored_family_b` | `23` |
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
| within_cohort_multimodal_sbert | Random_Forest | 518.0 | 0.2066 | 0.3555 | 1.721 | 0.7 | 0.0654 | 3.389 | 0.64 | 0.1495 | 3.098 | 0.48 | 0.2243 | 2.324 |
| within_cohort_tabular | Random_Forest | 518.0 | 0.2066 | 0.32 | 1.549 | 0.5 | 0.0467 | 2.421 | 0.52 | 0.1215 | 2.517 | 0.44 | 0.2056 | 2.13 |
| cpc_neighbor_transfer_tabular | L2_Linear_Logit_SVM | 518.0 | 0.2066 | 0.3134 | 1.517 | 0.5 | 0.0467 | 2.421 | 0.56 | 0.1308 | 2.711 | 0.42 | 0.1963 | 2.033 |
| cpc_neighbor_transfer_tabular | Random_Forest | 518.0 | 0.2066 | 0.3133 | 1.517 | 0.3 | 0.028 | 1.452 | 0.48 | 0.1121 | 2.324 | 0.42 | 0.1963 | 2.033 |
| within_cohort_tabular | Hist_Gradient_Boosting | 518.0 | 0.2066 | 0.3119 | 1.51 | 0.5 | 0.0467 | 2.421 | 0.4 | 0.0935 | 1.936 | 0.4 | 0.1869 | 1.936 |
| within_cohort_multimodal_sbert | Hist_Gradient_Boosting | 518.0 | 0.2066 | 0.3105 | 1.503 | 0.5 | 0.0467 | 2.421 | 0.4 | 0.0935 | 1.936 | 0.34 | 0.1589 | 1.646 |
| within_cohort_multimodal_sbert | L2_Linear_Logit_SVM | 518.0 | 0.2066 | 0.3102 | 1.502 | 0.4 | 0.0374 | 1.936 | 0.52 | 0.1215 | 2.517 | 0.38 | 0.1776 | 1.84 |
| within_cohort_tabular | L2_Linear_Logit_SVM | 518.0 | 0.2066 | 0.3014 | 1.459 | 0.5 | 0.0467 | 2.421 | 0.52 | 0.1215 | 2.517 | 0.36 | 0.1682 | 1.743 |
| single_feature_baseline | baseline_n_inventors | 518.0 | 0.2066 | 0.3006 | 1.455 | 0.3 | 0.028 | 1.452 | 0.32 | 0.0748 | 1.549 | 0.42 | 0.1963 | 2.033 |
| cpc_neighbor_transfer_tabular | Hist_Gradient_Boosting | 518.0 | 0.2066 | 0.2865 | 1.387 | 0.3 | 0.028 | 1.452 | 0.4 | 0.0935 | 1.936 | 0.38 | 0.1776 | 1.84 |
| single_feature_baseline | baseline_n_npl_cites | 518.0 | 0.2066 | 0.2647 | 1.281 | 0.3 | 0.028 | 1.452 | 0.44 | 0.1028 | 2.13 | 0.38 | 0.1776 | 1.84 |
| single_feature_baseline | baseline_early_family_size_t0 | 518.0 | 0.2066 | 0.2556 | 1.237 | 0.2 | 0.0187 | 0.968 | 0.24 | 0.0561 | 1.162 | 0.38 | 0.1776 | 1.84 |
| single_feature_baseline | baseline_originality | 518.0 | 0.2066 | 0.2266 | 1.097 | 0.3 | 0.028 | 1.452 | 0.24 | 0.0561 | 1.162 | 0.18 | 0.0841 | 0.871 |

### Explainability: Top t0 Features by Permutation PR-AUC Drop

| feature | permutation_pr_auc_drop | permutation_std | native_weight_or_gain |
| :--- | :--- | :--- | :--- |
| n_inventors | 0.02407 | 0.00937 | 0.06068 |
| sbert_pca_9 | 0.02201 | 0.00772 | 0.05215 |
| early_family_size_t0 | 0.01443 | 0.00495 | 0.06025 |
| n_cpc4 | 0.01344 | 0.00789 | 0.03926 |
| originality | 0.01234 | 0.00572 | 0.06366 |
| sbert_pca_5 | 0.01182 | 0.00328 | 0.02989 |
| n_backward_pat_cites | 0.01067 | 0.02221 | 0.12988 |
| sbert_pca_6 | 0.00683 | 0.00672 | 0.03504 |
| sbert_pca_16 | 0.00609 | 0.0118 | 0.04542 |
| sbert_pca_14 | 0.00574 | 0.00354 | 0.03008 |
| sbert_pca_12 | 0.00461 | 0.00582 | 0.03425 |
| sbert_pca_10 | 0.00395 | 0.01036 | 0.03063 |

### Family B Company Predictive Future Scorecard (`Mean`, `Sum`, `Top-Decile`, `Max/Top-3`)

| firm | recent_families | pred_mean | pred_sum | pred_top_decile_share | pred_max_top3 | score_mean | score_sum | score_top_decile_share | score_max_top3 | future_score_predictive_primary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| UBTECH ROBOTICS | 94 | 0.484 | 45.4955 | 0.4681 | 0.7396 | 96.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| XIAOMI ROBOTICS | 10 | 0.4531 | 4.5314 | 0.3 | 0.7229 | 92.31 | 68.57 | 96.0 | 96.0 | 96.0 |
| LEJU ROBOTICS | 14 | 0.4848 | 6.7878 | 0.2857 | 0.6091 | 100.0 | 80.0 | 92.31 | 88.89 | 92.31 |
| FIGURE AI | 51 | 0.4068 | 20.7446 | 0.2353 | 0.7175 | 82.76 | 92.31 | 88.89 | 92.31 | 88.89 |
| BEIJING RENXING ROBOT INNOVATION CENTER | 11 | 0.4237 | 4.6609 | 0.1818 | 0.5408 | 88.89 | 70.59 | 85.71 | 77.42 | 85.71 |
| NANJING TETRA ELECTRONIC TECHNOLOGY | 14 | 0.3948 | 5.5269 | 0.1429 | 0.5355 | 80.0 | 77.42 | 82.76 | 75.0 | 82.76 |
| SOFTBANK / ALDEBARAN | 15 | 0.3464 | 5.1955 | 0.1333 | 0.558 | 68.57 | 72.73 | 80.0 | 85.71 | 80.0 |
| RENXING ROBOT SHANGHAI | 27 | 0.4173 | 11.2664 | 0.0741 | 0.553 | 85.71 | 82.76 | 77.42 | 80.0 | 77.42 |
| JIANGSU YUNMU ZHIZAO TECHNOLOGY | 14 | 0.3153 | 4.4147 | 0.0714 | 0.4111 | 58.54 | 66.67 | 75.0 | 68.57 | 75.0 |
| FOURIER INTELLIGENCE | 91 | 0.3592 | 32.6846 | 0.022 | 0.5534 | 77.42 | 96.0 | 72.73 | 82.76 | 72.73 |
| GUANGZHOU LIGONG INDUSTRIAL | 55 | 0.3496 | 19.2268 | 0.0182 | 0.5153 | 70.59 | 85.71 | 70.59 | 72.73 | 70.59 |
| AGIBOT (ZHIYUAN ROBOTICS) | 8 | 0.2987 | 2.3893 | 0.0 | 0.3419 | 57.14 | 55.81 | 59.26 | 57.14 | 59.26 |
| BEIJING DONGYI ARTIFICIAL INTELLIGENCE TECHNOLOGY | 9 | 0.2555 | 2.2994 | 0.0 | 0.2692 | 53.33 | 54.55 | 59.26 | 52.17 | 59.26 |
| LIMX DYNAMICS (ZHUJI POWER) | 58 | 0.3401 | 19.723 | 0.0 | 0.504 | 66.67 | 88.89 | 59.26 | 70.59 | 59.26 |
| JINGSHI TECHNOLOGY SHANGHAI | 16 | 0.3323 | 5.317 | 0.0 | 0.3681 | 64.86 | 75.0 | 59.26 | 61.54 | 59.26 |
| SHANGHAI QINGYUN ROBOT | 9 | 0.353 | 3.177 | 0.0 | 0.411 | 72.73 | 61.54 | 59.26 | 66.67 | 59.26 |
| QITENG ROBOT | 8 | 0.3555 | 2.8442 | 0.0 | 0.3832 | 75.0 | 58.54 | 59.26 | 63.16 | 59.26 |
| JIUGUANG INTELLIGENT BEIJING TECHNOLOGY | 8 | 0.3209 | 2.5671 | 0.0 | 0.3488 | 60.0 | 57.14 | 59.26 | 58.54 | 59.26 |
| SHANGHAI XINFU TECHNOLOGY | 9 | 0.2333 | 2.1001 | 0.0 | 0.2827 | 52.17 | 52.17 | 59.26 | 53.33 | 59.26 |
| SHENZHEN ZHONGQING ROBOT TECHNOLOGY | 10 | 0.3316 | 3.3159 | 0.0 | 0.3641 | 63.16 | 63.16 | 59.26 | 60.0 | 59.26 |
| SHENZHEN SANKATEC TECHNOLOGY | 8 | 0.2853 | 2.2821 | 0.0 | 0.3187 | 54.55 | 53.33 | 59.26 | 54.55 | 59.26 |
| SONGYAN POWER BEIJING TECHNOLOGY | 13 | 0.2861 | 3.7188 | 0.0 | 0.3243 | 55.81 | 64.86 | 59.26 | 55.81 | 59.26 |
| XPENG ROBOTICS | 9 | 0.3305 | 2.9744 | 0.0 | 0.4076 | 61.54 | 60.0 | 59.26 | 64.86 | 59.26 |

### Sensitivity Across the 4 Firm Aggregation Operators (`Spearman r_s`)

| operator_a | operator_b | spearman_r | p_value |
| :--- | :--- | :--- | :--- |
| mean | sum | 0.7302 | 0.0001 |
| mean | top_decile_share | 0.8046 | 0.0 |
| mean | max_top3 | 0.9022 | 0.0 |
| sum | top_decile_share | 0.6654 | 0.0005 |
| sum | max_top3 | 0.8221 | 0.0 |
| top_decile_share | max_top3 | 0.8931 | 0.0 |

## 4. Decision Checklist Before Next Run

- [ ] Verify whether CPC Hierarchy Neighboring or Multimodal SBERT improves held-out PR-AUC over within-cohort tabular baselines.
- [ ] Compare `score_sum` (scale incumbents) vs. `score_top_decile_share` and `score_max_top3` (focused H2 startups).
- [ ] Proceed to Step 4 Run 04 (`make step4-run04 ENV=PROD`) to synthesize Family A + Family B and build the 2D Magic Quadrant.
