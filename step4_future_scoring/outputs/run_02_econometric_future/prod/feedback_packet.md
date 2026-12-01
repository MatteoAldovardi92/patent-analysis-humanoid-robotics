# Feedback Packet — `STEP4-RUN02-PROD`

- **Date (UTC):** `2026-12-01 14:50 UTC`
- **Environment:** `PROD`
- **Script:** `step4_future_scoring/scripts/run_02_econometric_and_rule_based_future.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.econometric_mature_window` | `[2005, 2019]` |
| `param.future_window` | `[2020, 2025]` |
| `param.hot_cpc4_subfields` | `['Y02P', 'F16H', 'F16F']` |
| `param.min_recent_families` | `5` |
| `param.prior_window` | `[2015, 2019]` |
| `metric.boutique_startups_watchlist` | `67` |
| `metric.expert_vs_econometric_weights_spearman_r` | `0.7278` |
| `metric.firms_scored_family_a` | `16` |
| `metric.logit_breakthrough_base_rate` | `0.212` |
| `metric.logit_mcfadden_pseudo_r2` | `0.0786` |
| `metric.n_mature_families` | `1349` |
| `metric.ols_within_r2` | `0.1718` |

## 2. Generated Artifacts

- `step4_future_scoring/outputs/run_02_econometric_future/prod/econometric_t0_impact_regressions.csv`
- `step4_future_scoring/outputs/run_02_econometric_future/prod/company_econometric_and_rule_future_scorecard.csv`
- `step4_future_scoring/outputs/run_02_econometric_future/prod/boutique_startup_future_watchlist.csv`
- `step4_future_scoring/outputs/run_02_econometric_future/prod/fig_02_econometric_effects_and_rule_scorecard.png`

## 3. Empirical Tables & Samples for Review

### Econometric Validation: OLS (HC1 + Year FE) & Logit Breakthrough Elasticities

| ex_ante_feature | ols_beta_1sd | ols_hc1_se | ols_t_stat | ols_p_value | logit_beta_1sd | logit_se | logit_z_stat | logit_p_value | logit_odds_ratio | logit_avg_marginal_effect |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| novel_recomb | -0.0214 | 0.0163 | -1.312 | 0.1899 | -0.0781 | 0.075 | -1.042 | 0.2976 | 0.9248 | -0.0118 |
| originality | 0.0612 | 0.0139 | 4.408 | 0.0 | 0.1949 | 0.0808 | 2.414 | 0.0158 | 1.2152 | 0.0295 |
| n_npl_cites | 0.0592 | 0.0183 | 3.226 | 0.0013 | 0.1953 | 0.0735 | 2.657 | 0.0079 | 1.2156 | 0.0296 |
| early_family_size_t0 | -0.0011 | 0.0233 | -0.047 | 0.9622 | -0.0575 | 0.0924 | -0.622 | 0.5338 | 0.9441 | -0.0087 |
| n_inventors | 0.0907 | 0.0214 | 4.232 | 0.0 | 0.3128 | 0.0973 | 3.216 | 0.0013 | 1.3673 | 0.0473 |
| n_cpc4 | 0.1203 | 0.0221 | 5.438 | 0.0 | 0.3892 | 0.0795 | 4.894 | 0.0 | 1.4758 | 0.0589 |
| no_xy_vulnerability | -0.0229 | 0.0157 | -1.461 | 0.1443 | -0.0401 | 0.0737 | -0.544 | 0.5864 | 0.9607 | -0.0061 |
| claim_1_breadth_inv | -0.0314 | 0.0081 | -3.871 | 0.0001 | -0.1438 | 0.3773 | -0.381 | 0.7031 | 0.8661 | -0.0218 |
| semantic_novelty_t0 | -0.025 | 0.0124 | -2.006 | 0.0451 | -0.1214 | 0.0778 | -1.56 | 0.1187 | 0.8857 | -0.0184 |

### Family A Company Future Scorecard (Rule-Based vs. Econometric Weights, Top 25)

| firm | recent_families | novelty_recomb | originality_top10 | science_closeness | semantic_novelty_ratio | hot_subfield_growth | claim1_breadth_and_legal | future_rule_mean | future_rule_rrf | future_econometric_rrf | future_score_econometric_primary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| WANDERCRAFT | 5 | 7.805 | 0.0 | 4.462 | 1.375 | 1.0 | 0.745 | 289.55 | 86.04 | 84.59 | 86.04 |
| GUANGZHOU LIGONG INDUSTRIAL | 55 | 0.71 | 3.825 | 0.649 | 0.623 | 5.0 | 0.654 | 195.43 | 84.56 | 89.98 | 84.56 |
| BEIJING ZHONGLIAN GUOCHENG TECHNOLOGY | 5 | 0.0 | 3.506 | 1.785 | 0.764 | 1.0 | 0.663 | 123.17 | 82.91 | 89.46 | 82.91 |
| RENZULLI EDUTAINMENT | 5 | 0.0 | 0.0 | 0.892 | 1.129 | 1.0 | 2.461 | 66.63 | 82.8 | 79.07 | 82.8 |
| FOURIER INTELLIGENCE | 75 | 0.0 | 2.337 | 0.833 | 0.869 | 5.0 | 0.629 | 150.31 | 81.98 | 88.02 | 81.98 |
| SOFTBANK / ALDEBARAN | 13 | 6.004 | 1.348 | 0.343 | 1.8 | 1.0 | 0.755 | 209.85 | 80.85 | 76.03 | 80.85 |
| QINGDAO CHOHO INDUSTRIAL | 5 | 0.0 | 0.0 | 0.892 | 0.524 | 1.0 | 0.99 | 44.56 | 79.94 | 79.07 | 79.94 |
| SHENZHEN EVERWIN PRECISION TECHNOLOGY | 5 | 0.0 | 0.0 | 0.0 | 0.59 | 1.0 | 2.461 | 53.25 | 79.45 | 72.61 | 79.45 |
| APPTRONIK | 7 | 0.0 | 0.0 | 2.55 | 1.291 | 2.0 | 0.598 | 79.88 | 78.91 | 84.66 | 78.91 |
| SHENZHEN SANKATEC TECHNOLOGY | 8 | 0.0 | 2.191 | 0.0 | 1.258 | 1.0 | 0.761 | 71.57 | 78.87 | 77.36 | 78.87 |
| LEJU ROBOTICS | 12 | 0.0 | 1.461 | 0.744 | 0.794 | 1.0 | 0.735 | 67.74 | 78.08 | 78.72 | 78.08 |
| XPENG ROBOTICS | 9 | 0.0 | 0.0 | 0.0 | 0.808 | 1.0 | 1.382 | 37.06 | 77.87 | 72.61 | 77.87 |
| NANJING BIO INSPIRED INTELLIGENT TECHNOLOGY | 6 | 0.0 | 0.0 | 0.0 | 1.195 | 1.0 | 1.088 | 32.65 | 77.2 | 72.61 | 77.2 |
| BEIJING INSPIRE ROBOTS TECHNOLOGY | 5 | 0.0 | 0.0 | 0.892 | 0.594 | 1.0 | 0.663 | 39.65 | 76.9 | 79.07 | 76.9 |
| NANJING TETRA ELECTRONIC TECHNOLOGY | 14 | 0.0 | 0.0 | 0.319 | 1.53 | 1.0 | 0.729 | 32.05 | 74.57 | 73.22 | 74.57 |
| UBTECH ROBOTICS | 79 | 1.482 | 1.331 | 1.638 | 0.854 | 0.5 | 0.684 | 106.67 | 72.63 | 69.33 | 72.63 |

### Boutique Startup Watchlist (`2..min_recent-1` Recent Families)

| firm | recent_families | novelty_recomb | originality_top10 | science_closeness | semantic_novelty_ratio | hot_subfield_growth | claim1_breadth_and_legal | future_rule_mean | future_rule_rrf | future_econometric_rrf | future_score_econometric_primary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| CITIC HEAVY INDUSTRIES | 3 | 0.0 | 5.826 | 6.872 | 0.552 | 1.0 | 1.663 | 268.47 | 96.44 | 96.55 | 96.44 |
| CHENGDU HANGTIAN KAITE ELECTROMECHANICAL TECHNOLOGY | 3 | 0.0 | 5.826 | 4.581 | 1.391 | 1.0 | 1.663 | 234.11 | 96.02 | 95.72 | 96.02 |
| HEFEI ZHONGKE SHENGU TECHNOLOGY DEVELOPMENT | 2 | 0.0 | 8.739 | 0.0 | 0.487 | 1.0 | 1.663 | 223.65 | 94.55 | 92.63 | 94.55 |
| WILD SC NINGBO INTELLIGENT TECHNOLOGY | 2 | 20.1 | 0.0 | 0.0 | 0.511 | 1.0 | 1.663 | 551.37 | 93.38 | 88.32 | 93.38 |
| SHANGHAI XINJUN TRANSMISSION SCIENCE TECHNOLOGY | 2 | 0.0 | 0.0 | 0.0 | 0.79 | 2.0 | 1.663 | 72.8 | 93.05 | 89.91 | 93.05 |
| SHANGHAI MICRO MOTOR RESEARCH INSTITUTE NO 21 RESEARCH INSTITUTE OF CHINA ELECTRONICS T... | 2 | 20.1 | 8.739 | 3.436 | 0.788 | 1.0 | 0.616 | 761.99 | 92.83 | 96.07 | 92.83 |
| RASTECH | 3 | 13.4 | 0.0 | 0.0 | 1.15 | 1.0 | 1.663 | 383.87 | 92.67 | 88.32 | 92.67 |
| SHANGHAI SAGE INTELLIGENT TECHNOLOGY | 3 | 13.4 | 5.826 | 4.581 | 2.594 | 1.0 | 0.674 | 554.27 | 92.54 | 95.72 | 92.54 |
| GUANGDONG TIANTAI ROBOT | 4 | 0.0 | 4.37 | 0.0 | 0.386 | 1.0 | 1.663 | 136.27 | 92.45 | 89.09 | 92.45 |
| NVIDIA | 3 | 0.0 | 0.0 | 2.291 | 0.983 | 1.0 | 1.663 | 83.24 | 92.28 | 88.88 | 92.28 |
| TIANJIN LANGSHUO ROBOT TECHNOLOGY | 2 | 0.0 | 0.0 | 0.0 | 0.321 | 1.0 | 1.663 | 48.87 | 91.99 | 88.32 | 91.99 |
| ROBOBLOCK SISTEM | 2 | 0.0 | 0.0 | 0.0 | 0.57 | 1.0 | 1.663 | 48.87 | 91.99 | 88.32 | 91.99 |
| SHENZHEN XIAOXIANG ELECTRIC TECHNOLOGY | 2 | 0.0 | 0.0 | 0.0 | 2.258 | 1.0 | 1.663 | 48.87 | 91.99 | 88.32 | 91.99 |
| GUANGDONG EVERWIN PRECISION TECHNOLOGY | 2 | 0.0 | 0.0 | 0.0 | 0.96 | 1.0 | 1.663 | 48.87 | 91.99 | 88.32 | 91.99 |
| MOTION TECHNOLOGIES | 2 | 0.0 | 0.0 | 0.0 | 0.672 | 1.0 | 1.663 | 48.87 | 91.99 | 88.32 | 91.99 |

## 4. Decision Checklist Before Next Run

- [ ] Check which $t_0$ predictors carry statistically significant positive elasticities in `econometric_t0_impact_regressions.csv`.
- [ ] Compare Expert Theory Weights vs. Econometric Weights (`expert_vs_econometric_weights_spearman_r`).
- [ ] Proceed to Step 4 Run 03 (`make step4-run03 ENV=PROD`) for Family B: Supervised Predictive ML & Nascent-Sector Transfer.
