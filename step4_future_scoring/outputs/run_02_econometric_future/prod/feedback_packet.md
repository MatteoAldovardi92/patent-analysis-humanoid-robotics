# Feedback Packet — `STEP4-RUN02-PROD`

- **Date (UTC):** `2026-12-14 10:02 UTC`
- **Environment:** `PROD`
- **Script:** `step4_future_scoring/scripts/run_02_econometric_and_rule_based_future.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.econometric_mature_window` | `[2005, 2019]` |
| `param.future_window` | `[2020, 2025]` |
| `param.hot_cpc4_subfields` | `['Y02P', 'F16H', 'Y02A']` |
| `param.min_recent_families` | `8` |
| `param.prior_window` | `[2015, 2019]` |
| `metric.boutique_startups_watchlist` | `182` |
| `metric.expert_vs_econometric_weights_spearman_r` | `0.9397` |
| `metric.firms_scored_family_a` | `23` |
| `metric.logit_breakthrough_base_rate` | `0.2152` |
| `metric.logit_mcfadden_pseudo_r2` | `0.0775` |
| `metric.n_mature_families` | `1464` |
| `metric.ols_within_r2` | `0.1804` |

## 2. Generated Artifacts

- `step4_future_scoring/outputs/run_02_econometric_future/prod/econometric_t0_impact_regressions.csv`
- `step4_future_scoring/outputs/run_02_econometric_future/prod/company_econometric_and_rule_future_scorecard.csv`
- `step4_future_scoring/outputs/run_02_econometric_future/prod/boutique_startup_future_watchlist.csv`
- `step4_future_scoring/outputs/run_02_econometric_future/prod/fig_02_econometric_effects_and_rule_scorecard.png`

## 3. Empirical Tables & Samples for Review

### Econometric Validation: OLS (HC1 + Year FE) & Logit Breakthrough Elasticities

| ex_ante_feature | ols_beta_1sd | ols_hc1_se | ols_t_stat | ols_p_value | logit_beta_1sd | logit_se | logit_z_stat | logit_p_value | logit_odds_ratio | logit_avg_marginal_effect |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| novel_recomb | -0.0182 | 0.0159 | -1.144 | 0.2527 | -0.0699 | 0.0712 | -0.982 | 0.3261 | 0.9325 | -0.0107 |
| originality | 0.0821 | 0.0134 | 6.106 | 0.0 | 0.2149 | 0.0749 | 2.868 | 0.0041 | 1.2398 | 0.0329 |
| n_npl_cites | 0.0485 | 0.0158 | 3.079 | 0.0021 | 0.1582 | 0.0659 | 2.402 | 0.0163 | 1.1714 | 0.0242 |
| early_family_size_t0 | 0.0157 | 0.0231 | 0.678 | 0.498 | -0.0061 | 0.0863 | -0.071 | 0.9434 | 0.9939 | -0.0009 |
| n_inventors | 0.0854 | 0.0208 | 4.105 | 0.0 | 0.2902 | 0.0931 | 3.116 | 0.0018 | 1.3367 | 0.0445 |
| n_cpc4 | 0.1141 | 0.02 | 5.706 | 0.0 | 0.3764 | 0.0741 | 5.077 | 0.0 | 1.457 | 0.0577 |
| no_xy_vulnerability | -0.0163 | 0.0079 | -2.071 | 0.0385 | -0.0282 | 0.0578 | -0.488 | 0.6256 | 0.9722 | -0.0043 |
| claim_1_breadth_inv | -0.0307 | 0.0078 | -3.94 | 0.0001 | -0.141 | 0.3659 | -0.385 | 0.7 | 0.8685 | -0.0216 |
| semantic_novelty_t0 | -0.0294 | 0.0118 | -2.498 | 0.0126 | -0.1285 | 0.0746 | -1.722 | 0.085 | 0.8794 | -0.0197 |

### Family A Company Future Scorecard (Rule-Based vs. Econometric Weights, Top 25)

| firm | recent_families | novelty_recomb | originality_top10 | science_closeness | semantic_novelty_ratio | hot_subfield_growth | claim1_breadth_and_legal | future_rule_mean | future_rule_rrf | future_econometric_rrf | future_score_econometric_primary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| GUANGZHOU LIGONG INDUSTRIAL | 55 | 1.808 | 4.034 | 1.24 | 0.699 | 5.0 | 1.0 | 240.47 | 88.12 | 93.1 | 88.12 |
| FOURIER INTELLIGENCE | 91 | 1.093 | 2.294 | 1.312 | 0.961 | 6.0 | 1.0 | 205.07 | 85.75 | 90.79 | 85.75 |
| FIGURE AI | 51 | 1.95 | 3.838 | 2.842 | 0.848 | 1.0 | 1.0 | 199.34 | 82.68 | 83.89 | 82.68 |
| SHANGHAI QINGYUN ROBOT | 9 | 0.0 | 1.45 | 2.842 | 0.898 | 2.0 | 1.0 | 119.03 | 78.56 | 87.14 | 78.56 |
| LIMX DYNAMICS (ZHUJI POWER) | 58 | 1.715 | 0.675 | 1.029 | 0.747 | 2.0 | 1.0 | 119.21 | 77.83 | 75.87 | 77.83 |
| UBTECH ROBOTICS | 94 | 3.174 | 0.555 | 3.628 | 0.956 | 0.5 | 1.0 | 167.97 | 75.66 | 69.42 | 75.66 |
| BEIJING RENXING ROBOT INNOVATION CENTER | 11 | 0.0 | 1.186 | 0.775 | 0.809 | 2.0 | 1.0 | 82.74 | 73.66 | 78.88 | 73.66 |
| RENXING ROBOT SHANGHAI | 27 | 0.0 | 0.967 | 0.632 | 0.896 | 2.0 | 1.0 | 76.22 | 72.89 | 77.46 | 72.89 |
| SOFTBANK / ALDEBARAN | 15 | 13.26 | 0.87 | 0.568 | 1.87 | 1.0 | 0.929 | 387.55 | 72.42 | 66.4 | 72.42 |
| XIAOMI ROBOTICS | 10 | 0.0 | 0.0 | 1.705 | 0.9 | 1.0 | 1.071 | 57.84 | 70.99 | 66.44 | 70.99 |
| SHENZHEN ZHONGQING ROBOT TECHNOLOGY | 10 | 0.0 | 1.305 | 1.705 | 0.613 | 1.0 | 1.0 | 82.88 | 70.71 | 75.19 | 70.71 |
| LEJU ROBOTICS | 14 | 0.0 | 0.932 | 1.827 | 0.878 | 1.0 | 1.0 | 77.25 | 69.95 | 73.44 | 69.95 |
| SHENZHEN SANKATEC TECHNOLOGY | 8 | 0.0 | 3.262 | 0.0 | 1.389 | 1.0 | 1.0 | 96.44 | 69.01 | 73.36 | 69.01 |
| QITENG ROBOT | 8 | 0.0 | 1.631 | 0.0 | 1.468 | 1.0 | 1.0 | 63.82 | 67.69 | 70.75 | 67.69 |
| JIANGSU YUNMU ZHIZAO TECHNOLOGY | 14 | 0.0 | 0.0 | 1.218 | 0.82 | 1.0 | 1.0 | 49.47 | 64.89 | 64.22 | 64.89 |
| JIUGUANG INTELLIGENT BEIJING TECHNOLOGY | 8 | 0.0 | 0.0 | 1.066 | 0.887 | 1.0 | 1.0 | 47.19 | 64.55 | 63.67 | 64.55 |
| NANJING TETRA ELECTRONIC TECHNOLOGY | 14 | 0.0 | 0.0 | 0.609 | 1.714 | 1.0 | 1.0 | 40.33 | 63.37 | 61.77 | 63.37 |
| AGIBOT (ZHIYUAN ROBOTICS) | 8 | 0.0 | 0.0 | 0.0 | 0.978 | 1.0 | 1.0 | 31.2 | 62.11 | 59.75 | 62.11 |
| BEIJING DONGYI ARTIFICIAL INTELLIGENCE TECHNOLOGY | 9 | 0.0 | 0.0 | 0.0 | 0.64 | 1.0 | 1.0 | 31.2 | 62.11 | 59.75 | 62.11 |
| JINGSHI TECHNOLOGY SHANGHAI | 16 | 0.0 | 0.0 | 0.0 | 0.559 | 1.0 | 1.0 | 31.2 | 62.11 | 59.75 | 62.11 |
| SHANGHAI XINFU TECHNOLOGY | 9 | 0.0 | 0.0 | 0.0 | 1.467 | 1.0 | 1.0 | 31.2 | 62.11 | 59.75 | 62.11 |
| SONGYAN POWER BEIJING TECHNOLOGY | 13 | 0.0 | 0.0 | 0.0 | 1.103 | 1.0 | 1.0 | 31.2 | 62.11 | 59.75 | 62.11 |
| XPENG ROBOTICS | 9 | 0.0 | 0.0 | 0.0 | 0.9 | 1.0 | 1.0 | 31.2 | 62.11 | 59.75 | 62.11 |

### Boutique Startup Watchlist (`2..min_recent-1` Recent Families)

| firm | recent_families | novelty_recomb | originality_top10 | science_closeness | semantic_novelty_ratio | hot_subfield_growth | claim1_breadth_and_legal | future_rule_mean | future_rule_rrf | future_econometric_rrf | future_score_econometric_primary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SHANGHAI MICRO MOTOR RESEARCH INSTITUTE NO 21 RESEARCH INSTITUTE OF CHINA ELECTRONICS T... | 2 | 24.205 | 7.258 | 3.603 | 0.861 | 1.0 | 1.0 | 841.96 | 83.76 | 83.18 | 83.76 |
| SHANGHAI SAGE INTELLIGENT TECHNOLOGY | 3 | 16.137 | 4.839 | 4.803 | 2.836 | 1.0 | 1.0 | 609.88 | 83.35 | 82.91 | 83.35 |
| WANDERCRAFT | 5 | 9.682 | 0.0 | 7.205 | 1.185 | 1.0 | 1.365 | 393.23 | 82.86 | 72.75 | 82.86 |
| HEXAGON TECHNOLOGY CENTER | 3 | 0.0 | 4.839 | 4.803 | 1.188 | 1.0 | 1.192 | 209.34 | 80.23 | 82.91 | 80.23 |
| NANJING TIANCHUANG INTELLIGENT TECHNOLOGY | 7 | 6.916 | 2.074 | 2.059 | 1.228 | 1.0 | 1.0 | 282.9 | 79.69 | 77.66 | 79.69 |
| SOUTHERN POWER GRID ARTIFICIAL INTELLIGENCE TECHNOLOGY | 2 | 24.205 | 7.258 | 0.0 | 2.009 | 1.0 | 1.0 | 787.92 | 79.61 | 76.52 | 79.61 |
| GUANGDONG LIANGZHI JOINT TECHNOLOGY | 4 | 0.0 | 3.629 | 0.0 | 1.117 | 4.0 | 1.0 | 178.13 | 78.22 | 85.96 | 78.22 |
| SICHUAN KAIWU INFORMATION TECHNOLOGY | 2 | 24.205 | 0.0 | 3.603 | 4.495 | 1.0 | 1.0 | 696.81 | 77.21 | 70.26 | 77.21 |
| SONY | 2 | 0.0 | 7.258 | 7.205 | 1.17 | 1.0 | 1.0 | 290.87 | 76.91 | 85.67 | 76.91 |
| ANHUI HENGLI ADDITIVE MANUFACTURING TECHNOLOGY | 2 | 0.0 | 0.0 | 3.603 | 3.009 | 2.0 | 1.0 | 114.32 | 76.52 | 81.49 | 76.52 |
| FOURIER POWER BEIJING TECHNOLOGY | 2 | 0.0 | 0.0 | 3.603 | 0.537 | 2.0 | 1.0 | 114.32 | 76.52 | 81.49 | 76.52 |
| CITIC HEAVY INDUSTRIES | 3 | 0.0 | 4.839 | 7.205 | 0.582 | 1.0 | 1.0 | 242.49 | 75.95 | 83.78 | 75.95 |
| CHENGDU HANGTIAN KAITE ELECTROMECHANICAL TECHNOLOGY | 3 | 0.0 | 4.839 | 4.803 | 1.517 | 1.0 | 1.0 | 206.46 | 75.41 | 82.91 | 75.41 |
| SHENZHEN YOUBIYE SCIENCE AND TECHNOLOGY | 6 | 8.068 | 0.0 | 2.402 | 0.649 | 1.0 | 1.0 | 275.37 | 75.39 | 68.89 | 75.39 |
| HAOSEN RUNBO INTELLIGENT EQUIPMENT CHANGZHOU | 2 | 0.0 | 7.258 | 3.603 | 1.561 | 1.0 | 1.0 | 236.84 | 75.36 | 83.18 | 75.36 |

## 4. Decision Checklist Before Next Run

- [ ] Check which $t_0$ predictors carry statistically significant positive elasticities in `econometric_t0_impact_regressions.csv`.
- [ ] Compare Expert Theory Weights vs. Econometric Weights (`expert_vs_econometric_weights_spearman_r`).
- [ ] Proceed to Step 4 Run 03 (`make step4-run03 ENV=PROD`) for Family B: Supervised Predictive ML & Nascent-Sector Transfer.
