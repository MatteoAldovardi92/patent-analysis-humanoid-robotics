# Step 0: Technological Domain Delimitation & Verified CPC Taxonomy

**Status:** Ready for Run 00 / Run 01 (`NOT STARTED` on PATSTAT)  
**Planned Runs:** **5 sequential runs** (`Run 00` through `Run 04`, with `Run 04` split into `sample` $\to$ manual labeling $\to$ `freeze`)  
**Primary Grounding:** [`step0_sector_delimitation_and_cpc_taxonomy.md`](../knowledge_lake_matteo_aldovardi/03_step_guides/step0_sector_delimitation_and_cpc_taxonomy.md) (`T00`, `T01`, `T02`, `T20`, `T21`)

---

## 1. General Description of the Task

Step 0 defines and validates the **technological perimeter** of Humanoid Robotics, Bipedal Locomotion, and Dexterous Manipulation for Electrolux AB across two horizons (**Horizon 1:** industrial/factory humanoids; **Horizon 2:** domestic & assistive service robotics).

Because no single CPC symbol corresponds to "Humanoid Robots" (`0` hits in `CPCTitleList202608.zip`), Step 0 cannot rely on a single query signal. Instead, it combines:
1. **Programmatic CPC verification** against the official USPTO/EPO `CPCTitleListYYYYMM.zip` scheme (zero paraphrased titles or level drift).
2. **Query A (Structured Tiered CPC + Lexical Anchors):** Unconditional core subgroups (`Tier 1`) unioned with broad robotics subgroups intersected with humanoid lexical anchors (`Tier 2` $\cap$ keywords), propagated to all valid `PI` family members via `outerjoin`.
3. **Query B (Dense Semantic Retrieval & Semantic Residual):** Encoding raw English `Title + ". " + Abstract` with `graziasveva93/sbert-adapt-ub` ($384$-dim, `max_seq_length=512`, $L_2$-normalized), benchmarking against `BM25Okapi` and curated Focal Patents, and mining the **Semantic Residual** ($\mathcal{S}_{\text{semantic}} \setminus \mathcal{S}_{\text{Query A}}$) to uncover attorney euphemisms.
4. **100-DOCDB-Family Manual Precision / Recall / $F_1$ Audit** (target $\approx 70\%\text{--}80\%$ recall with high precision) before freezing the master `docdb_family_id` and `appln_id` cohort for Step 1.

---

## 2. Folder Layout & Collaborative Loop

| Subfolder | Purpose |
| :--- | :--- |
| `scripts/` | Sequential `.py` launchers (`run_00` $\to$ `run_04`). Every script builds on the previous run's artifacts. |
| `outputs/` | Deterministic per-run CSV/NPY/PNG artifacts, `run_manifest.json`, and an auto-generated `feedback_packet.md` containing all tables and samples needed for post-run review. |
| `reports/` | One Markdown decision report per run (`run_0X_<env>_report.md`, scaffolded automatically from [`REPORT_TEMPLATE.md`](reports/REPORT_TEMPLATE.md)) documenting empirical findings and explicit decisions locked for the next run. |

---

## 3. Run-by-Run Plan & What to Reasonably Expect

| Run | Script | Environment | What to Reasonably Expect | Post-Run Decision for Next Run |
| :--- | :--- | :---: | :--- | :--- |
| **Run 00** | [`run_00_build_cpc_taxonomy.py`](scripts/run_00_build_cpc_taxonomy.py) | Local / TIP | Parses all $\approx 254{,}000$ symbols from `CPCTitleListYYYYMM.zip` in `< 5` seconds. Verifies all candidate prefixes in [`config/sector_config.yaml`](../config/sector_config.yaml) with `0` missing codes and writes `config/cpc_taxonomy_verified.yaml`. Expect to confirm exact CPC hierarchy nuances (e.g., `B25J 9/0006` = Exoskeletons, `B25J 9/0003` = Home robots, `B25J 17/0208` = Compliance devices). | Confirm verified CPC list and launch Run 01 on `TEST` first, then `PROD`. |
| **Run 01** | [`run_01_cpc_scoping_and_sieve.py`](scripts/run_01_cpc_scoping_and_sieve.py) | PATSTAT `TEST` $\to$ `PROD` | On `TEST` (`~10k` pubs), expect sparse/small counts (`0`–`50` families per prefix) purely to validate SQL syntax. On `PROD`, expect broad parents (`B25J 9/16`, `B25J 13/08`, `G05D 1/246`) to return $10^4\text{--}10^5$ unconditional families but drop sharply ($< 5\%\text{--}15\%$) once intersected with humanoid keywords; core codes (`B62D 57/032`, `B25J 15/0009`, `G05B 2219/40*`) should return hundreds to a few thousand families. Boundary overlaps will show how much `B25J 9/0006` overlaps medical rehab `A61H 3/00`. | Review `cpc_prefix_counts.csv`, `cpc_prefix_samples.csv`, and `boundary_overlap_summary.csv`; lock `tier1_unconditional`, `tier2_with_keywords`, and `exclude_cpc_prefixes` in [`config/sector_config.yaml`](../config/sector_config.yaml). |
| **Run 02** | [`run_02_query_a_extraction.py`](scripts/run_02_query_a_extraction.py) | PATSTAT `PROD` | Extracts per-block family counts (`T1`, `T2`, `KW_DIAG`, `EXCL`), yearly/authority profiles, and propagates seed families to all valid `PI` applications. Expect `Query A` on `PROD` to yield roughly $3{,}000\text{--}15{,}000$ DOCDB families (and $2\times\text{--}4\times$ as many applications), with heavy `CN`, `US`, `JP`, `EP`, `KR` representation and a visible ramp-up post-2016. | Inspect `query_a_block_counts.csv`, yearly/authority tables, and `focal_candidates_to_label.csv`; select 5–10 gold-standard humanoid DOCDB family IDs into [`config/focal_patents.yaml`](../config/focal_patents.yaml). |
| **Run 03** | [`run_03_query_b_semantic_residual.py`](scripts/run_03_query_b_semantic_residual.py) | PATSTAT `PROD` + SBERT | Encodes the broad robotics English-abstract pool (`<= 25,000` families) with `graziasveva93/sbert-adapt-ub` (expect `< 1%` truncation at 512 tokens, median `~150–180` tokens). Expect low BM25 vs. SBERT top-$k$ overlap (`~10%–35%`), empirical cosine baseline floor around `0.25–0.35`, and a **Semantic Residual** (`semantic_residual_for_review.csv`) surfacing non-obvious euphemisms (e.g., *"articulated bipedal mobile apparatus"*). | Inspect top semantic residual families and cosine quantiles; decide whether to fold newly discovered lexical terms back into Query A (re-running Run 02) or proceed directly to Run 04a. |
| **Run 04** | [`run_04_audit_and_freeze.py`](scripts/run_04_audit_and_freeze.py) (`sample` $\to$ `freeze`) | Local / PATSTAT `PROD` | **4a (`--mode sample`):** Draws a stratified 100-DOCDB-family validation sheet across `A_and_B`, `A_only`, and `B_only_residual`. **4b (`--mode freeze`):** After manual `0/1` labeling, outputs Precision / Recall / $F_1$ for `A`, `B`, `A \| B`, and `A & B` (expect `A & B` highest precision, `A \| B` highest recall $\approx 70\%\text{--}85\%$) and freezes `step0_master_families.csv` & `step0_master_applications.csv`. | Sign off **Gate 0** in [`PROGRESS_BOARD.md`](../knowledge_lake_matteo_aldovardi/07_project_progress/PROGRESS_BOARD.md) and transition to **Step 1**. |
