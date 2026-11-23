# Step 0: Technological Domain Delimitation (Query v1.2 + Gold Set + Semantic Residual)

**Status:** Aligned with team Query v1.2 (`B25J` / `B62D57/032` across CPC $\cup$ IPC) + Gold-Set Manual Labelling + `Patent SBERT-adapt-ub` Semantic Residual  
**Domain Rule:** Step 0 delimits the **pure Humanoid Robotics sector neutrally**—no downstream Electrolux H1/H2 strategic filtering is applied in Step 0 (that belongs in Step 4).  
**Primary Grounding:** [`config/sector.yaml`](../config/sector.yaml) & [`step0_sector_delimitation_and_cpc_taxonomy.md`](../knowledge_lake_matteo_aldovardi/03_step_guides/step0_sector_delimitation_and_cpc_taxonomy.md)

---

## 1. Pipeline Architecture (Run 00 $\to$ Run 04)

| Stage | Script / Notebook | Environment | Purpose & Key Outputs |
| :--- | :--- | :---: | :--- |
| **Run 00** | [`scripts/run_00_build_cpc_taxonomy.py`](scripts/run_00_build_cpc_taxonomy.py) | Local / TIP | Verifies Query v1.2 CPC class prefixes (`B25J`, `B62D57/032`) against live `CPCTitleList202608.zip` (`0` missing symbols) and writes `config/cpc_taxonomy_verified.yaml`. |
| **Run 01** | [`scripts/run_01_query_v12_extraction.py`](scripts/run_01_query_v12_extraction.py) | PATSTAT `TEST` $\to$ `PROD` | Executes Query v1.2 (`CPC ∪ IPC` + baseline/extra keywords, `strict_pi=True`, `appln_id < 900_000_000`, `2000–2025`, `truncated_from: 2023`), computes **15-seed recall & missed-seed diagnostics**, **13 known-player checks**, and draws the **100-family validation sample** (`validation_sample_to_label.csv`). |
| **Run 02** | [`scripts/label_patents.py`](scripts/label_patents.py) & [`notebooks/04_manual_labeling_widget.ipynb`](notebooks/04_manual_labeling_widget.ipynb) | Local / Jupyter | **Gold-Set Manual Labelling:** 5-package double-blind split (`P1`–`P5`, `["core", "borderline", "no"]`), browser GUI / `ipywidgets` card labeller, safe teammate merge (`--merge-into`), **Cohen's $\kappa$** and **95% Wilson CIs** (`make step0-label`, `make step0-eval-labels`). |
| **Run 03** | [`scripts/run_03_semantic_search_residual.py`](scripts/run_03_semantic_search_residual.py) & [`notebooks/06_step0_semantic_search.ipynb`](notebooks/06_step0_semantic_search.ipynb) | Offline / PATSTAT `PROD` + SBERT | **Semantic Search & Residual:** Uses labelled `core` patents as **Focal Pool $\mathcal{F}$** and `no` patents as **hard negatives** to benchmark `TF-IDF` vs. `graziasveva93/sbert-adapt-ub` (LOO focal similarity + CV LogReg ROC-AUC), then scores the candidate pool *outside* v1.2 (`B62D57/032` $\cup$ broad `B25J`) to extract $\mathcal{S}_{\text{residual}} = \mathcal{S}_{\text{semantic}} \setminus \mathcal{S}_{\text{v1.2}}$, test missed-seed recovery, and export a blind 30-patent `semantic_residual_to_label.csv`. |
| **Run 04** | [`scripts/run_04_residual_audit_and_freeze.py`](scripts/run_04_residual_audit_and_freeze.py) | Local / TIP | Evaluates the labelled 30-patent residual sample (strict/broad precision + **95% Wilson CI**) and freezes `outputs/frozen/<env>/step0_master_families.csv` (`v2_hybrid` or `v12_only`) for Step 1. |

---

## 2. Quick Commands

```bash
# Run 00: Verify Query v1.2 CPC classes
make step0-run00

# Run 01: Extract Query v1.2 + 15-seed recall + 100-family validation sample
make step0-run01 ENV=TEST
make step0-run01 ENV=PROD

# Run 02: Manual gold-set labelling & Cohen's kappa / Wilson CI evaluation
make step0-label
make step0-label-status
make step0-eval-labels

# Run 03: Semantic Search benchmark (offline) & live Semantic Residual (TIP PROD)
make step0-run03-offline
make step0-run03 ENV=PROD

# Run 04: Residual Wilson CI audit & master cohort freeze
make step0-run04-freeze ENV=PROD
```
