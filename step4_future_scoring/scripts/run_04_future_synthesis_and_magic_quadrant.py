"""Step 4 — Run 04: Econometric vs. Predictive Future Synthesis & Gartner 2D Magic Quadrant (`Gate 4`).

Combines:
1. **Horizontal $X$-Axis (*Completeness of Vision — Future Score*, Step 4)**:
   - Synthesizes **Family A (`Run 02` Econometric & Rule-Based)** and **Family B (`Run 03` Supervised
     Predictive ML)** company scores, auditing cross-paradigm Spearman concordance $r_s$ and rank gaps.
2. **Vertical $Y$-Axis (*Ability to Execute — Present Score*, Step 3 `Run 02`)**:
   - Merges Clarivate 4D Present Value Scores (`present_score_primary` + refinement columns `blocking_share`,
     `quadrilateral_share`, `ep_states`), Step 2's **"Tchibo Anomaly"** upstream component specialists, and
     `Emerging Visionaries (Startup Watchlist)`.
3. **Vision–Execution Correlation & Sub-Dimension Profiles (`Lecture 29` Mandatory Check)**:
   - Computes Pearson $r$ and Spearman $r_s$ between Present Execution and Future Vision and generates
     multi-dimensional percentile heatmaps (**Gate 4 Closed**).

Outputs (`step4_future_scoring/outputs/run_04_magic_quadrant/<env>/`):
    - future_paradigm_concordance_table.csv
    - magic_quadrant_master_table.csv
    - fig_04_magic_quadrant_2d.png
    - fig_05_subdimension_profile_heatmap.png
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
import seaborn as sns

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
from src.step4.future_scoring import (
    build_magic_quadrant_table,
    synthesize_econometric_and_predictive_future,
)


def plot_magic_quadrant(mq_df: pd.DataFrame, mq_stats: dict, out_path: Path) -> str:
    """Plot the official Gartner-oriented 2D Magic Quadrant (`Future` on X, `Present` on Y, `Lecture 29`)."""
    fig, ax = plt.subplots(figsize=(9.8, 7.0))
    both = mq_df.dropna(subset=["future_score_primary", "present_score_primary"]).copy()

    palette = {
        "Leaders": POLITO_COLORS["navy"],
        "Visionaries": POLITO_COLORS["orange"],
        "Challengers": POLITO_COLORS["blue"],
        "Niche Players": POLITO_COLORS["grey"],
    }
    if not both.empty:
        for quad, grp in both.groupby("quadrant"):
            marker = "*" if grp.get("is_tchibo_specialist", pd.Series(False)).any() else "o"
            ax.scatter(
                grp["future_score_primary"],
                grp["present_score_primary"],
                s=95,
                color=palette.get(quad, POLITO_COLORS["teal"]),
                alpha=0.9,
                marker=marker,
                label=quad,
            )
            for _, r in grp.iterrows():
                tag = " [Upstream]" if bool(r.get("is_tchibo_specialist", False)) else ""
                ax.annotate(
                    f"{str(r['firm'])[:20]}{tag}",
                    (r["future_score_primary"], r["present_score_primary"]),
                    xytext=(5, 4),
                    textcoords="offset points",
                    fontsize=8,
                    fontweight="bold" if quad in ("Leaders", "Visionaries") else "normal",
                )

        tx = mq_stats.get("tau_future_x")
        ty = mq_stats.get("tau_present_y")
        if tx is not None:
            ax.axvline(tx, color=POLITO_COLORS["grey"], ls="--", lw=1.1)
        if ty is not None:
            ax.axhline(ty, color=POLITO_COLORS["grey"], ls="--", lw=1.1)

    ax.set_xlabel("Completeness of Vision · Future Score (Step 4: Econometric + Predictive ML)", fontweight="bold")
    ax.set_ylabel("Ability to Execute · Present Value Score (Step 3: Clarivate 4D)", fontweight="bold")
    ax.set_title("Humanoid Robotics — Strategic Magic Quadrant (Electrolux Mandate)", fontsize=12, fontweight="bold")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, fontsize=8.5, loc="best")
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def plot_subscore_heatmap(mq_df: pd.DataFrame, out_path: Path) -> str:
    """Plot standardized firm sub-dimension profiles preserving Execution, Econometric Vision & ML Vision."""
    cols = [
        "volume",
        "influence",
        "success",
        "globalization",
        "blocking_share",
        "novelty_recomb",
        "originality_top10",
        "hot_subfield_growth",
        "future_score_econometric_primary",
        "future_score_predictive_primary",
    ]
    both = mq_df.dropna(subset=["present_score_primary"]).copy()
    avail = [c for c in cols if c in both.columns and both[c].notna().any()]

    fig, ax = plt.subplots(figsize=(11.2, max(4.8, 0.35 * max(len(both), 5))))
    if not both.empty and avail:
        mat = both.set_index("firm")[avail].astype(float)
        norm_mat = mat.rank(pct=True)
        norm_mat.index = [str(i)[:26] for i in norm_mat.index]
        sns.heatmap(norm_mat, cmap="YlGnBu", annot=True, fmt=".2f", linewidths=0.4, cbar_kws={"label": "Panel Percentile"}, ax=ax)
        ax.set_title("Firm Sub-Dimension Profiles (Execution + Econometric & Predictive Vision)", fontweight="bold")
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 4 Run 04: Future Score synthesis & 2D Magic Quadrant.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="Environment subfolder.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    args = parser.parse_args()

    env = args.env.upper()
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    s4 = pipe_cfg["step4"]
    thresh_mode = str(s4.get("quadrant_threshold_mode", "median"))
    blend_cfg = {str(k): float(v) for k, v in s4.get("consensus_future_blend", {}).items()}

    s3_r2_dir = ensure_step_run_dir(STEP3_DIR, "run_02_present_score", env=env)
    s4_r2_dir = ensure_step_run_dir(STEP4_DIR, "run_02_econometric_future", env=env)
    s4_r3_dir = ensure_step_run_dir(STEP4_DIR, "run_03_predictive_ml", env=env)
    out_dir = ensure_step_run_dir(STEP4_DIR, "run_04_magic_quadrant", env=env)

    pres_path = s3_r2_dir / "clarivate_4d_present_scores.csv"
    ext_path = s3_r2_dir / "present_score_refinements_extras.csv"
    econ_path = s4_r2_dir / "company_econometric_and_rule_future_scorecard.csv"
    pred_path = s4_r3_dir / "company_predictive_future_scorecard.csv"

    if not pres_path.is_file() or not econ_path.is_file():
        raise FileNotFoundError(
            f"Missing upstream Present Score ({pres_path}) or Family A Future Score ({econ_path}). "
            f"Run Step 3 Run 02 and Step 4 Run 02-03 first!"
        )

    pres_df = pd.read_csv(pres_path)
    if ext_path.is_file():
        ext_df = pd.read_csv(ext_path)
        pres_df = pres_df.merge(ext_df, on="firm", how="left")

    econ_df = pd.read_csv(econ_path)
    try:
        pred_df = pd.read_csv(pred_path)
    except (FileNotFoundError, pd.errors.EmptyDataError):
        pred_df = pd.DataFrame()

    fut_synth_df, conc_stats = synthesize_econometric_and_predictive_future(
        econ_df, pred_df, blend_weights=blend_cfg
    )

    mq_df, mq_stats = build_magic_quadrant_table(
        pres_df,
        fut_synth_df,
        present_col="present_score_primary",
        future_col="future_score_primary",
        threshold_mode=thresh_mode,
    )

    # Overlay Step 2 Run 03 "Tchibo Anomaly" upstream component specialists if available
    tch_path = ensure_step_run_dir(STEP2_DIR, "run_03_citations_npl", env=env) / "tchibo_anomaly_upstream_specialists.csv"
    if tch_path.is_file():
        tch_df = pd.read_csv(tch_path)
        tch_firms = set(tch_df["firm"].astype(str)) if "firm" in tch_df.columns else set()
        mq_df["is_tchibo_specialist"] = mq_df["firm"].astype(str).isin(tch_firms)
    else:
        mq_df["is_tchibo_specialist"] = False

    conc_out = out_dir / "future_paradigm_concordance_table.csv"
    mq_out = out_dir / "magic_quadrant_master_table.csv"
    fut_synth_df.to_csv(conc_out, index=False)
    mq_df.to_csv(mq_out, index=False)

    fig4_rel = plot_magic_quadrant(mq_df, mq_stats, out_dir / "fig_04_magic_quadrant_2d.png")
    fig5_rel = plot_subscore_heatmap(mq_df, out_dir / "fig_05_subdimension_profile_heatmap.png")

    q_counts = mq_df["quadrant"].value_counts().to_dict()
    summary_cols = [
        c
        for c in (
            "firm",
            "quadrant",
            "present_score_primary",
            "future_score_econometric_primary",
            "future_score_predictive_primary",
            "future_score_primary",
            "is_tchibo_specialist",
            "blocking_share",
            "quadrilateral_share",
        )
        if c in mq_df.columns
    ]

    write_step_feedback_packet(
        STEP4_DIR,
        out_dir,
        run_id=f"STEP4-RUN04-{env}",
        script="step4_future_scoring/scripts/run_04_future_synthesis_and_magic_quadrant.py",
        env=env,
        parameters={
            "threshold_mode": thresh_mode,
            "consensus_future_blend": blend_cfg,
        },
        metrics={
            **conc_stats,
            **mq_stats,
            "quadrant_counts": q_counts,
        },
        artifacts=[
            str(conc_out.relative_to(PROJECT_ROOT)),
            str(mq_out.relative_to(PROJECT_ROOT)),
            fig4_rel,
            fig5_rel,
        ],
        tables=[
            ("Humanoid Robotics Strategic Magic Quadrant Master Table", mq_df[summary_cols], 35),
        ],
        decision_questions=[
            "Inspect `concordance_spearman_r`: where do Econometric/Rule-Based and Supervised ML Future Scores agree vs. diverge?",
            "Examine `vision_execution_spearman_r`: explain managerially why legacy Challengers lag on Vision while agile Visionaries lead.",
            "Sign off Gate 4 and proceed to Step 5 (`make step5-run01 ENV=PROD`) for Strategic Synthesis & Electrolux AB Mandate.",
        ],
        report_filename=f"run_04_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
