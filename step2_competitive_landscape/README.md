# Step 2: Competitive Landscape, Citation Networks & Spatial Spillovers

**Status:** `NOT STARTED` (blocked on **Step 1 Gate 1**)  
**Planned Runs:** **4 sequential runs** (`Run 01` through `Run 04`)  
**Primary Grounding:** [`step2_competitive_landscape_citations_and_spillovers.md`](../knowledge_lake_matteo_aldovardi/03_step_guides/step2_competitive_landscape_citations_and_spillovers.md) (`T10`, `T11`, `T30`, `T31`)

---

## 1. General Description of the Task

Step 2 maps **who owns the IP, how concentrated the market is, who learns from whom, and where knowledge spills over geographically**. It transitions from macro counts to firm-level industrial organization, directed citation graphs, science linkages (`TLS214`), and JTH (1993) regional localization econometrics (`NUTS 3`, `EPSG:3035`).

Key methodological rules enforced across all runs:
- **Strict Role Separation:** `applt_seq_nr > 0` for assignees, `invt_seq_nr > 0` for inventors; never trust `TLS201.nb_applicants`/`nb_inventors`.
- **Bottom-Up Entity Harmonization:** Clean `psn_name` via `cleanco` + regex and build a verified `GROUPS` parent-subsidiary map directly from the extracted robotics assignees (benchmarking cleaning rules against `PATSTAT_500_label_datav4.csv`).
- **EP-Only Citing Control for `APP` vs. `SEA`:** Bridge `TLS201` $\to$ `TLS211` $\to$ `TLS212` with `EP` citing filings so US Duty of Candor dumps do not distort applicant-citation networks.
- **NUTS-3 Hygiene:** Infer NUTS depth by string length (`len == 5`), apply DOCDB family NUTS borrowing, and validate against Eurostat `NUTS 2021`.

---

## 2. Run-by-Run Plan & What to Reasonably Expect

| Run | Focus | Environment | What to Reasonably Expect | Post-Run Decision for Next Run |
| :--- | :--- | :---: | :--- | :--- |
| **Run 01** | **Applicant Extraction & Entity Harmonization (`GROUPS`)** | PATSTAT `PROD` + Local | Extracts all applicants (`applt_seq_nr > 0`) with `psn_name`, `han_name`, and `psn_sector`, exports the top 100–200 raw/cleaned corporate names and subsidiary variants (e.g., corporate parent vs. robotics lab divisions). Expect significant fragmentation before manual `GROUPS` consolidation and a high share of `UNIVERSITY` / `GOV NON-PROFIT` alongside `COMPANY` entities. | Inspect top 150 assignees and lock the verified `config/groups_map.yaml` subsidiary-to-parent dictionary before computing concentration metrics. |
| **Run 02** | **Concentration Suite, Entry/Exit & Subfield Shifts** | PATSTAT `PROD` + Local | Computes all 6 Liston-Heyes & Pilkington metrics ($CR_4$, $HH$, $1/HH$, $CV$, Gini, Lotka $L$), Kendall $\tau_b$ rank stability, *de alio* (`new_to_the_sector`) vs. *de novo* (`new_to_patenting`) entry curves, and disappearance rates (masked $> \text{LAST\_COMPLETE\_YEAR}-3$). Expect low-to-moderate $HH$ (typical of a fluid/transitional emerging sector) with surging *de alio* entry from automotive, electronics, and AI firms alongside *de novo* robotics startups. | Review market structure & entry spikes, record initial PEST shocks, and confirm the top firm panel for citation network analysis. |
| **Run 03** | **EP Citation Network, `TLS215` $X/Y/A/I$ & `TLS214` NPL** | PATSTAT `PROD` | Builds the deduplicated `EP`-citing `TLS201` $\to$ `TLS211` $\to$ `TLS212` bridge, joins `TLS215` on all 3 keys `(pat_publn_id, citn_replenished, citn_id)`, constructs the `APP` inter-firm graph, and extracts `TLS214` NPL citations (`cited_npl_publn_id != "0"`). Expect heavy citation skewness (`>60%` zero-cited), high self-citation rates among top hubs, short science-to-patent lags $\Delta t_{\text{science}}$ in AI/control, and 1–3 upstream **"Tchibo Anomaly"** component specialists (`in_degree >> 0`, `out_degree ≈ 0`). | Review inter-firm hubs, `X`/`I` blocking ratios, and Tchibo Anomaly candidates to flag for Step 3 valuation & Electrolux M&A/CVC screening. |
| **Run 04** | **JTH (1993) NUTS-3 Spatial Spillovers** | PATSTAT `PROD` + `geopandas` | Assigns modal inventor NUTS-3 (`invt_seq_nr > 0`, DOCDB NUTS borrowing, `NUTS 2021` filter), computes distances in `EPSG:3035` via `.representative_point()` across 5 bands (`same NUTS 3` to `> 600 km`), and benchmarks `APP` vs. `SEA` and same-year cohort controls. Expect measurable same-NUTS-3 / `< 100 km` localization lift for `APP` over `SEA` and clear European robotics hubs (e.g., Munich, Zurich/ETH, Stuttgart, Northern Italy, Paris). | Interpret hub inflows/outflows (`into_hub` vs. `out_of_hub`), sign off **Gate 2**, and transition to **Step 3**. |
