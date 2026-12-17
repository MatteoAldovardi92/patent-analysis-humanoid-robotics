# Patent Landscaping & Valuation: Humanoid Robotics for Electrolux AB

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Course: Innovation Management](https://img.shields.io/badge/Course-Innovation%20Management-informational.svg)](https://www.polito.it/)
[![Data Source: EPO TIP / PATSTAT](https://img.shields.io/badge/Data-EPO%20PATSTAT%20%26%20EPAB-red.svg)](https://www.epo.org/searching-for-patents/business/patstat.html)

Empirical patent landscaping, competitive network intelligence, and strategic IP portfolio valuation in **Humanoid Robotics, Bipedal Locomotion & Dexterous Manipulation**, developed for **Electrolux AB** (*Innovation Management & Patent Intelligence*, M.Sc. in Data Science & Engineering, Politecnico di Torino, A.Y. 2026/27).

> **Project Status:** **Complete (V3 PROD — 22/22 pipeline stages executed & QA-verified)**. Final frozen cohort: **`4,036` DOCDB patent families** (`468` harmonized corporate assignees; diagnosed as **Fluid Phase / Pre-Dominant Design**, $HH = 0.0249$, $CR_4 = 26.8\%$, Relative Recency $R = 0.722$).

---

## 1. Strategic Mandate (Electrolux AB)

| Horizon | Target Environment | Core Mechatronic & IP Focus | Recommended Mode |
| :--- | :--- | :--- | :--- |
| **Horizon 1 (1–3 yrs)** | **Smart Factory & Industrial Logistics** | Bipedal/wheeled-legged material handling, high-duty-cycle actuators (`B62D 57/02–032`, `B25J 9/`) | **Process adopter / pilot partner** on Electrolux manufacturing lines; avoid reinventing core locomotion IP. |
| **Horizon 2 (3–8 yrs)** | **Unstructured Domestic & Assistive Homes** | Compliant manipulation (`B25J 15/00`, `17/02`), tactile sensing (`B25J 13/08`), human-safe control (`B25J 9/16`), domestic service (`B25J 9/0003`, `11/008`) | **CVC real-option minority stakes, targeted licensing, and early appliance API/dock standardization** leveraging Electrolux's complementary assets. |

---

## 2. Repository Structure

| Path | Description |
| :--- | :--- |
| [`config/`](config/) | Verified configuration files: [`sector.yaml`](config/sector.yaml), [`cpc_taxonomy_verified.yaml`](config/cpc_taxonomy_verified.yaml), [`pipeline_config.yaml`](config/pipeline_config.yaml), and [`groups_map.yaml`](config/groups_map.yaml). |
| [`src/`](src/) | Modular Python libraries (`src/common/`, `src/step0/`–`src/step5/`) implementing PATSTAT/EPAB queries, NLP/BERTopic, citation/spatial metrics, Clarivate 4D valuation, ML future scoring, and $e^3\text{value}$ modeling. |
| [`step0_sector_delimitation/`](step0_sector_delimitation/) | **Step 0 (`Runs 00–04`):** Programmatic CPC verification, Query v1.2/v2.0 extraction, dual-annotator manual precision & Cohen's $\kappa$ audit (`n = 100` gold + `n = 30` delta, [`inter_rater_reliability.json`](step0_sector_delimitation/outputs/run_02_gold_labels/inter_rater_reliability.json)), `sbert-adapt-ub` semantic residual check, and cohort freeze (`4,036` DOCDB families). |
| [`step1_macro_landscape/`](step1_macro_landscape/) | **Step 1 (`Runs 01–05`):** Temporal growth vs. PATSTAT baseline, fractional CPC4/WIPO-35 & Maturity Matrix, IP5 vs. R&D geography, `EPABClient` + `BERTopic` (`34` topics), and visual atlas. |
| [`step2_competitive_landscape/`](step2_competitive_landscape/) | **Step 2 (`Runs 01–04`):** Corporate harmonization (`468` firms), 6 concentration metrics ($CR_4$, $HH$, Gini, Lotka), `EP` citation network & `TLS214` NPL (`49.8%` share), and JTH (1993) NUTS-3 spatial spillovers. |
| [`step3_present_valuation/`](step3_present_valuation/) | **Step 3 (`Runs 01–03`):** Empirical EP grant-lag window (`2010–2018`), Clarivate 4D Present Value Score (Ratio-to-Mean & RRF, LOO ablation), and PoliTo–Leonardo 22-indicator profiles + Claim 1 XML breadth (`211` median words). |
| [`step4_future_scoring/`](step4_future_scoring/) | **Step 4 (`Runs 01–04`):** Zero-leakage $t_0$ ex-ante feature store, econometric (OLS/Logit) vs. predictive ML (`PR-AUC = 0.3555`, `1.721x` lift) Future Scores, and 2D Magic Quadrant. |
| [`step5_strategic_synthesis/`](step5_strategic_synthesis/) | **Step 5 (`Runs 01–03`):** Theory-to-metric & PEST synthesis, Electrolux H1/H2 shortlist & $e^3\text{value}$ reciprocity model, and consistency audit (`collected_empirical_metrics.json`). |
| [`figures_split/`](figures_split/) | Standalone `300 DPI` publication-ready PNG panels split from multi-panel Step 1–5 figures via [`scripts/split_figures.py`](scripts/split_figures.py) (indexed in [`figures_split/MANIFEST.md`](figures_split/MANIFEST.md)). |
| [`scripts/`](scripts/) | Verification and utility tooling (`check_syntax.py`, `cpc_tools.py`, `split_figures.py`, `verify_knowledge_lake.py`). |
| [`tests/`](tests/) | Automated unit tests (`test_smoke.py`, `test_step0_alignment.py`, `test_steps_1_to_5.py`). |
| [`Makefile`](Makefile) | Unified CLI entrypoint for local checks, tests, and every Step 0–5 EPO TIP run. |

### Branch & Milestone Lineage
All historical development branches are preserved alongside `main` to document the iterative methodology:
- `matteo_branch` — **V1 baseline** (`3,801`-family `v12_only` cohort, `22/22` stages).
- `matteo_branch_Version2` — **V2 expanded cohort** (`4,036`-family `v20_only` cohort, `300 DPI` split figures).
- `matteo_branch_Version3` — **V3 post-Q&A methodological fixes** (raw EPAB Claim 1 XML parsing, separated dual-scale Present Score panels, JTH All vs. Excl. Self-Citations).
- `matteo_branch_Version3_QA` / `main` — **Final QA-synchronized submission** (full cross-repo metric sync across Steps 3–5 and `figures_split/`).

---

## 3. Reproducibility Guide

The project separates **local verification** (which runs anywhere with Python 3.10+) from **empirical data extraction & modeling** (which runs on the **EPO Technology Intelligence Platform (TIP)** with live `PATSTAT` and `EPAB` access).

### A. Local Setup & Verification (No EPO TIP Required)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Verify syntax across all .py/.yaml/.json/.ipynb files and run unit tests
make check-syntax
make test

# Reproduce dual-annotator inter-rater reliability (Cohen's kappa across n=100 gold + n=30 delta)
make step0-cohen

# Optional: re-split multi-panel PNGs into standalone slide/report panels
make split-figures
```

### B. Full Empirical Reproduction on EPO TIP (`PATSTAT` + `EPAB`)
> **Prerequisite:** An authenticated EPO TIP workspace with `epo.tipdata` (`PatstatClient`, `EPABClient`). Bulk PATSTAT/EPAB CSV and Parquet caches stay inside TIP and are excluded from Git via [`.gitignore`](.gitignore). The official CPC title archive (`CPCTitleList202608.zip`, default `CPC_ZIP=/tmp/CPCTitleList202608.zip`) is downloaded automatically by passing `DOWNLOAD=1` to `step0-run00` below (or via `python3 step0_sector_delimitation/scripts/run_00_build_cpc_taxonomy.py --download`).

Run the pipeline sequentially (`ENV=TEST` for fast smoke-testing; `ENV=PROD` for full reproduction; append `CACHE=1` on supported steps to re-run plots/metrics offline from cached TIP CSVs):

```bash
# Step 0 — Sector Delimitation & Cohort Freeze (4,036 DOCDB families)
# Pass DOWNLOAD=1 on first run to fetch CPCTitleList202608.zip -> /tmp/CPCTitleList202608.zip
make step0-run00 DOWNLOAD=1
make step0-run01 ENV=PROD
make step0-run03 ENV=PROD
make step0-run04-freeze ENV=PROD STRATEGY=v20_only \
  DELTA_LABELED=step0_sector_delimitation/outputs/run_01_query_v12/prod/delta_v20_labeled_matteo.csv

# Step 1 — Macro Landscape, Geography & EPAB BERTopic
make step1-run01 ENV=PROD
make step1-run02 ENV=PROD
make step1-run03 ENV=PROD
make step1-run04 ENV=PROD INCLUDE_PATSTAT=1
make step1-run05 ENV=PROD

# Step 2 — Competitive Landscape, EP Citations, NPL & JTH Spatial Spillovers
make step2-run01 ENV=PROD
make step2-run02 ENV=PROD
make step2-run03 ENV=PROD
make step2-run04 ENV=PROD

# Step 3 — Present Portfolio Valuation (Clarivate 4D + PoliTo-Leonardo Profiles)
make step3-run01 ENV=PROD
make step3-run02 ENV=PROD
make step3-run03 ENV=PROD

# Step 4 — Ex-Ante Future Scoring & 2D Magic Quadrant
make step4-run01 ENV=PROD
make step4-run02 ENV=PROD
make step4-run03 ENV=PROD
make step4-run04 ENV=PROD

# Step 5 — Strategic Synthesis, Electrolux H1/H2 Shortlist & e3value Model
make step5-run01 ENV=PROD
make step5-run02 ENV=PROD
make step5-run03 ENV=PROD
```

Run `make help` to inspect all available targets and optional flags.

---

## 4. Team (Group 20)

*M.Sc. in Data Science & Engineering — Politecnico di Torino (A.Y. 2026/27)*

| Name | Student ID |
| :--- | :--- |
| Shabab Abdullah | `s351826` |
| Matteo Aldovardi | `s360426` |
| Derin Yilmaz | `s364250` |
| Daniele Ferrara | `s353385` |
| Kosar Amini | `s314979` |

---

## 5. Compliance & License

- **Generative AI Usage Statement:** See [`GENAI_usage_statement.md`](GENAI_usage_statement.md) for a transparent summary of AI-assisted implementation/writing and the team's human-in-the-loop verification workflow.
- **EPO PATSTAT / EPAB Data Compliance:** No bulk PATSTAT/EPAB extracts, raw database dumps, or personal API credentials are committed to version control. Only aggregate metrics, manifests, figures, and a small manual validation audit table are tracked.
- **Academic Fair Use Disclaimer:** Independent academic study developed for *Innovation Management* at Politecnico di Torino; not commissioned, sponsored, or endorsed by Electrolux AB.
- **License:** Released under the [MIT License](LICENSE).
