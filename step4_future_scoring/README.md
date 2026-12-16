# Step 4: Ex-Ante Future Scoring (Econometric + Predictive ML) & Magic Quadrant (`Lecture 29`)

> **Course Axis:** Horizontal $X$-Axis of the Strategic Magic Quadrant — **Completeness of Vision (Future Score)**  
> **Grounding:** Official Lecture 29 (`29-2026-11-23-predicting-future-value.qmd` & `IM_Theory_6_Predicting_future_value.pdf`).

## Why Dedicated Step 4?
Evaluating which inventions and firms will lead **tomorrow** requires strictly $t_0$-observable *ex ante* features (**Zero-Leakage Rule**) across **two distinct methodological families** that deserve rigorous head-to-head investigation:
1. **Family A — Econometric & Rule-Based Scoring (`Run 02`):** Validates $t_0$ indicators econometrically on mature cohorts (OLS with priority-year fixed effects & HC1 robust SEs + Binomial Logit IRLS) and scores `2020–2025` filings via tailored Ratio-to-Mean and RRF recipes without statistical training leakage.
2. **Family B — Supervised Predictive ML & Multimodal Text (`Run 03`):** Trains temporal classifiers (`2000–2016` $\to$ `2017–2019` test $\to$ `2020–2025` predict), benchmarking within-cohort models (tabular & `sbert-adapt-ub` multimodal) against **CPC Hierarchy Neighboring** transfer (`B25J` / `B62D57`, Lecture 29 Humanoid Robotics Q&A) on **PR-AUC, Precision@$K$, Recall@$K$, and Base-Rate Lift** (never ROC-AUC), with permutation explainability and all 4 firm aggregation operators (`Mean`, `Sum`, `Top-Decile Share`, `Max/Top-3`).

## Sequential Pipeline (`make step4-run01..04 ENV=PROD`)

| Run | Script | Analytical Scope & Key Hygiene Guards |
| :--- | :--- | :--- |
| **Run 01** | `scripts/run_01_ex_ante_feature_store.py` | Extracts strict $t_0$ *ex ante* features (`early_family_size_t0` in $[t_0, t_0+1]$, single-pass set-based BigQuery `NR` recombination novelty, OECD Originality, `TLS214` NPL, pre-$t_0$ `sbert-adapt-ub` semantic novelty, `EPAB` Claim 1 breadth & SMOG/CLI, `TLS215` `X/Y` search report vulnerability) verified by `assert_zero_leakage`. |
| **Run 02** | `scripts/run_02_econometric_and_rule_based_future.py` | Estimates OLS (HC1 + Year FE) and Logit breakthrough models on mature cohorts, then builds the Rule-Based vs. Econometric-Weighted Company Future Scorecard + Boutique Startup Watchlist. |
| **Run 03** | `scripts/run_03_predictive_ml_and_multimodal.py` | Benchmarks temporal classifiers & adjacent-robotics transfer learning via **PR-AUC** and **Lift@$K$**, computes permutation feature attributions, and compares all 4 firm aggregation operators. |
| **Run 04** | `scripts/run_04_future_synthesis_and_magic_quadrant.py` | Audits Spearman concordance between Econometric and Predictive Future Scores and merges with Step 3's Clarivate 4D Present Score into the **Gartner 2D Magic Quadrant** for Gate 4 review. |
