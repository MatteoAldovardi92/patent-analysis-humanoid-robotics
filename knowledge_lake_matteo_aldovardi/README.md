# Project Knowledge Lake (Local Workspace)

> **Note**: This directory is git-ignored and intended exclusively for local knowledge storage, lab exploration notebooks, raw extracts, and grounding context for AI agents and local CLI assistants (e.g. Gemini, Antigravity, Claude Code). Nothing in this directory is committed to the shared repository.

## Contents & Knowledge Architecture

| Resource / File | Category | Focus & Analytical Purpose |
| :--- | :--- | :--- |
| `00_tip_platform.ipynb` | Infrastructure & Auth | Setup and connection walkthrough for the Technology Intelligence Platform (TIP) and PATSTAT credentials. |
| `01_patstat_basics.ipynb` | Data Engineering | Foundational PATSTAT schema exploration, SQL query patterns, and baseline extraction routines. |
| `02_step1_general_description.ipynb` | Methodology (Step 1) | Sector definition, priority dating, growth benchmarking, CPC/WIPO sector breakdowns, and family deduplication. |
| `03_heuristics_for_sieving_high_value_patents.md` | Heuristics & Valuation | Distilled rules of thumb, econometric quality proxies (family size, normalized citations, examiner $X/Y$ codes, grant ratios, renewal annuities, oppositions), and PATSTAT filtering gotchas. |
| `How to use google scholar t....md` | Search Strategy | Academic keyword bridging, CPC/IPC code discovery, and query expansion techniques. |
| `Example_Patent_Analysis_in_a_different_sector_than_the_one_in_the_project.pdf` | Benchmark Report | Gold-standard example of report formatting, narrative flow, and analytical depth for the project deliverables. |

## Guidelines for AI Assistants & Agents

1. **Prioritize Distilled Domain Rules Over Generic Assumptions:**
   - Always check `03_heuristics_for_sieving_high_value_patents.md` before designing patent extraction queries, valuation formulas, or filtering pipelines.
   - Respect key data constraints: deduplicate by `docdb_family_id`, date by `earliest_filing_year`, apply the 2022 cutoff for longitudinal series, and filter `applt_seq_nr > 0` for corporate applicants.

2. **Maintain Separation of Concerns:**
   - This directory is an informational knowledge lake and scratchpad.
   - Reusable, production-grade pipeline code must be written to `src/`.
   - Formal test suites belong in `tests/`.
   - Core project documentation and rubrics belong in `docs/MASTERPLAN.md`.
