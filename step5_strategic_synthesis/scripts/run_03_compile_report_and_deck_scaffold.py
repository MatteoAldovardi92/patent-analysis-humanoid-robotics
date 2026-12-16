"""Step 5 — Run 03: Cross-Step Consistency Audit & Executive Report / 15-Min Deck Scaffolds.

Verifies end-to-end internal coherence (`4.0/15` Rubric Points) across all Step 0-5 `run_manifest.json`
ledgers and compiles data-populated Markdown blueprints for:
1. **Executive Project Report (`15-20` pages)**: Structured section-by-section with embedded empirical
   tables and figure references from Steps 0-5.
2. **Presentation Deck (`15` minutes) + Technical Appendix (`Lecture 29` Two-Tier Rule)**:
   - **Main Slides**: Purely managerial definitions of Present & Future Scores, correlation explanation,
     Magic Quadrant positioning, $e^3\\text{value}$ business model, and H1/H2 Board recommendations
     (*zero raw mathematical formulas on main slides!*).
   - **Technical Appendix**: SQL hygiene rules, fractional counting formulas, `BERTopic` parameters,
     Clarivate 4D `mean` vs. `rrf` equations, and Leave-One-Out Spearman $r_s$ tables.

Outputs (`step5_strategic_synthesis/outputs/run_03_final_package/<env>/`):
    - pipeline_manifest_audit.csv
    - executive_report_15_20pp_blueprint.md
    - presentation_deck_15min_and_appendix.md
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    STEP0_DIR,
    STEP1_DIR,
    STEP2_DIR,
    STEP3_DIR,
    STEP4_DIR,
    STEP5_DIR,
    df_to_markdown_table,
    ensure_step_run_dir,
    write_step_feedback_packet,
)
from src.step5.strategy_synthesis import load_json_if_exists


def collect_pipeline_manifests(env: str) -> pd.DataFrame:
    """Check completion status & timestamps across all upstream sequential runs (`Step 0` -> `Step 5 Run 02`)."""
    e = env.lower()
    expected = [
        ("Step 0", "Run 00: CPC Taxonomy", STEP0_DIR / "outputs" / "run_00_cpc_taxonomy" / "run_manifest.json"),
        ("Step 0", "Run 01: Query v1.2", STEP0_DIR / "outputs" / "run_01_query_v12" / e / "run_manifest.json"),
        ("Step 0", "Run 03: Semantic Residual", STEP0_DIR / "outputs" / "run_03_semantic_residual" / e / "run_manifest.json"),
        ("Step 0", "Run 04: Audit & Freeze", STEP0_DIR / "outputs" / "run_04_freeze" / e / "run_manifest.json"),
        ("Step 1", "Run 01: Temporal Baseline", STEP1_DIR / "outputs" / "run_01_temporal_baseline" / e / "run_manifest.json"),
        ("Step 1", "Run 02: Tech Mix & Maturity", STEP1_DIR / "outputs" / "run_02_tech_mix_maturity" / e / "run_manifest.json"),
        ("Step 1", "Run 03: Geography & Borrowing", STEP1_DIR / "outputs" / "run_03_geography" / e / "run_manifest.json"),
        ("Step 1", "Run 04: EPAB & BERTopic", STEP1_DIR / "outputs" / "run_04_epab_bertopic" / e / "run_manifest.json"),
        ("Step 1", "Run 05: Visual Atlas", STEP1_DIR / "outputs" / "run_05_visual_atlas" / e / "run_manifest.json"),
        ("Step 2", "Run 01: Harmonization", STEP2_DIR / "outputs" / "run_01_harmonization" / e / "run_manifest.json"),
        ("Step 2", "Run 02: Concentration & Entry", STEP2_DIR / "outputs" / "run_02_concentration_entry" / e / "run_manifest.json"),
        ("Step 2", "Run 03: EP Citations & NPL", STEP2_DIR / "outputs" / "run_03_citations_npl" / e / "run_manifest.json"),
        ("Step 2", "Run 04: JTH Spillovers", STEP2_DIR / "outputs" / "run_04_spatial_spillovers" / e / "run_manifest.json"),
        ("Step 3", "Run 01: Grant-Lag Calibration", STEP3_DIR / "outputs" / "run_01_calibration" / e / "run_manifest.json"),
        ("Step 3", "Run 02: Clarivate 4D Present", STEP3_DIR / "outputs" / "run_02_present_score" / e / "run_manifest.json"),
        ("Step 3", "Run 03: Mature 22 Indicators & PoliTo", STEP3_DIR / "outputs" / "run_03_mature_profiles" / e / "run_manifest.json"),
        ("Step 4", "Run 01: Ex-Ante Feature Store", STEP4_DIR / "outputs" / "run_01_ex_ante_features" / e / "run_manifest.json"),
        ("Step 4", "Run 02: Econometric Future", STEP4_DIR / "outputs" / "run_02_econometric_future" / e / "run_manifest.json"),
        ("Step 4", "Run 03: Predictive ML Future", STEP4_DIR / "outputs" / "run_03_predictive_ml" / e / "run_manifest.json"),
        ("Step 4", "Run 04: Magic Quadrant", STEP4_DIR / "outputs" / "run_04_magic_quadrant" / e / "run_manifest.json"),
        ("Step 5", "Run 01: Theory & PEST", STEP5_DIR / "outputs" / "run_01_theory_pest" / e / "run_manifest.json"),
        ("Step 5", "Run 02: Shortlist & e3value", STEP5_DIR / "outputs" / "run_02_targets_e3value" / e / "run_manifest.json"),
    ]
    rows = []
    for step_lbl, stage_lbl, m_path in expected:
        data = load_json_if_exists(m_path)
        rows.append(
            {
                "step": step_lbl,
                "stage": stage_lbl,
                "executed": bool(data),
                "run_id": data.get("run_id", "PENDING"),
                "timestamp_utc": str(data.get("timestamp_utc", ""))[:19],
                "artifacts_count": len(data.get("artifacts", [])),
            }
        )
    return pd.DataFrame(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 5 Run 03: Consistency audit & deliverable scaffolds.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="Environment subfolder.")
    args = parser.parse_args()

    env = args.env.upper()
    e = env.lower()
    out_dir = ensure_step_run_dir(STEP5_DIR, "run_03_final_package", env=env)

    audit_df = collect_pipeline_manifests(env)
    audit_out = out_dir / "pipeline_manifest_audit.csv"
    audit_df.to_csv(audit_out, index=False)

    th_csv = STEP5_DIR / "outputs" / "run_01_theory_pest" / e / "theory_to_metric_synthesis.csv"
    sh_csv = STEP5_DIR / "outputs" / "run_02_targets_e3value" / e / "electrolux_h1_h2_target_shortlist.csv"
    mba_csv = STEP5_DIR / "outputs" / "run_02_targets_e3value" / e / "electrolux_make_buy_ally_matrix.csv"
    e3_csv = STEP5_DIR / "outputs" / "run_02_targets_e3value" / e / "e3value_actor_profitability.csv"

    th_md = df_to_markdown_table(pd.read_csv(th_csv), max_rows=12) if th_csv.is_file() else "_Run Step 5 Run 01 to populate._"
    sh_md = df_to_markdown_table(pd.read_csv(sh_csv), max_rows=12) if sh_csv.is_file() else "_Run Step 5 Run 02 to populate._"
    mba_md = df_to_markdown_table(pd.read_csv(mba_csv), max_rows=10) if mba_csv.is_file() else "_Run Step 5 Run 02 to populate._"
    e3_md = df_to_markdown_table(pd.read_csv(e3_csv), max_rows=10) if e3_csv.is_file() else "_Run Step 5 Run 02 to populate._"

    report_md = "\n".join(
        [
            "# Executive Report Blueprint: Humanoid Robotics Patent Landscaping & Valuation for Electrolux AB",
            "",
            "> **Target Length:** 15-20 pages PDF | **Course:** Innovation Management (Politecnico di Torino, A.Y. 2026/27)",
            "",
            "## Section 1. Executive Mandate & Technological Perimeter (2-3 pp) — *Step 0*",
            "- Electrolux AB dual-horizon strategic framing: Horizon 1 (Smart Factory RaaS, 1-3 yrs) vs. Horizon 2 (Domestic Service Subsystems, 3-8 yrs).",
            "- Verified CPC 2026-08 taxonomy (`B25J`, `B62D57/032`), Query v1.2 (`CPC U IPC`), 100-family Gold Set Wilson CI, and `sbert-adapt-ub` Semantic Residual audit.",
            "",
            "## Section 2. Macro-Technological Landscape & Dynamic Topic Evolution (3-4 pp) — *Step 1*",
            "- Dual-unit (`docdb_family_id` & `appln_id`) growth vs. PATSTAT `PI` baseline (`EPC Art. 93` truncation shaded).",
            "- Fractional CPC4 / WIPO-35 mix, Symmetric RTA (`SRTA`), WIPO Innovation Maturity Matrix ($R$ vs. $\\log_{10}\\sum w_i$), IP5 vs. DOCDB-borrowed R&D origin, and `EPAB` + `BERTopic` shifts.",
            "",
            "## Section 3. Competitive Structure, Citation Networks & Spatial Spillovers (3-4 pp) — *Step 2*",
            "- `PATSTAT_500`-benchmarked applicant harmonization (`GROUPS`), 6 concentration indices (`CR4`, `HH`, `1/HH`, `CV`, Gini, Lotka `L`), *de alio* vs. *de novo* entry.",
            "- `EP`-controlled `APP` inter-firm network, upstream **'Tchibo Anomaly'** component specialists, `TLS214` science lag, and `EPSG:3035` JTH (1993) regional spillovers.",
            "",
            "## Section 4. Present Portfolio Valuation — Ability to Execute (2 pp) — *Step 3*",
            "- Empirical grant-lag `WINDOW` & `MIN_FAMILIES` calibration, Clarivate 4D Present Score (`mean` vs. `rrf` + LOO Spearman $r_s$ audit).",
            "- Mature 22 Patent Quality Indicators (Claim 1 breadth, SMOG/CLI readability, `TLS231` renewals) & PoliTo-Leonardo *Legal Fortress* vs. *R&D Pioneer* profiles.",
            "",
            "## Section 5. Ex-Ante Future Scoring & Strategic Magic Quadrant (2-3 pp) — *Step 4*",
            "- Zero-leakage $t_0$ feature store: global-PATSTAT Recombination Novelty (`NR`), pre-$t_0$ semantic novelty, HJT Originality, `TLS215` `X/Y` vulnerability.",
            "- Family A (OLS HC1 + Year FE / Logit, rule-based scorecard) vs. Family B (temporal ML, CPC transfer, PR-AUC & Lift@$K$), concordance audit, and 2D Magic Quadrant.",
            "",
            "## Section 6. Strategic Synthesis, $e^3\\text{value}$ Architecture & Board Roadmap (4-5 pp) — *Step 5*",
            "",
            "### 6.1 Master Empirical-to-Theory Evidence Table",
            "",
            th_md,
            "",
            "### 6.2 Make-Buy-Ally Competence Matrix (`Corning-NASA`, Lecture 31)",
            "",
            mba_md,
            "",
            "### 6.3 Actionable Target Shortlist & Post-Deal Governance",
            "",
            sh_md,
            "",
            "### 6.4 Quantitative $e^3\\text{value}$ Ecosystem Reciprocity",
            "",
            e3_md,
            "",
        ]
    )

    deck_md = "\n".join(
        [
            "# 15-Minute Board Presentation Deck & Technical Appendix Blueprint (`Lecture 29` Two-Tier Rule)",
            "",
            "> **Mandatory Lecture 29 Rule:** Main presentation slides contain **zero raw mathematical formulas**. Present & Future Scores, correlation diagnostics, privacy/cost trade-offs, and entry modes are framed strictly in managerial business language; all equations and LOO robustness tables reside in the **Technical Appendix**.",
            "",
            "## Part A — Main Managerial Deck (Slides 1-12, 15 Minutes)",
            "",
            "1. **Slide 1 — Executive Thesis for Electrolux AB:** Why Humanoid Robotics matters now across Horizon 1 (Factories) & Horizon 2 (Homes).",
            "2. **Slide 2 — Defining the Perimeter Rigorously (Step 0):** How we isolated genuine humanoid inventions and filtered quadruped/industrial-arm noise.",
            "3. **Slide 3 — Sector Momentum & Maturity Map (Step 1):** Growth outpacing global patenting; hot vs. emerging mechatronic subfields.",
            "4. **Slide 4 — Global Battlegrounds: Where Protection Is Sought vs. Invented (Step 1):** IP5 commercial markets vs. R&D talent hubs.",
            "5. **Slide 5 — Shifting Technical Frontiers in Full-Text Claims & Abstracts (Step 1):** Transition from classical gait mechanics to visuomotor control & compliant hands.",
            "6. **Slide 6 — Market Fragmentation & Wave of New Entrants (Step 2):** Pre-dominant-design structure (*de novo* startups vs. diversifying tech/auto giants).",
            "7. **Slide 7 — Who Learns from Whom & European Robotics Clusters (Step 2):** Hidden upstream component specialists & hyper-local European R&D hubs.",
            "8. **Slide 8 — Evaluating Today's Strongest Portfolios vs. Tomorrow's Pioneers (Steps 3-4):** Managerial meaning of *Ability to Execute* (Present Score) and *Completeness of Vision* (Future Score), and **why they diverge**.",
            "9. **Slide 9 — The Humanoid Robotics Magic Quadrant (Step 4):** Leaders, Visionaries, Challengers, and Emerging Startup Watchlist.",
            "10. **Slide 10 — External Forces (PEST) & Make-Buy-Ally Competence Roadmap (Step 5):** Leveraging Electrolux's safety, appliance, and service assets while avoiding the Winner's Curse.",
            "11. **Slide 11 — Business Model & $e^3\\text{value}$ Ecosystem Design (Step 5):** H1 Factory RaaS SLA & H2 Smart-Appliance Data-Flywheel protection.",
            "12. **Slide 12 — Concrete M&A, CVC, JV & FTO Action Plan (Step 5):** Prioritized target shortlist, post-deal autonomy (*Preservation/Symbiosis*), and staged budget.",
            "",
            "---",
            "",
            "## Part B — Technical Appendix (Backup Slides A1-A6 for Q&A)",
            "",
            "- **Appendix A1 — PATSTAT & EPAB Hygiene Ledger:** `ipr_type='PI'`, `appln_id < 900_000_000`, `EPC Art. 93` truncation, DOCDB family borrowing, `NUTS 2021` `EPSG:3035` validation.",
            "- **Appendix A2 — Fractional Counting, SRTA & Relative Recency Formulas:** Equal CPC4 split ($1/K$), rescaled `TLS230` WIPO weights, $R = \\frac{\\sum w_i \\cdot i}{n \\sum w_i}$, `BERTopic` (`sbert-adapt-ub`, `UMAP(random_state=42)`, no `min_df`).",
            "- **Appendix A3 — Entity Resolution (`PATSTAT_500` $P/R/F_1$) & 6 Concentration Metrics:** $CR_4, HH, 1/HH, CV, \\text{Gini}, \\text{Lotka } L$, Kendall's $\\tau_b$.",
            "- **Appendix A4 — Clarivate 4D Present Value Specification & LOO Sensitivity:** Ratio-to-Mean ($S^{\\text{mean}}_f = 100 \\sum w_k x_{f,k}/\\bar{x}_k$) vs. RRF ($S^{\\text{RRF}}_f = 100 \\sum w_k \\frac{c+1}{c+\\text{pos}_{f,k}}$), `TLS231` `PG25` `NON-PAYMENT` filter, and LOO Spearman $r_s$ table.",
            "- **Appendix A5 — Zero-Leakage *Ex Ante* Future Score & Legal Readability:** Global-PATSTAT Recombination Novelty (`NR`), HJT bias-corrected Originality, Claim 1 All-Elements breadth, SMOG & Coleman-Liau formulas, OLS/Logit elasticities, and ML PR-AUC / Lift@$K$ benchmark.",
            "- **Appendix A6 — Quantitative $e^3\\text{value}$ Surplus Equations:** Actor-level cash/data reciprocity $\\Pi_i > 0 \\;\\forall i$.",
            "",
        ]
    )

    rep_out = out_dir / "executive_report_15_20pp_blueprint.md"
    deck_out = out_dir / "presentation_deck_15min_and_appendix.md"
    rep_out.write_text(report_md, encoding="utf-8")
    deck_out.write_text(deck_md, encoding="utf-8")

    n_done = int(audit_df["executed"].sum())
    write_step_feedback_packet(
        STEP5_DIR,
        out_dir,
        run_id=f"STEP5-RUN03-{env}",
        script="step5_strategic_synthesis/scripts/run_03_compile_report_and_deck_scaffold.py",
        env=env,
        parameters={"target_report_pages": "15-20", "target_deck_minutes": 15},
        metrics={
            "pipeline_stages_executed": f"{n_done}/{len(audit_df)}",
            "all_stages_complete": bool(n_done == len(audit_df)),
        },
        artifacts=[
            str(audit_out.relative_to(PROJECT_ROOT)),
            str(rep_out.relative_to(PROJECT_ROOT)),
            str(deck_out.relative_to(PROJECT_ROOT)),
        ],
        tables=[("End-to-End Pipeline Execution Audit (`Step 0` -> `Step 5`)", audit_df, 25)],
        decision_questions=[
            f"Confirm `pipeline_stages_executed` reaches `{len(audit_df)}/{len(audit_df)}` on `PROD` before freezing final PDF/PPTX deliverables.",
            "Verify zero raw formulas appear on Slides 1-12 of the presentation deck (`Lecture 29` rule).",
            "Sign off Gate 5 in `PROGRESS_BOARD.md` and record final run entry in `RUN_LOG.md`.",
        ],
        report_filename=f"run_03_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
