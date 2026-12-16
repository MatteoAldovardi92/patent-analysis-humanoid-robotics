# Root Agent Instructions (`AGENTS.md`)

> **Tracked Branch Helper:** See [`GEMINI.md`](GEMINI.md) and [`knowledge_lake_matteo_aldovardi/AGENTS.md`](knowledge_lake_matteo_aldovardi/AGENTS.md) for the complete rulebook, pedagogical style, and 12-point PATSTAT/EPAB data hygiene checklist. (`knowledge_lake_matteo_aldovardi/` remains git-ignored.)

---

## 1. Current State: Version 3 Final QA Sync (`matteo_branch_Version3_QA`) — V1, V2 & V3 Frozen Backups Preserved

- **Branch & Backup Contract:**
  - **Active Branch:** `matteo_branch_Version3_QA` (`1436ba3`) — final cross-repo QA synchronization (EPO TIP sync of `step3-run03`, `step4-run04`, `step5-run01..03`, re-split `figures_split/` PNGs, `deliverables/QA_CHANGE_LOG_AND_RISKS.md`, and 10-min 5-speaker narration script), branched cleanly from frozen `matteo_branch_Version3`.
  - **Frozen V3 Checkpoint (`DO NOT MODIFY`):** `matteo_branch_Version3` (`fa966cb`) preserves the 3 targeted post-Yas Slide Q&A project-level fixes (Claim 1 raw EPAB XML parsing in Step 3 Run 03, separated dual-scale panels in Step 3 Run 02 `fig_02`, and All vs. Excl. Self-Citations JTH panel in Step 2 Run 04 `fig_04`).
  - **Frozen V2 Baseline (`DO NOT MODIFY`):** `matteo_branch_Version2` (`53d47e7`) preserves the complete **Version 2 (`22/22` stages PROD, `4,036`-family `v20_only` cohort, Gates 0–5 closed, all `300 DPI` figures signed off)** pipeline untouched as a safe fallback checkpoint.
  - **Frozen V1 Backup (`DO NOT MODIFY`):** `matteo_branch` (`f51d2b1`) preserves the complete **Version 1 (`22/22` stages PROD, `3,801`-family `v12_only` cohort, Gates 0–5 closed)** end-to-end pipeline as a safe fallback and quantitative benchmark.
  - **Teammate Monitoring Branch (`READ-ONLY`):** `origin/shabab_v2_run` (Shabab's parallel V2 execution branch), checked out as a separate local Git worktree at `/Users/matteoaldovardi/Desktop/shabab-branch`. Refresh periodically with `git fetch origin && git -C /Users/matteoaldovardi/Desktop/shabab-branch checkout --detach origin/shabab_v2_run` (never edit files inside `shabab-branch/`).
- **Check Live Progress First:** [`knowledge_lake_matteo_aldovardi/07_project_progress/PROGRESS_BOARD.md`](knowledge_lake_matteo_aldovardi/07_project_progress/PROGRESS_BOARD.md) and [`RUN_LOG.md`](knowledge_lake_matteo_aldovardi/07_project_progress/RUN_LOG.md).
- **Current Repository Layout:**
  - `config/`: [`sector.yaml`](config/sector.yaml), [`cpc_taxonomy_verified.yaml`](config/cpc_taxonomy_verified.yaml), [`pipeline_config.yaml`](config/pipeline_config.yaml), and [`groups_map.yaml`](config/groups_map.yaml) (verified in Step 2).
  - `src/`: modular libraries (`src/common/`, `src/step0/`, `src/step1/`, `src/step2/`, `src/step3/`, `src/step4/`, `src/step5/`).
  - `step0_sector_delimitation/` through `step5_strategic_synthesis/`: sequential run pipelines, each generating CSV/PNG artifacts, `run_manifest.json`, `feedback_packet.md`, and `reports/run_0X_<env>_report.md` drafts for collaborative evaluation.
  - `tests/`: automated unit tests (`test_smoke.py`, `test_step0_alignment.py`, `test_steps_1_to_5.py`).
- **Purged Pre-Reset Legacy Files (Removed `2026-11-16`):** Legacy `config/cpc_taxonomy.yaml`, `outputs/cleaned_families.csv`, `src/sql/*.sql.j2`, `docs/MASTERPLAN.md`, `exploration/past_attempts/`, and `exploration/Unusable_Archive_files/` were removed; do not recreate or cite them from Git history.
- **Remaining Local Trashcan to Ignore:** `knowledge_lake_matteo_aldovardi/archive_past_attempts/`.

---

## 2. Reproducible Verification & Step Launcher Commands (`Makefile`)

- **Local Mac vs. EPO TIP Execution Boundary (`MANDATORY`):** NEVER try to run scripts locally on macOS that require `epo.tipdata` (PATSTAT/EPAB) or git-ignored TIP-only cached CSVs (`raw_*.csv`, `step0_master_families.csv`, `epab_en_corpus.csv`, etc.). Locally, only run syntax checks (`scripts/check_syntax.py`), Knowledge Lake checks (`scripts/verify_knowledge_lake.py`), unit tests (`tests/`), and CPC zip tools. After editing any pipeline/plotting script, verify syntax locally and give the user the exact `make ...` command(s) to run on **EPO TIP**.

Prefer these clean `make` targets over inline shell heredocs or ad-hoc regex one-liners (append `CACHE=1` on supported runs to re-evaluate parameter tweaks offline from cached CSVs):

- `make help` — List all repo automation and step-run targets.
- `make check-all` — Run syntax + Markdown box-drawing checks (`scripts/check_syntax.py`) + Knowledge Lake link & `INDEX.yaml` checks (`scripts/verify_knowledge_lake.py`).
- `make test` — Run unit tests across Steps 0–5 (`pytest` if installed, else `unittest discover -s tests`).
- `make cpc-lookup CODES="B62D57/032 B25J9/0003 G05D1/246"` / `make cpc-search Q="..."` / `make audit-cpc YAML=config/cpc_taxonomy_verified.yaml STRICT=1`.
- **Step 0 (`DONE` — `3,801` families frozen):** `make step0-run00`, `make step0-run01 ENV=TEST|PROD`, `make step0-label`, `make step0-eval-labels`, `make step0-run03-offline`, `make step0-run03 ENV=PROD`, `make step0-run04-freeze ENV=PROD`.
- **Step 1 (`DONE` — `Runs 01–05 PROD`, Gate 1 Closed):** `make step1-run01 ENV=TEST|PROD` $\to$ `make step1-run02 ENV=TEST|PROD` $\to$ `make step1-run03 ENV=TEST|PROD` $\to$ `make step1-run04 ENV=PROD INCLUDE_PATSTAT=1` $\to$ `make step1-run05 ENV=PROD`.
- **Step 2 (`DONE` — `Competitive Landscape, Citations & Spillovers`):** `make step2-run01-gold` / `make step2-run01 ENV=PROD` $\to$ `make step2-run02 ENV=PROD` $\to$ `make step2-run03 ENV=PROD` $\to$ `make step2-run04 ENV=PROD`.
- **Step 3 (`DONE` — `2010–2018`, `min_families=8`, `7` firms, Gate 3 Closed):** `make step3-run01 ENV=PROD` → `make step3-run02 ENV=PROD` → `make step3-run03 ENV=PROD`.
- **Step 4 (`DONE` — Multimodal RF `PR-AUC=0.3786`, `1.823x` lift, 2D Magic Quadrant, Gate 4 Closed):** `make step4-run01 ENV=PROD` → `make step4-run02 ENV=PROD` → `make step4-run03 ENV=PROD` → `make step4-run04 ENV=PROD`.
- **Step 5 (`DONE` — `22/22` stages audited, Electrolux H1/H2 shortlist & $e^3\text{value}$, Gate 5 Closed):** `make step5-run01 ENV=PROD` → `make step5-run02 ENV=PROD` → `make step5-run03 ENV=PROD`.
