# Patent Landscaping & Valuation: Humanoid Robotics for Electrolux AB

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Course: Innovation Management](https://img.shields.io/badge/Course-Innovation%20Management-informational.svg)](https://www.polito.it/)
[![Data Source: EPO TIP / PATSTAT](https://img.shields.io/badge/Data-EPO%20PATSTAT%20%26%20EPAB-red.svg)](https://www.epo.org/searching-for-patents/business/patstat.html)

Empirical patent landscaping, competitive network intelligence, and strategic IP portfolio valuation in **Humanoid Robotics, Bipedal Locomotion & Dexterous Manipulation**, developed for **Electrolux AB** (*Innovation Management & Patent Intelligence*, M.Sc. in Data Science & Engineering, Politecnico di Torino, A.Y. 2026/27).

> **Project Status:** Steps 0–2 are complete. Steps 3–5 are implemented and pending empirical execution on the EPO Technology Intelligence Platform (TIP) and local Python.

---

## 1. Strategic Mandate & Business Framing (Electrolux AB)

| Horizon | Target Environment | Mechatronic & IP Focus | Strategic Mode for Electrolux |
| :--- | :--- | :--- | :--- |
| **Horizon 1 (Near-Term, 1–3 yrs)** | **Smart Factory & Industrial Logistics** | Bipedal/wheeled-legged material handling, structured assembly, high-duty-cycle actuators (`B62D 57/02`, `B62D 57/032`, `B25J 9/`) | **Process adopter / pilot partner** on Electrolux manufacturing lines; avoid reinventing core locomotion IP. |
| **Horizon 2 (Medium/Long-Term, 3–8 yrs)** | **Unstructured Domestic & Assistive Environments** | Compliant manipulation (`B25J 15/00`, `B25J 17/02`), tactile sensing (`B25J 13/08`), human-safe control (`B25J 9/16`), domestic service (`B25J 9/0003`, `B25J 11/008`) | **M&A, CVC minority stakes, JVs, or targeted IP licensing** in enabling subsystems + leveraging Electrolux's **complementary assets** (service network, safety compliance, appliance ergonomics). |

### Core Five Mechatronic Pillars
1. **Pillar 1 — Bipedal Locomotion & Dynamic Balance:** `B62D 57/032`, `B62D 57/028`, `B62D 57/02`.
2. **Pillar 2 — Human-Form Morphology, Domestic Service & Program Control:** `B25J 9/0003`, `B25J 9/0087`, `B25J 9/16*`, `G05B 2219/40*` (auditing exoskeleton boundary `B25J 9/0006` & `A61H 3/00`).
3. **Pillar 3 — Articulated Joints & Dexterous Actuation:** `B25J 17/02` (`17/0208`), `B25J 9/1025`, `B25J 15/0009`, `B25J 15/08`–`15/12`.
4. **Pillar 4 — Multimodal Sensory Perception & Human-Safe Interaction:** `B25J 13/08` (`13/081`–`13/085`), `B25J 19/021`, `B25J 19/06`.
5. **Pillar 5 — Service Tasks & Autonomous Indoor Navigation:** `B25J 11/0005`, `B25J 11/008` (`11/0085`), `B25J 5/00`, `G05D 1/246`.

---

## 2. Project Pipeline (EPO TIP `PATSTAT` & `EPAB`)

| Step | Core Analytical Scope | Key Methods & Data Sources |
| :--- | :--- | :--- |
| **Step 0: Sector Delimitation** | Programmatic CPC verification (`CPCTitleListYYYYMM.zip`) + two-pronged retrieval (`Query A` tiered CPC/keywords with `.outerjoin` family propagation vs. `Query B` `BM25Okapi` & `graziasveva93/sbert-adapt-ub` `384`-dim similarity + Semantic Residual) + `100`-DOCDB-family manual P/R/$F_1$ audit. | `PatstatClient` (`TEST` $\to$ `PROD`), `TLS201`, `TLS202`, `TLS203`, `TLS224`. |
| **Step 1: Macro Landscape & NLP** | Dual-unit (`docdb_family_id` & `appln_id`) growth vs. PATSTAT baseline (`ipr_type = 'PI'`, `LAST_COMPLETE_YEAR = YEAR_MAX - 3`), WIPO Innovation Maturity Matrix ($R$ vs. $\log_{10} \sum w_i$), fractional CPC & WIPO-35/5 mixes, IP5 vs. R&D geography, `EPABClient` full text, and `BERTopic` (`UMAP(..., random_state=42)` + `c-TF-IDF` without `min_df`). | `TLS201`, `TLS224`, `TLS230`, `TLS901`, `TLS206`, `TLS207`, `EPABClient`. |
| **Step 2: Competitive Landscape & Spillovers** | Corporate applicant harmonization (`psn_name`, `cleanco`, regex `GROUPS`), 6 concentration metrics ($CR_4$, $HH$, $1/HH$, $CV$, Gini, Lotka $L$), *de alio* vs. *de novo* entry/exit, `EP`-only `APP` vs. `SEA` citation graph (`TLS215` $X/Y/A/I$), `TLS214` NPL science lag, and JTH (1993) NUTS-3 spatial spillovers (`EPSG:3035`, `.representative_point()`, 5 distance bands). | `TLS206`, `TLS207`, `TLS211`, `TLS212`, `TLS214`, `TLS215`, Eurostat `NUTS 2021`. |
| **Step 3: Present Valuation** | Empirical grant-lag window, Clarivate 4D Present Value Score with Ratio-to-Mean, Reciprocal Rank Fusion and Leave-One-Out sensitivity, plus mature patent quality profiles. | `TLS201`, `TLS215`, `TLS228`, `TLS231`, `EPAB.claims`. |
| **Step 4: Future Scoring & Magic Quadrant** | Build ex-ante features, compare econometric and predictive Future Scores, then combine Future Score (vision) with Step 3's Present Score (execution) in Run 04. | PATSTAT, Step 1 text artifacts and Step 3 Present Scores. |
| **Step 5: Strategic Synthesis** | Use Step 4's Magic Quadrant and upstream evidence for the Electrolux H1/H2 shortlist, PEST assessment, $e^3\text{value}$ analysis and report and deck scaffolds. | Steps 0–4 empirical outputs and course theory frameworks. |

---

## 3. Deliverables & Repository Structure

* **Team Size:** 3–4 students (*Innovation Management*, Politecnico di Torino).
* **Final Deliverables:** Executive Report (PDF, 15–20 pages), Presentation Slides (15 minutes), and reproducible Python/SQL notebooks & scripts.

| Path | Role |
| :--- | :--- |
| `step0_sector_delimitation/` | **Step 0** (`5` sequential runs): CPC verification, PATSTAT scoping, Query A, Query B (`sbert-adapt-ub`) & semantic residual, 100-family audit & freeze (`scripts/`, `outputs/`, `reports/`). |
| `step1_macro_landscape/` | **Step 1** (`5` sequential runs): Temporal baseline, technology mix / Maturity Matrix, IP5 vs. R&D geography, `EPABClient` + `BERTopic`, visual atlas. |
| `step2_competitive_landscape/` | **Step 2** (`4` sequential runs): Entity harmonization (`GROUPS`), concentration & entry/exit, `EP` citation graph & `TLS214` NPL, JTH (1993) NUTS-3 spillovers. |
| [`step3_present_valuation/`](step3_present_valuation/) | **Step 3** (`3` runs): Grant-lag calibration, Clarivate 4D and mature patent profiles. |
| [`step4_future_scoring/`](step4_future_scoring/) | **Step 4** (`4` runs): Ex-ante feature store, econometric and predictive scores, and Magic Quadrant. |
| [`step5_strategic_synthesis/`](step5_strategic_synthesis/) | **Step 5** (`3` runs): Theory-to-metric synthesis and PEST, Electrolux shortlist and $e^3\text{value}$, executive report and deck scaffolds. |
| `config/` | Shared verified configs (`sector_config.yaml`, `focal_patents.yaml`, `cpc_taxonomy_verified.yaml`). |
| `src/` | Shared Python library modules (`src/step0/`, etc.) aligned with EPO TIP (`PatstatClient`, `EPABClient`). |
| `tests/` | Automated unit tests (`unittest` / `pytest`). |
| `requirements.txt` | Core Python dependencies for local testing and TIP NLP/spatial analysis. |

---

## 4. Quickstart & Compliance

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m unittest discover -s tests
```

* **EPO PATSTAT Data Compliance:** Never commit bulk PATSTAT/EPAB extracts or personal API credentials to version control.
* **Academic Fair Use Disclaimer:** Independent academic study for *Innovation Management* at Politecnico di Torino; not commissioned or endorsed by Electrolux AB.
* **License:** Released under the [MIT License](LICENSE).
