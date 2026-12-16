# Generative AI Usage Statement

**Project:** Patent Landscaping & Valuation — Humanoid Robotics for Electrolux AB  
**Course:** Innovation Management (M.Sc. in Data Science & Engineering, Politecnico di Torino)  

---

## 1. Summary of Usage

Generative AI tools—primarily **Antigravity CLI** (an agentic command-line coding assistant)—were used to assist with **code implementation** and **report writing/editing**. All **executive decisions, methodological choices, analytical validations, and strategic interpretations** were made by the project team.

## 2. Division of Responsibilities

| Activity | Primary Owner | Role of Generative AI |
| :--- | :--- | :--- |
| **Strategic Framing & Executive Decisions** | **Human Team** | None. The Electrolux H1/H2 mandate, theoretical framing, and final strategic recommendations were defined and decided by the team. |
| **Technical & Methodological Choices** | **Human Team** | Advisory sounding board only. CPC taxonomy design, query iterations (`v1.2` $\to$ `v2.0`), manual precision auditing, corporate harmonization, valuation windows, and post-review methodological fixes (V1 $\to$ V3) were decided by the team. |
| **Code Implementation & Automation** | **AI-Assisted (Team-Supervised)** | Primary code generation for modular Python libraries (`src/`), pipeline runners (`step0`–`step5`), visualization scripts, `Makefile` targets, and unit tests, following specifications set by the team. |
| **Report Writing & Documentation** | **AI-Assisted (Team-Supervised)** | Drafting, structuring, formatting, and editorial polishing of Markdown documentation and written deliverables grounded strictly in team-verified empirical outputs. |

## 3. Human-in-the-Loop Supervision Workflow

To ensure transparency and prevent unverified end-to-end automation, the empirical pipeline was intentionally decomposed into **6 steps divided into 22 sequential runs** (`step0_sector_delimitation/` through `step5_strategic_synthesis/`):

- **Intermediate Inspection Gates:** Rather than executing a monolithic script, each run produces intermediate results on **EPO TIP (`PATSTAT` / `EPAB`)** alongside a dedicated Markdown feedback file (`feedback_packet.md`), a run report (`reports/run_0X_<env>_report.md`), execution metadata (`run_manifest.json`), and diagnostic tables/figures.
- **Human Sign-Off:** After each run, the team reviewed these intermediate artifacts to verify data hygiene, inspect anomalies, and decide whether to proceed, adjust parameters, or revise the methodology before moving to the next run.
- **Verification & Reproducibility:** Automated syntax and unit checks (`make check-syntax`, `make test`) and a final cross-step metric consistency audit (`step5_strategic_synthesis/run_03`) were used alongside human review to confirm that all reported figures and claims match the empirical pipeline outputs.

## 4. Academic Accountability

All code, empirical outputs, and written text produced with AI assistance were inspected, verified, and edited by the team. The authors take full responsibility for the accuracy, integrity, and originality of the analysis and final deliverables.
