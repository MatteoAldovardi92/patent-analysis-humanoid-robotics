# Step 3: Portfolio Valuation, Clarivate 4D Present Score & Magic Quadrant

**Status:** `NOT STARTED` (blocked on **Step 2 Gate 2**)  
**Planned Runs:** **4 sequential runs** (`Run 01` through `Run 04`)  
**Primary Grounding:** [`step3_valuation_scoring_and_magic_quadrant.md`](../knowledge_lake_matteo_aldovardi/03_step_guides/step3_valuation_scoring_and_magic_quadrant.md) (`T40`, Lecture 22 & 23)

---

## 1. General Description of the Task

Step 3 quantitatively scores corporate patent portfolios and individual seminal patents to separate **established IP fortresses** from **high-velocity emerging visionaries**, culminating in the **2D Magic Quadrant (Present Value Score vs. Future Score)** for Electrolux AB.

Key methodological rules enforced across all runs:
- **Empirical `WINDOW` & `MIN_FAMILIES` Calibration:** Never hardcode `T40`'s coffee-capsule bounds; plot our robotics cohort's EP grant-rate drop-off first to select a right-truncation-free scoring window and firm noise gate.
- **Clarivate 4D Present Value Score (`T40`):** Volume (`0.15`), Influence (`0.40`: 5-yr cohort-normalized `TLS228` + `TLS215` top-10% `X|I` blocking), Success (`0.20`: non-`WO`/non-`T` grant rate), and Globalization (`0.25`: distinct offices + `TLS231` `PGFP`/`VSFP`/`PG25` `NON-PAYMENT` validations).
- **Dual Aggregation & LOO Audit:** Compare Compensatory Weighted Mean (`method="mean"`) vs. Reciprocal Rank Fusion (`method="rrf"`) and run a full Leave-One-Out (LOO) Spearman $r_s$ robustness suite.
- **Size/Age-Unbiased Future Score & Sub-Score Preservation:** Combine post-`WINDOW` Relative Recency $R$, momentum, `sbert-adapt-ub` textual novelty, `TLS214` science push, and `EPAB` Claim 1 word-length breadth (shorter = broader) + SMOG/CLI readability, always preserving sub-dimension profiles.

---

## 2. Run-by-Run Plan & What to Reasonably Expect

| Run | Focus | Environment | What to Reasonably Expect | Post-Run Decision for Next Run |
| :--- | :--- | :---: | :--- | :--- |
| **Run 01** | **Grant-Lag Calibration & Firm Panel Sizing** | PATSTAT `PROD` | Plots EP grant rate by priority year and firm family-count distribution inside candidate windows. Expect EP grant rate to stabilize for older cohorts and drop sharply in the most recent `3–5` years; expect a clear elbow for `MIN_FAMILIES` separating established corporate panels (`15–40` firms) from young startups (`< MIN_FAMILIES`) tracked separately. | Lock `WINDOW = (y_start, y_end)` and `MIN_FAMILIES` (plus the separate startup watchlist) for Run 02. |
| **Run 02** | **Clarivate 4D Present Value Score (`mean` & `rrf`) + LOO** | PATSTAT `PROD` | Computes all 4 dimensions + refinements (`volume_change`, `applicant_share`, `blocking_share`, `family_success`, `ep_states`, `quadrilateral_share`), scores firms under `method="mean"` and `method="rrf"`, and runs the LOO & weight-sensitivity Spearman $r_s$ suite. Expect `mean` to reward scale outliers while `rrf` elevates focused high-quality specialists; expect high rank correlation ($r_s > 0.75$) except when dropping `Influence` or `Volume`. | Audit any large `mean` vs. `rrf` rank divergences (e.g., high-volume domestic filers vs. global `X\|I` blockers) and lock the Present Score ($X$-axis). |
| **Run 03** | **22 Quality Indicators, Claim-1 Breadth & Future Score** | PATSTAT + EPAB `PROD` | Extracts `EPAB.claims` to compute Independent Claim 1 word length (shorter = broader), SMOG, and Coleman–Liau Index alongside post-`WINDOW` Recency $R$, `volume_change`, `sbert-adapt-ub` novelty, Generality/Originality, and `TLS214` NPL intensity. Expect young startups and AI-control / dexterous-hand specialists to score high on Future ($Y$-axis) even with low Present ($X$-axis) scale. | Validate that Future Score is not spuriously correlated with firm age/size and lock the Future Score ($Y$-axis). |
| **Run 04** | **2D Magic Quadrant & Sub-Dimension Heatmaps** | Local Python | Combines Present ($X$) and Future ($Y$) into the 2D **Magic Quadrant** (`Leaders`, `Visionaries`, `Challengers`, `Niche Players`), plus per-firm `(Volume, Influence, Success, Globalization)` and `(Tech, Legal, Econ)` sub-score profiles. Expect clear separation between global industrial leaders (H1 pilot partners / FTO watch) and agile Visionaries (H2 CVC/M&A shortlist). | Confirm target shortlists across quadrants, sign off **Gate 3**, and transition to **Step 4**. |
