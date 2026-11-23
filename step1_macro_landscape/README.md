# Step 1: Macro-Technological Landscape, Sector Dynamics & EPAB Dynamic NLP

**Status:** `NOT STARTED` (blocked on **Step 0 Gate 0** freeze)  
**Planned Runs:** **4 sequential runs** (`Run 01` through `Run 04`)  
**Primary Grounding:** [`step1_macro_landscape_and_epab_nlp.md`](../knowledge_lake_matteo_aldovardi/03_step_guides/step1_macro_landscape_and_epab_nlp.md) (`T02`, `T10`, `T20`, `T21`)

---

## 1. General Description of the Task

Step 1 delivers the **macro-level empirical description** of the frozen Step 0 Humanoid Robotics cohort. It answers how fast the sector is growing relative to all global patents, which technical sub-fields are accelerating vs. maturing, where protection is sought vs. where R&D originates, and how thematic topics evolve in full-text EP filings.

Key methodological rules enforced across all runs:
- **Dual Unit of Analysis:** Always compute both `docdb_family_id` (unique inventions, anchored by `MIN(earliest_filing_year)`) and `appln_id` (jurisdictional filings, anchored by `appln_filing_year`).
- **Right-Truncation Hygiene (`EPC Art. 93`):** Empirically calibrate `LAST_COMPLETE_YEAR = YEAR_MAX - 3` and exclude `9999` sentinels and truncated years from growth rates and `scope_profile`.
- **Fractional Technology Counting:** Split CPC subclasses equally ($1/K$) and rescale `TLS230_APPLN_TECHN_FIELD.weight` by `w / w_total` for WIPO 35 fields / 5 sectors.
- **EPAB Full Text & Reproducible `BERTopic`:** Handle `B1` missing abstracts (`language="EN"`, `output_type="list"`), use `graziasveva93/sbert-adapt-ub` + `UMAP(random_state=42)` + `HDBSCAN`, and pass `CountVectorizer(stop_words=...)` **without `min_df`**.

---

## 2. Run-by-Run Plan & What to Reasonably Expect

| Run | Focus | Environment | What to Reasonably Expect | Post-Run Decision for Next Run |
| :--- | :--- | :---: | :--- | :--- |
| **Run 01** | **Temporal Dynamics & PATSTAT Baseline** | PATSTAT `PROD` | Annual family and application time series vs. global PATSTAT `PI` baseline, `scope_profile` (PCT share with `appln_kind LIKE 'W%'`, family size, citation skewness, lagged grant rate). Expect a visible publication drop-off in the last 2–3 years (`EPC Art. 93`) and humanoid growth outpacing the global PATSTAT baseline post-2016. | Lock `YEAR_MIN`, `YEAR_MAX`, and `LAST_COMPLETE_YEAR` for all downstream Step 1–3 charts. |
| **Run 02** | **Technology Mix, SRTA & Innovation Maturity Matrix** | PATSTAT `PROD` | Fractional 4-char CPC subclasses, WIPO 35-field & 5-sector (`TLS230`/`TLS901`) breakdowns, Symmetric RTA ($\text{SRTA} \in [-1, +1]$), and the WIPO/IPOS Innovation Maturity Matrix (Relative Recency $R$ vs. $\log_{10} \sum w_i$). Expect *Mechanical engineering* (`B25J`, `B62D`) to dominate cumulative scale while *Control / Computer technology / Tactile sensing* sit in high-recency quadrants (*Hot* or *Emerging Interest*). | Confirm which CPC sub-fields and WIPO sectors map to Electrolux Horizon 1 vs. Horizon 2 and flag emerging niches for Step 2–3 deep dives. |
| **Run 03** | **Geography: IP5 Target Markets vs. R&D Origin** | PATSTAT `PROD` | Filing destination shares (`appln_auth` by `appln_id`, summing to `100%`) vs. inventor R&D origin (`person_ctry_code` with `invt_seq_nr > 0`, trimmed via `func.trim`). Expect a high missing-country share on domestic `CN`/`JP` filings prior to **DOCDB family borrowing**, and a clear contrast between domestic-heavy `CN` volume vs. internationalized `US`/`JP`/`EP`/`KR` portfolios. | Inspect raw vs. DOCDB-borrowed country sensitivity table and decide whether to include regional NUTS-2/3 pre-screening for Step 2. |
| **Run 04** | **EPAB Full-Text Extraction & `BERTopic` Evolution** | EPAB `PROD` + Local/TIP NLP | Streams English EP titles/abstracts/claims via `EPABClient.iterator(..., batch_size=5000)`, fits reproducible `BERTopic` (`UMAP(random_state=42)`, `HDBSCAN`), and outputs topic barcharts + `pd.crosstab` longitudinal share trajectories. Expect `5–15` substantive robotics topics plus `5%–20%` outlier `Topic -1` (excluded from area plot) and a visible rise in visuomotor/AI control & dexterous manipulation topics. | Review topic labels, tune `SECTOR_WORDS` or `min_cluster_size` if generic boilerplate dominates, sign off **Gate 1**, and transition to **Step 2**. |
