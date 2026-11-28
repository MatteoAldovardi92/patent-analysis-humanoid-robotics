"""Step 4 — Run 02: Electrolux Target Shortlist, Make-Buy-Ally & $e^3\\text{value}$ Architecture.

Implements:
1. Maps Step 3 Magic Quadrant firms, Startup Watchlist, and Step 2 "Tchibo Anomaly" specialists
   into concrete entry modes for **Electrolux AB** across Horizon 1 (`Smart Factory RaaS`, 1-3 yrs)
   and Horizon 2 (`Domestic Modular Subsystems`, 3-8 yrs), specifying post-deal governance
   (*Preservation / Symbiosis* vs. *Absorption*, `Lecture 31`) and 5-category IP clauses.
2. Builds Electrolux's **Make-Buy-Ally Competence Portfolio Matrix** (`Corning-NASA`, `Lecture 31`).
3. Evaluates quantitative **$e^3\\text{value}$ Ecosystem Profitability & Reciprocity** ($\\Pi_i > 0 \\;\\forall i$,
   `Lecture 15 Part II`, `Ex 11-14`), proving why Electrolux must retain the household appliance
   **Data Flywheel** rather than falling into the *Connected Car Dashboard Trap*!

Outputs (`step4_strategic_synthesis/outputs/run_02_targets_e3value/<env>/`):
    - electrolux_h1_h2_target_shortlist.csv
    - electrolux_make_buy_ally_matrix.csv
    - e3value_actor_profitability.csv
    - fig_01_e3value_surplus_comparison.png
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_PIPELINE_CONFIG,
    POLITO_COLORS,
    STEP2_DIR,
    STEP3_DIR,
    STEP4_DIR,
    ensure_step_run_dir,
    load_pipeline_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.step4.strategy_synthesis import (
    evaluate_e3value_ecosystem_reciprocity,
    recommend_electrolux_targets,
)


def build_make_buy_ally_table() -> pd.DataFrame:
    """Build Electrolux's As-Is -> To-Be Make-Buy-Ally Competence Matrix (`Lecture 30-31`)."""
    return pd.DataFrame(
        [
            {
                "subsystem_layer": "Robot-Ready Smart-Appliance Mechanical/API Interfaces & Telemetry",
                "cpc_anchor": "B25J 11/0085, H04L / Matter",
                "competence_type": "Core (VRIO Sustainable Advantage)",
                "decision": "MAKE (Internal R&D + Consortium Lead)",
                "rationale": "Preserves Electrolux's household Data Flywheel & prevents commoditization (`Service Reversal`, L24).",
            },
            {
                "subsystem_layer": "Consumer Safety Certification (`ISO 13482`) & Global Field Maintenance",
                "cpc_anchor": "B25J 19/06",
                "competence_type": "Co-Specialized Complementary Asset (Teece 1986)",
                "decision": "MAKE / LEVERAGE AS BARGAINING CHIP",
                "rationale": "Robotics startups lack global home-repair networks; unlocks favorable H2 licensing & CVC terms.",
            },
            {
                "subsystem_layer": "Compliant Soft Grippers, Wrist Compliance & Tactile Skin",
                "cpc_anchor": "B25J 15/0009, B25J 17/0208, B25J 13/084",
                "competence_type": "Modular Enabling Bottleneck (H2 Laundry/Dishcare)",
                "decision": "BUY / BOLT-ON M&A or EXCLUSIVE LICENSE",
                "rationale": "High differentiation for delicate fabric/glassware handling; govern via Preservation/Symbiosis (L31).",
            },
            {
                "subsystem_layer": "Foundation Visuomotor / VLA Embodied AI Policies",
                "cpc_anchor": "B25J 9/16, G06N",
                "competence_type": "Fast-Clockspeed Exploration (High Winner's Curse Risk)",
                "decision": "ALLY / CVC MINORITY EQUITY (Real Options)",
                "rationale": "10-20x R&D talent dispersion & rapid obsolescence; stage minority CVC + domestic field-of-use rights.",
            },
            {
                "subsystem_layer": "Full-Body Bipedal Legged Locomotion & High-Torque Actuators",
                "cpc_anchor": "B62D 57/032",
                "competence_type": "Non-Core / Capital-Intensive Architectural Race",
                "decision": "ADOPT VIA H1 RaaS SLA (Never Reinvent In-House)",
                "rationale": "Pilot Leader platforms on Electrolux factory lines under OpEx SLA; homes favor wheeled-bimanual bases.",
            },
        ]
    )


def plot_e3value_surplus(e3_df: pd.DataFrame, out_path: Path) -> str:
    """Plot actor-level net economic surplus ($\\Pi_i$ in EUR) across H1 RaaS and H2 Data-Flywheel vs. Trap."""
    fig, ax = plt.subplots(figsize=(10.5, 5.0))
    if not e3_df.empty:
        labels = [f"{r['scenario'].split(':')[0]} · {r['actor'].split('(')[0].strip()}" for _, r in e3_df.iterrows()]
        vals_k = e3_df["net_surplus_eur"] / 1000.0
        colors = [POLITO_COLORS["teal"] if v > 0 else POLITO_COLORS["red"] for v in vals_k]
        ax.barh(labels[::-1], vals_k.iloc[::-1], color=colors[::-1])
        ax.axvline(0, color=POLITO_COLORS["navy"], lw=1.2)
        ax.set_xlabel("Annual Net Economic Surplus $\\Pi_i$ (Thousands EUR)")
        ax.set_title("$e^3\\text{value}$ Ecosystem Reciprocity Check ($\\Pi_i > 0$ Required for Every Actor)", fontweight="bold")
        ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 4 Run 02: Electrolux shortlist & e3value reciprocity.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="Upstream environment subfolder.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--allow-empty-quadrant", action="store_true", help="Run Make-Buy-Ally & e3value even if Step 3 Magic Quadrant is not yet generated.")
    args = parser.parse_args()

    env = args.env.upper()
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    s4 = pipe_cfg["step4"]
    top_k = int(s4.get("shortlist_top_k", 8))

    mq_path = ensure_step_run_dir(STEP3_DIR, "run_04_magic_quadrant", env=env) / "magic_quadrant_master_table.csv"
    tch_path = ensure_step_run_dir(STEP2_DIR, "run_03_citations_npl", env=env) / "tchibo_anomaly_upstream_specialists.csv"

    if mq_path.is_file():
        mq_df = pd.read_csv(mq_path)
    elif args.allow_empty_quadrant:
        mq_df = pd.DataFrame()
    else:
        raise FileNotFoundError(
            f"Missing {mq_path}. Execute `make step3-run04 ENV={env}` first, or pass --allow-empty-quadrant."
        )

    tch_df = pd.read_csv(tch_path) if tch_path.is_file() else None

    out_dir = ensure_step_run_dir(STEP4_DIR, "run_02_targets_e3value", env=env)
    shortlist_df = recommend_electrolux_targets(mq_df, tch_df, top_k=top_k)
    mba_df = build_make_buy_ally_table()
    e3_df = evaluate_e3value_ecosystem_reciprocity(s4.get("e3value_scenarios", {}))

    sh_out = out_dir / "electrolux_h1_h2_target_shortlist.csv"
    mba_out = out_dir / "electrolux_make_buy_ally_matrix.csv"
    e3_out = out_dir / "e3value_actor_profitability.csv"

    shortlist_df.to_csv(sh_out, index=False)
    mba_df.to_csv(mba_out, index=False)
    e3_df.to_csv(e3_out, index=False)

    fig1_rel = plot_e3value_surplus(e3_df, out_dir / "fig_01_e3value_surplus_comparison.png")

    rec_e3 = e3_df[~e3_df["scenario"].str.contains("Counterfactual")]
    all_rec_positive = bool(rec_e3["viable_positive_pi"].all()) if not rec_e3.empty else False

    write_step_feedback_packet(
        STEP4_DIR,
        out_dir,
        run_id=f"STEP4-RUN02-{env}",
        script="step4_strategic_synthesis/scripts/run_02_electrolux_shortlist_and_e3value.py",
        env=env,
        parameters={"shortlist_top_k": top_k},
        metrics={
            "shortlisted_targets": len(shortlist_df),
            "recommended_e3value_all_actors_positive": all_rec_positive,
        },
        artifacts=[
            str(sh_out.relative_to(PROJECT_ROOT)),
            str(mba_out.relative_to(PROJECT_ROOT)),
            str(e3_out.relative_to(PROJECT_ROOT)),
            fig1_rel,
        ],
        tables=[
            ("Electrolux AB Actionable H1/H2 Target Shortlist & Post-Deal Governance", shortlist_df, 15),
            ("Corning-NASA Make-Buy-Ally Competence Matrix (`Lecture 31`)", mba_df, 10),
            ("$e^3\\text{value}$ Actor Profitability & Dashboard-Trap Counterfactual", e3_df, 10),
        ],
        decision_questions=[
            "Review each shortlisted target in `electrolux_h1_h2_target_shortlist.csv` and verify product/robotics fit.",
            "Confirm $e^3\\text{value}$ unit-economics assumptions in `config/pipeline_config.yaml` satisfy $\\Pi_i > 0$ for all partners.",
            "Proceed to Step 4 Run 03 (`make step4-run03 ENV=PROD`) to audit end-to-end consistency & assemble report/deck scaffolds.",
        ],
        report_filename=f"run_02_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
