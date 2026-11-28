# Step 3: Portfolio Valuation, Clarivate 4D Present Score & Magic Quadrant

**Status:** `IMPLEMENTED` (Ready to execute after **Step 2 Gate 2**)  
**Shared Library:** [`src/step3/valuation_metrics.py`](../src/step3/valuation_metrics.py) & [`config/pipeline_config.yaml`](../config/pipeline_config.yaml)  
**Primary Grounding:** [`step3_valuation_scoring_and_magic_quadrant.md`](../knowledge_lake_matteo_aldovardi/03_step_guides/step3_valuation_scoring_and_magic_quadrant.md) (`T40`, Lecture 22 & Lecture 29)

---

## 1. Sequential Intermediate Runs (`Run 01` $\to$ `Run 04`)

| Stage | Script | Environment | Key Outputs & Collaborative Gate |
| :--- | :--- | :---: | :--- |
| **Run 01** | [`scripts/run_01_grant_lag_and_panel_calibration.py`](scripts/run_01_grant_lag_and_panel_calibration.py) | PATSTAT `PROD` | Plots EP grant rate & 3/5/7-year citation completeness by priority year to calibrate `present_window` empirically, and tests `MIN_FAMILIES` noise gates separating the `TOP` corporate panel from the **Young Startup Watchlist**. **Gate:** Lock `present_window` & `min_families` in [`config/pipeline_config.yaml`](../config/pipeline_config.yaml). |
| **Run 02** | [`scripts/run_02_clarivate_4d_present_score.py`](scripts/run_02_clarivate_4d_present_score.py) | PATSTAT `PROD` | Computes Clarivate 4D (**Volume**, 5-yr `TLS228` + `TLS215` top-10% `X\|I` **Influence**, non-`WO`/non-`T` **Success**, `TLS231` `PGFP`/`VSFP`/`PG25` `NON-PAYMENT` **Globalization** + `quadrilateral_share`), compares `method="mean"` vs. `method="rrf"`, and runs the full **Leave-One-Out (LOO)** Spearman $r_s$ audit. **Gate:** Lock Present Score ($Y$-axis). |
| **Run 03** | [`scripts/run_03_quality_indicators_and_future_score.py`](scripts/run_03_quality_indicators_and_future_score.py) | PATSTAT + EPAB `PROD` | Extracts `EPAB.claims` for Independent Claim 1 word length (`shorter = broader`), SMOG & Coleman–Liau readability, global-PATSTAT **Novelty in Recombination (`NR`)**, HJT/OECD Originality, `TLS214` science links, PoliTo–Leonardo $(S_{\text{Tech}}, S_{\text{Legal}}, S_{\text{Econ}})$ sub-scores, and zero-leakage *ex ante* **Future Score** (*Completeness of Vision*, $X$-axis). **Gate:** Lock Future Score ($X$-axis). |
| **Run 04** | [`scripts/run_04_magic_quadrant_and_profiles.py`](scripts/run_04_magic_quadrant_and_profiles.py) | Local Python | Combines Future ($X$) & Present ($Y$) into the 2D **Magic Quadrant** (`Leaders`, `Visionaries`, `Challengers`, `Niche Players` + `Emerging Visionaries` Startup Watchlist & Step 2 `Tchibo` specialist overlay), computes Vision–Execution Spearman $r_s$, and plots sub-score heatmaps. **Gate:** Close **Gate 3**. |

---

## 2. Quick Commands

```bash
make step3-run01 ENV=PROD
# -> Inspect fig_01_ep_grant_lag_and_window.png & lock present_window / min_families:
make step3-run02 ENV=PROD
make step3-run03 ENV=PROD
make step3-run04 ENV=PROD

# Re-test alternative weights offline in <2s without re-querying BigQuery:
make step3-run02 ENV=PROD CACHE=1
make step3-run03 ENV=PROD CACHE=1
make step3-run04 ENV=PROD
```
