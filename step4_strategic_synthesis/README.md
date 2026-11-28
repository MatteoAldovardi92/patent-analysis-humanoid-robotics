# Step 4: Strategic Frameworks, PEST Analysis & Electrolux Board Mandate

**Status:** `IMPLEMENTED` (Consumes verified Step 0–3 empirical artifacts under the **Empirical Thread Rule**)  
**Shared Library:** [`src/step4/strategy_synthesis.py`](../src/step4/strategy_synthesis.py) & [`config/pipeline_config.yaml`](../config/pipeline_config.yaml)  
**Primary Grounding:** [`step4_strategic_frameworks_and_electrolux_mandate.md`](../knowledge_lake_matteo_aldovardi/03_step_guides/step4_strategic_frameworks_and_electrolux_mandate.md) (`TH-A`–`TH-D`, Lectures 01–31)

---

## 1. Sequential Intermediate Runs (`Run 01` $\to$ `Run 03`)

| Stage | Script | Environment | Key Outputs & Collaborative Gate |
| :--- | :--- | :---: | :--- |
| **Run 01** | [`scripts/run_01_theory_metric_and_pest_synthesis.py`](scripts/run_01_theory_metric_and_pest_synthesis.py) | Local Python | Harvests Step 0–3 `run_manifest.json` metrics, empirically diagnoses Abernathy–Utterback / Klepper lifecycle phase, builds the 8-framework **Theory-to-Metric Evidence Table**, and compiles the quantified **PEST & Regulatory Matrix** (`ISO 13482`, EU AI Act, Machinery Reg. `2023/1230`, `EPC Art. 52`, `UP/UPC`). |
| **Run 02** | [`scripts/run_02_electrolux_shortlist_and_e3value.py`](scripts/run_02_electrolux_shortlist_and_e3value.py) | Local Python | Maps Magic Quadrant & Tchibo-specialist firms into **Electrolux H1/H2 Entry Modes** (RaaS SLA, CVC Real Options, Bolt-On M&A, Licensing, FTO), **Make–Buy–Ally** competence matrix + *Preservation/Symbiosis* post-deal governance (`Lecture 31`), and checks **$e^3\text{value}$ Actor Reciprocity** ($\Pi_i > 0\;\forall i$, H2 Data-Flywheel protection vs. Dashboard Trap). |
| **Run 03** | [`scripts/run_03_compile_report_and_deck_scaffold.py`](scripts/run_03_compile_report_and_deck_scaffold.py) | Local Python | Audits execution status across all 18 pipeline stages and generates data-populated Markdown blueprints for the **15–20 Page Executive Report** and **15-Minute Board Presentation Deck + Technical Appendix** (enforcing `Lecture 29`'s zero-formula main-deck rule). |

---

## 2. Quick Commands

```bash
# Full PROD strategic synthesis (once Steps 1-3 are executed):
make step4-run01 ENV=PROD
make step4-run02 ENV=PROD
make step4-run03 ENV=PROD

# Early structural preview before all upstream PROD runs complete:
make step4-run01 ENV=PROD ALLOW_PARTIAL=1
make step4-run02 ENV=PROD ALLOW_EMPTY=1
make step4-run03 ENV=PROD
```
