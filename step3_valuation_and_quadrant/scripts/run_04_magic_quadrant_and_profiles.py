"""Step 3 — Run 04: 2D Magic Quadrant & Multi-Dimensional Sub-Score Profiles (`T40`, `Lecture 29`).

Combines:
- **Horizontal $X$-Axis (*Completeness of Vision*)**: Step 3 Run 03 *ex ante* Future Score.
- **Vertical $Y$-Axis (*Ability to Execute*)**: Step 3 Run 02 Clarivate 4D Present Value Score.
- Overlays Step 2's **"Tchibo Anomaly"** upstream component specialists and young robotics startups
  (`Emerging Visionaries (Startup Watchlist)`), tests Pearson $r$ & Spearman $r_s$ correlation between
  Vision and Execution (explicitly required by Lecture 29!), and plots sub-dimension heatmaps.

Outputs (`step3_valuation_and_quadrant/outputs/run_04_magic_quadrant/<env>/`):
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
    ensure_step_run_dir,
    load_pipeline_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.step3.valuation_metrics import build_magic_quadrant_table


def plot_magic_quadrant(mq_df: pd.DataFrame, mq_stats: dict, out_path: Path) -> str:
    """Plot the official Gartner-oriented 2D Magic Quadrant (`Future` on X, `Present` on Y, `Lecture 29`)."""
    fig, ax = plt.subplots(figsize=(9.5, 7.0))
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

    ax.set_xlabel("Completeness of Vision · Future Score (Step 3 Run 03)", fontweight="bold")
    ax.set_ylabel("Ability to Execute · Present Value Score (Step 3 Run 02)", fontweight="bold")
    ax.set_title("Humanoid Robotics — Strategic Magic Quadrant (Electrolux Mandate)", fontsize=12, fontweight="bold")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, fontsize=8.5, loc="best")
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def plot_subscore_heatmap(mq_df: pd.DataFrame, out_path: Path) -> str:
    """Plot standardized firm sub-dimension profiles preserving `(Volume, Influence, Success, Glob, Vision)`."""
    cols = [
        "volume",
        "influence",
        "success",
        "globalization",
        "blocking_share",
        "novelty_recomb",
        "originality_top10",
        "hot_subfield_growth",
    ]
    both = mq_df.dropna(subset=["present_score_primary"]).copy()
    avail = [c for c in cols if c in both.columns and both[c].notna().any()]

    fig, ax = plt.subplots(figsize=(10.5, max(4.8, 0.35 * max(len(both), 5))))
    if not both.empty and avail:
        mat = both.set_index("firm")[avail].astype(float)
        # Percentile-rank each column across the scored panel for visual comparability `[0, 1]`
        norm_mat = mat.rank(pct=True)
        norm_mat.index = [str(i)[:26] for i in norm_mat.index]
        sns.heatmap(norm_mat, cmap="YlGnBu", annot=True, fmt=".2f", linewidths=0.4, cbar_kws={"label": "Panel Percentile"}, ax=ax)
        ax.set_title("Firm Multi-Dimensional Sub-Score Profiles (Preserving Fortresses vs. Pioneers)", fontweight="bold")
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 3 Run 04: 2D Magic Quadrant & sub-score profiles.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="Environment subfolder to read/write.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    args = parser.parse_args()

    env = args.env.upper()
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    thresh_mode = str(pipe_cfg["step3"].get("quadrant_threshold_mode", "median"))

    run02_dir = ensure_step_run_dir(STEP3_DIR, "run_02_present_score", env=env)
    run03_dir = ensure_step_run_dir(STEP3_DIR, "run_03_future_score", env=env)
    out_dir = ensure_step_run_dir(STEP3_DIR, "run_04_magic_quadrant", env=env)

    pres_path = run02_dir / "clarivate_4d_present_scores.csv"
    ext_path = run02_dir / "present_score_refinements_extras.csv"
    fut_path = run03_dir / "company_future_scorecard.csv"

    if not pres_path.exists() or not fut_path.exists():
        raise FileNotFoundError(
            f"Missing {pres_path} or {fut_path}. Run `make step3-run02 ENV={env}` and `make step3-run03 ENV={env}` first."
        )

    pres_df = pd.read_csv(pres_path)
    if ext_path.exists():
        ext_df = pd.read_csv(ext_path)
        pres_df = pres_df.merge(ext_df, on="firm", how="left")
    fut_df = pd.read_csv(fut_path)

    mq_df, mq_stats = build_magic_quadrant_table(
        pres_df,
        fut_df,
        present_col="present_score_primary",
        future_col="future_score_primary",
        threshold_mode=thresh_mode,
    )

    # Overlay Step 2 "Tchibo Anomaly" specialist flags if Step 2 Run 03 was executed!
    tch_path = ensure_step_run_dir(STEP2_DIR, "run_03_citations_npl", env=env) / "tchibo_anomaly_upstream_specialists.csv"
    if tch_path.exists():
        tch_df = pd.read_csv(tch_path)
        tch_set = set(tch_df["firm"].astype(str)) if "firm" in tch_df.columns else set()
        mq_df["is_tchibo_specialist"] = mq_df["firm"].astype(str).isin(tch_set)
    else:
        mq_df["is_tchibo_specialist"] = False

    mq_out = out_dir / "magic_quadrant_master_table.csv"
    mq_df.to_csv(mq_out, index=False)

    fig4_rel = plot_magic_quadrant(mq_df, mq_stats, out_dir / "fig_04_magic_quadrant_2d.png")
    fig5_rel = plot_subscore_heatmap(mq_df, out_dir / "fig_05_subdimension_profile_heatmap.png")

    quad_summary = mq_df["quadrant"].value_counts().reset_index()
    quad_summary.columns = ["quadrant", "firms"]

    display_cols = [
        c
        for c in [
            "firm",
            "quadrant",
            "present_score_primary",
            "future_score_primary",
            "blocking_share",
            "hot_subfield_growth",
            "is_tchibo_specialist",
        ]
        if c in mq_df.columns
    ]

    write_step_feedback_packet(
        STEP3_DIR,
        out_dir,
        run_id=f"STEP3-RUN04-{env}",
        script="step3_valuation_and_quadrant/scripts/run_04_magic_quadrant_and_profiles.py",
        env=env,
        parameters={"threshold_mode": thresh_mode},
        metrics={
            **mq_stats,
            "total_firms_mapped": len(mq_df),
            "visionaries_and_emerging_startups": int(
                mq_df["quadrant"].isin(["Visionaries", "Emerging Visionaries (Startup Watchlist)"]).sum()
            ),
        },
        artifacts=[
            str(mq_out.relative_to(PROJECT_ROOT)),
            fig4_rel,
            fig5_rel,
        ],
        tables=[
            ("Magic Quadrant Distribution", quad_summary, 10),
            ("Magic Quadrant Master Leaderboard & Sub-Scores", mq_df[display_cols], 30),
        ],
        decision_questions=[
            "Examine `vision_execution_spearman_r`: explain in managerial terms why Present and Future Scores correlate or diverge (`Lecture 29` deck rule).",
            "Review `Visionaries` and `Emerging Visionaries (Startup Watchlist)` alongside `is_tchibo_specialist` firms for Electrolux H1/H2 targeting.",
            "Sign off Gate 3 in `PROGRESS_BOARD.md` and proceed to Step 4 (`make step4-run01 ENV=PROD`).",
        ],
        report_filename=f"run_04_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
