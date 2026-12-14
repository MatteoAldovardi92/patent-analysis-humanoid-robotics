# Feedback Packet — `STEP4-RUN02-PROD`

- **Date (UTC):** `2026-12-14 09:49 UTC`
- **Environment:** `PROD`
- **Script:** `step4_future_scoring/scripts/run_02_econometric_and_rule_based_future.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.econometric_mature_window` | `[2005, 2019]` |
| `param.future_window` | `[2020, 2025]` |
| `param.hot_cpc4_subfields` | `['Y02P', 'F16H', 'Y02A']` |
| `param.min_recent_families` | `5` |
| `param.prior_window` | `[2015, 2019]` |
| `metric.boutique_startups_watchlist` | `161` |
| `metric.expert_vs_econometric_weights_spearman_r` | `0.6315` |
| `metric.firms_scored_family_a` | `44` |
| `metric.logit_breakthrough_base_rate` | `0.2152` |
| `metric.logit_mcfadden_pseudo_r2` | `0.0774` |
| `metric.n_mature_families` | `1464` |
| `metric.ols_within_r2` | `0.1798` |

## 2. Generated Artifacts

- `step4_future_scoring/outputs/run_02_econometric_future/prod/econometric_t0_impact_regressions.csv`
- `step4_future_scoring/outputs/run_02_econometric_future/prod/company_econometric_and_rule_future_scorecard.csv`
- `step4_future_scoring/outputs/run_02_econometric_future/prod/boutique_startup_future_watchlist.csv`
- `step4_future_scoring/outputs/run_02_econometric_future/prod/fig_02_econometric_effects_and_rule_scorecard.png`

## 3. Empirical Tables & Samples for Review

### Econometric Validation: OLS (HC1 + Year FE) & Logit Breakthrough Elasticities

| ex_ante_feature | ols_beta_1sd | ols_hc1_se | ols_t_stat | ols_p_value | logit_beta_1sd | logit_se | logit_z_stat | logit_p_value | logit_odds_ratio | logit_avg_marginal_effect |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| novel_recomb | -0.0206 | 0.0159 | -1.299 | 0.1943 | -0.0732 | 0.0709 | -1.032 | 0.3022 | 0.9295 | -0.0112 |
| originality | 0.0792 | 0.0136 | 5.811 | 0.0 | 0.2175 | 0.077 | 2.824 | 0.0047 | 1.2429 | 0.0333 |
| n_npl_cites | 0.0478 | 0.0157 | 3.035 | 0.0024 | 0.1588 | 0.0659 | 2.41 | 0.0159 | 1.1721 | 0.0243 |
| early_family_size_t0 | 0.0128 | 0.0232 | 0.552 | 0.581 | -0.0046 | 0.0869 | -0.053 | 0.9578 | 0.9954 | -0.0007 |
| n_inventors | 0.0834 | 0.0204 | 4.087 | 0.0 | 0.2861 | 0.0924 | 3.095 | 0.002 | 1.3313 | 0.0439 |
| n_cpc4 | 0.1149 | 0.0202 | 5.698 | 0.0 | 0.3733 | 0.0746 | 5.005 | 0.0 | 1.4525 | 0.0572 |
| no_xy_vulnerability | -0.013 | 0.0149 | -0.875 | 0.3818 | 0.0121 | 0.0709 | 0.171 | 0.8641 | 1.0122 | 0.0019 |
| claim_1_breadth_inv | -0.0308 | 0.0079 | -3.899 | 0.0001 | -0.1439 | 0.3776 | -0.381 | 0.7032 | 0.866 | -0.022 |
| semantic_novelty_t0 | -0.0309 | 0.0118 | -2.615 | 0.009 | -0.1294 | 0.075 | -1.726 | 0.0844 | 0.8787 | -0.0198 |

### Family A Company Future Scorecard (Rule-Based vs. Econometric Weights, Top 25)

| firm | recent_families | novelty_recomb | originality_top10 | science_closeness | semantic_novelty_ratio | hot_subfield_growth | claim1_breadth_and_legal | future_rule_mean | future_rule_rrf | future_econometric_rrf | future_score_econometric_primary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FIGURE AI | 51 | 1.165 | 3.921 | 1.752 | 0.829 | 1.0 | 0.978 | 166.1 | 87.75 | 89.83 | 87.75 |
| WANDERCRAFT | 5 | 11.879 | 0.0 | 5.255 | 1.458 | 1.0 | 0.687 | 403.7 | 85.3 | 82.41 | 85.3 |
| BEIJING ZHONGLIAN GUOCHENG TECHNOLOGY | 5 | 0.0 | 5.332 | 2.102 | 0.843 | 1.0 | 0.625 | 165.15 | 84.56 | 91.77 | 84.56 |
| GUANGZHOU LIGONG INDUSTRIAL | 55 | 1.08 | 4.12 | 0.764 | 0.683 | 5.0 | 0.618 | 218.13 | 84.38 | 89.81 | 84.38 |
| ZHEJIANG HUAZHEN ROBOT TRANSMISSION | 6 | 0.0 | 0.0 | 0.0 | 1.236 | 6.0 | 1.999 | 135.59 | 83.93 | 78.83 | 83.93 |
| RENZULLI EDUTAINMENT | 5 | 0.0 | 0.0 | 1.051 | 1.223 | 1.0 | 1.999 | 63.35 | 82.75 | 77.54 | 82.75 |
| NANJING TIANCHUANG INTELLIGENT TECHNOLOGY | 7 | 8.485 | 1.904 | 1.501 | 1.511 | 1.0 | 0.605 | 299.4 | 82.66 | 83.7 | 82.66 |
| FOURIER INTELLIGENCE | 91 | 0.653 | 2.344 | 0.808 | 0.94 | 6.0 | 0.602 | 189.96 | 82.31 | 87.26 | 82.31 |
| ABB SCHWEIZ | 6 | 0.0 | 2.222 | 5.255 | 1.69 | 1.0 | 0.575 | 149.49 | 81.89 | 88.32 | 81.89 |
| SHANGHAI QINGYUN ROBOT | 9 | 0.0 | 1.481 | 1.752 | 0.878 | 2.0 | 0.584 | 99.86 | 81.24 | 86.4 | 81.24 |
| WUHAN ZHENYOU TECHNOLOGY | 7 | 0.0 | 1.904 | 1.501 | 0.944 | 1.0 | 0.675 | 88.32 | 81.15 | 83.78 | 81.15 |
| NANJING BIO INSPIRED INTELLIGENT TECHNOLOGY | 7 | 0.0 | 3.809 | 0.0 | 1.368 | 1.0 | 0.762 | 105.21 | 81.12 | 82.58 | 81.12 |
| NANJING ESTUN KUZHUO TECHNOLOGY | 5 | 0.0 | 2.666 | 1.051 | 1.206 | 1.0 | 0.625 | 96.06 | 80.9 | 85.23 | 80.9 |
| SHENZHEN YOUBIYE SCIENCE AND TECHNOLOGY | 6 | 9.899 | 0.0 | 1.752 | 0.798 | 1.0 | 0.59 | 300.2 | 80.8 | 79.44 | 80.8 |
| SHENZHEN SANKATEC TECHNOLOGY | 8 | 0.0 | 3.333 | 0.0 | 1.359 | 1.0 | 0.7 | 94.76 | 80.22 | 81.82 | 80.22 |
| SHENZHEN EVERWIN PRECISION TECHNOLOGY | 5 | 0.0 | 0.0 | 0.0 | 0.644 | 1.0 | 1.999 | 47.59 | 80.15 | 73.33 | 80.15 |
| SHENZHEN CHANGYING ROBOT | 5 | 0.0 | 0.0 | 0.0 | 0.644 | 1.0 | 1.999 | 47.59 | 80.15 | 73.33 | 80.15 |
| SHANGHAI KEPLER ROBOT | 6 | 0.0 | 0.0 | 0.0 | 0.768 | 1.0 | 1.999 | 47.59 | 80.15 | 73.33 | 80.15 |
| BEIJING DONGYI ARTIFICIAL INTELLIGENCE TECHNOLOGY | 9 | 0.0 | 0.0 | 0.0 | 0.626 | 1.0 | 1.999 | 47.59 | 80.15 | 73.33 | 80.15 |
| SHANGHAI XINLANG TECHNOLOGY GROUP | 7 | 0.0 | 0.0 | 0.0 | 1.278 | 1.0 | 1.999 | 47.59 | 80.15 | 73.33 | 80.15 |
| SONGYAN POWER BEIJING TECHNOLOGY | 13 | 0.0 | 0.0 | 0.0 | 1.079 | 1.0 | 1.999 | 47.59 | 80.15 | 73.33 | 80.15 |
| JINGSHI TECHNOLOGY SHANGHAI | 16 | 0.0 | 0.0 | 0.0 | 0.547 | 1.0 | 1.999 | 47.59 | 80.15 | 73.33 | 80.15 |
| SHANGHAI XINFU TECHNOLOGY | 9 | 0.0 | 0.0 | 0.0 | 1.435 | 1.0 | 1.999 | 47.59 | 80.15 | 73.33 | 80.15 |
| APPTRONIK | 7 | 0.0 | 0.0 | 3.003 | 1.408 | 2.0 | 0.575 | 88.87 | 80.03 | 83.99 | 80.03 |
| LEJU ROBOTICS | 14 | 0.0 | 0.952 | 1.126 | 0.859 | 1.0 | 0.71 | 64.18 | 79.75 | 79.42 | 79.75 |

### Boutique Startup Watchlist (`2..min_recent-1` Recent Families)

| firm | recent_families | novelty_recomb | originality_top10 | science_closeness | semantic_novelty_ratio | hot_subfield_growth | claim1_breadth_and_legal | future_rule_mean | future_rule_rrf | future_econometric_rrf | future_score_econometric_primary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HAOSEN RUNBO INTELLIGENT EQUIPMENT CHANGZHOU | 2 | 0.0 | 7.318 | 4.111 | 1.528 | 1.0 | 1.434 | 252.67 | 96.42 | 96.27 | 96.42 |
| CITIC HEAVY INDUSTRIES | 3 | 0.0 | 4.879 | 8.221 | 0.57 | 1.0 | 1.434 | 265.54 | 95.78 | 94.82 | 95.78 |
| CHENGDU HANGTIAN KAITE ELECTROMECHANICAL TECHNOLOGY | 3 | 0.0 | 4.879 | 5.481 | 1.485 | 1.0 | 1.434 | 224.44 | 95.42 | 94.23 | 95.42 |
| HUASHENGKONG INTELLIGENT TECHNOLOGY GUANGDONG | 2 | 0.0 | 7.318 | 0.0 | 0.649 | 1.0 | 1.434 | 191.01 | 94.28 | 92.8 | 94.28 |
| HEFEI ZHONGKE SHENGU TECHNOLOGY DEVELOPMENT | 2 | 0.0 | 7.318 | 0.0 | 0.522 | 1.0 | 1.434 | 191.01 | 94.28 | 92.8 | 94.28 |
| JIANGSU WISDOM WORKS TECHNOLOGY RESEARCH INSTITUTE | 2 | 0.0 | 7.318 | 0.0 | 0.518 | 1.0 | 1.434 | 191.01 | 94.28 | 92.8 | 94.28 |
| SHENZHEN XIAOXIANG ELECTRIC TECHNOLOGY | 2 | 0.0 | 7.318 | 0.0 | 2.416 | 1.0 | 1.434 | 191.01 | 94.28 | 92.8 | 94.28 |
| MUYU XINGHE TECHNOLOGY INNOVATION GUANGDONG | 2 | 0.0 | 0.0 | 4.111 | 0.554 | 1.0 | 1.434 | 106.31 | 94.08 | 91.77 | 94.08 |
| DEEPROBOTICS | 2 | 0.0 | 0.0 | 4.111 | 0.753 | 1.0 | 1.434 | 106.31 | 94.08 | 91.77 | 94.08 |
| KUNLUN ZHISHU CHENGDU TECHNOLOGY | 2 | 0.0 | 0.0 | 4.111 | 0.578 | 1.0 | 1.434 | 106.31 | 94.08 | 91.77 | 94.08 |
| ZHIYUAN INNOVATION SHANGHAI TECHNOLOGY | 2 | 0.0 | 0.0 | 4.111 | 1.475 | 1.0 | 1.434 | 106.31 | 94.08 | 91.77 | 94.08 |
| NINGBO ARTMAN TRANSMISSION | 2 | 0.0 | 0.0 | 0.0 | 0.959 | 3.0 | 1.434 | 90.91 | 93.24 | 90.19 | 93.24 |
| WILD SC NINGBO INTELLIGENT TECHNOLOGY | 2 | 24.769 | 0.0 | 0.0 | 0.547 | 1.0 | 1.434 | 663.87 | 93.12 | 88.3 | 93.12 |
| GUANGDONG HANTAI PRECISION TECHNOLOGY | 2 | 0.0 | 0.0 | 0.0 | 3.523 | 2.0 | 1.434 | 67.78 | 93.09 | 89.97 | 93.09 |
| NANTONG XIANGJUN ROBOT | 3 | 0.0 | 0.0 | 0.0 | 0.746 | 2.0 | 1.434 | 67.78 | 93.09 | 89.97 | 93.09 |

## 4. Decision Checklist Before Next Run

- [ ] Check which $t_0$ predictors carry statistically significant positive elasticities in `econometric_t0_impact_regressions.csv`.
- [ ] Compare Expert Theory Weights vs. Econometric Weights (`expert_vs_econometric_weights_spearman_r`).
- [ ] Proceed to Step 4 Run 03 (`make step4-run03 ENV=PROD`) for Family B: Supervised Predictive ML & Nascent-Sector Transfer.
