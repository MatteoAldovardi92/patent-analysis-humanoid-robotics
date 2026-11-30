# Step 3: Present Portfolio Valuation & Mature 22-Indicator Profiles (`T40`, `Lectures 22–23`)

> **Course Axis:** Vertical $Y$-Axis of the Strategic Magic Quadrant — **Ability to Execute (Present Score)**  
> **Grounding:** Official Tutorial 4 (`40_present_value_score.ipynb` / `T40`), Lecture 22 (`IM_Theory_5_Patent_valuation.pdf`), and Lecture 23.

## Sequential Pipeline (`make step3-run01..03 ENV=PROD`)

| Run | Script | Analytical Scope & Key Hygiene Guards |
| :--- | :--- | :--- |
| **Run 01** | `scripts/run_01_grant_lag_and_panel_calibration.py` | Plots priority-year EP grant rate & 3/5/7-year citation completeness (`first_publn_year + w <= LAST_YEAR`, excluding `9999` sentinels) to calibrate a right-truncation-free `present_window` and `MIN_FAMILIES` corporate panel gate (separating the `Young Startup Watchlist` for Step 4). |
| **Run 02** | `scripts/run_02_clarivate_4d_present_score.py` | Computes Clarivate 4D Present Value Score (`Volume`, `TLS228` 5-yr cohort-normalized + `TLS215` top-10% `X\|I` `Influence`, non-`WO`/non-`T` `Success`, `TLS231` `PGFP`/`VSFP`/`PG25 NON-PAYMENT` `Globalization`) under **Engine A (`mean`)** and **Engine B (`rrf`)**, plus the full Leave-One-Out (`LOO`) Spearman $r_s$ sensitivity suite. |
| **Run 03** | `scripts/run_03_mature_22_indicators_and_polito_profiles.py` | Evaluates mature `present_window` inventions across Lecture 22's **22 Patent Quality Indicators** (OECD Generality & Originality, Top-1% breakthroughs, `EPAB` Claim 1 word-length breadth, SMOG/CLI readability, `TLS231` max renewal year, deduplicated co-applicants) and preserves **PoliTo–Leonardo $(S_{\text{Tech}}, S_{\text{Legal}}, S_{\text{Econ}})$** profiles (*Legal Fortresses* vs. *R&D Pioneers*). |

*(Forward-looking *ex ante* valuation—both Econometric/Rule-Based and Supervised Predictive ML—and the 2D Magic Quadrant now reside in their dedicated phase: **`step4_future_scoring/`**.)*
