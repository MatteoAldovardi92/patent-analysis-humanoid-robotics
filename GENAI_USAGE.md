# Generative AI Usage Statement

This document discloses how Generative AI (GenAI) tools were used during the development of the **Patent Landscaping & Valuation: Humanoid Robotics for Electrolux AB** project (*Innovation Management & Patent Intelligence*, M.Sc. in Data Science & Engineering, Politecnico di Torino, A.Y. 2026/27).

---

## 1. Tools & Guardrails

- **Tools Used:** Large Language Model (LLM) coding and research assistants (e.g., Gemini / Antigravity pair-programming environment) used strictly as an engineering, debugging, and quality-assurance copilot.
- **Methodological Guardrails:** Repository-level instruction files ([`AGENTS.md`](AGENTS.md) and [`GEMINI.md`](GEMINI.md)) were maintained to enforce course-aligned PATSTAT/EPAB data hygiene rules, prevent hallucinated CPC descriptions, and separate local syntax verification from live EPO TIP execution.

---

## 2. Scope of Generative AI Assistance

GenAI tools were used to assist with:
1. **Software Engineering & Refactoring:** Structuring modular Python libraries (`src/common/`, `src/step0/`–`src/step5/`), CLI runners, `Makefile` targets, and unit tests (`tests/`).
2. **Query & Pipeline Debugging:** Diagnosing SQLAlchemy/PATSTAT join issues, EPAB XML claim-parsing edge cases (`parse_claims_structure`), tie-handling in Reciprocal Rank Fusion (`rank(method="average")`), and spatial projection/distance calculations (`EPSG:3035`).
3. **Visualization & Presentation Polish:** Refining Matplotlib figure layouts, `300 DPI` export settings, and multi-panel splitting (`scripts/split_figures.py`).
4. **Documentation & QA Auditing:** Drafting technical documentation, README structure, and cross-checking numerical consistency between pipeline manifests (`run_manifest.json`, `collected_empirical_metrics.json`) and written deliverables ([`deliverables/QA_CHANGE_LOG_AND_RISKS.md`](deliverables/QA_CHANGE_LOG_AND_RISKS.md)).

---

## 3. Human Ownership, Verification & Academic Responsibility

All core scientific, empirical, and strategic work was designed, executed, and validated by the student authors:
- **Research Design & Strategic Framing:** Definition of the Electrolux AB H1/H2 mandate, five mechatronic pillars, and mapping to innovation management theory (Abernathy–Utterback, Henderson–Clark, Teece PFI, Rogers/Moore, $e^3\text{value}$).
- **Taxonomy & Ground-Truth Labeling:** Programmatic verification of every CPC code against the official `CPCTitleList` archive and **manual human annotation** of the 100-family validation sample and V2 delta/residual audits.
- **Live Empirical Execution:** All 22 production pipeline runs (`Step 0`–`Step 5`) were executed directly by the authors on the **EPO Technology Intelligence Platform (TIP)** against live `PATSTAT` and `EPAB` databases. No empirical numbers, p-values, citation counts, or ML scores were generated or fabricated by an LLM.
- **Critical Review & Final Sign-Off:** Every code change, statistical interpretation, caveat (e.g., EP citation sparsity, small-sample JTH/Magic Quadrant bounds, illustrative $e^3\text{value}$ assumptions), and final deliverable was critically reviewed and approved by the team.

---

## 4. Data Privacy & Licensing Compliance

- **No Bulk Data Exposure:** Bulk PATSTAT/EPAB extracts and raw intermediate CSV/Parquet files remained inside EPO TIP (and excluded via [`.gitignore`](.gitignore)); they were never uploaded to external public repositories.
- **Deterministic Reproducibility:** Every quantitative figure and table in this repository is deterministically produced by the tracked Python/SQL code and can be independently reproduced on EPO TIP following [`README.md`](README.md).
