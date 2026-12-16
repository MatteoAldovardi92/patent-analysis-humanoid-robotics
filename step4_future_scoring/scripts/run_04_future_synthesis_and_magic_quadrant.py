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


def _short_mq_label(name: str, max_len: int = 20) -> str:
    """Shorten firm names cleanly for Magic Quadrant labels."""
    aliases = {
        "HANGZHOU YUSHU TECHNOLOGY": "UNITREE (YUSHU)",
        "BEIJING ZHONGLIAN GUOCHENG TECHNOLOGY": "BEIJING ZHONGLIAN",
        "CHENGDU VONXAN AUTOMATION SCIENCE TECHNOLOGY": "CHENGDU VONXAN",
        "UNION BROTHER MACHINERY": "UNION BROTHER",
        "TENCENT TECHNOLOGY SHENZHEN": "TENCENT",
        "SHENZHEN YOUBIYE SCIENCE AND TECHNOLOGY": "SHENZHEN YOUBIYE",
        "BEIJING RENXING ROBOT INNOVATION CENTER": "BEIJING RENXING",
        "NANJING TIANCHUANG INTELLIGENT TECHNOLOGY": "NANJING TIANCHUANG",
    }
    s = str(name).strip()
    if s in aliases:
        return aliases[s]
    if len(s) <= max_len:
        return s
    words = s.split()
    out: list[str] = []
    for w in words:
        if out and len(" ".join(out + [w])) > max_len:
            break
        out.append(w)
    return (" ".join(out) if out else s[:max_len]).rstrip(" /-,")


def plot_magic_quadrant(mq_df: pd.DataFrame, mq_stats: dict, out_path: Path) -> str:
    """Plot the 2D Magic Quadrant with Legacy-Only (Left Rail) & Emerging Visionaries (Bottom Rail)."""
    from matplotlib.gridspec import GridSpec

    both = mq_df.dropna(subset=["future_score_primary", "present_score_primary"]).copy()
    legacy_only = mq_df[mq_df["present_score_primary"].notna() & mq_df["future_score_primary"].isna()].copy()
    future_only = (
        mq_df[mq_df["future_score_primary"].notna() & mq_df["present_score_primary"].isna()]
        .sort_values("future_score_primary", ascending=False)
        .head(10)
        .copy()
    )

    tx = mq_stats.get("tau_future_x")
    ty = mq_stats.get("tau_present_y")

    # Shared axis bounds spanning both dual-axis firms and marginal rails
    all_x = pd.concat([both["future_score_primary"], future_only["future_score_primary"]]).dropna()
    all_y = pd.concat([both["present_score_primary"], legacy_only["present_score_primary"]]).dropna()
    xmin = float(all_x.min()) - 2.2 if not all_x.empty else 70.0
    xmax = float(all_x.max()) + 2.6 if not all_x.empty else 96.0
    ymin = float(all_y.min()) - 4.0 if not all_y.empty else 52.0
    ymax = float(all_y.max()) + 4.5 if not all_y.empty else 91.0

    fig = plt.figure(figsize=(13.6, 8.8))
    gs = GridSpec(2, 2, width_ratios=[1.30, 4.0], height_ratios=[3.1, 2.05], wspace=0.08, hspace=0.12)
    ax_left = fig.add_subplot(gs[0, 0])
    ax_main = fig.add_subplot(gs[0, 1], sharey=ax_left)
    ax_corner = fig.add_subplot(gs[1, 0])
    ax_bot = fig.add_subplot(gs[1, 1], sharex=ax_main)

    palette = {
        "Leaders": POLITO_COLORS["navy"],
        "Visionaries": POLITO_COLORS["orange"],
        "Challengers": POLITO_COLORS["blue"],
        "Niche Players": POLITO_COLORS["grey"],
    }

    # --- Top-Right: Main 2D Quadrant (Dual-Axis Firms) ---
    if not both.empty:
        for quad, grp in both.groupby("quadrant"):
            marker = "*" if grp.get("is_tchibo_specialist", pd.Series(False)).any() else "o"
            ax_main.scatter(
                grp["future_score_primary"],
                grp["present_score_primary"],
                s=130,
                color=palette.get(quad, POLITO_COLORS["teal"]),
                edgecolors="white",
                linewidths=1.0,
                alpha=0.95,
                marker=marker,
                label=quad,
                zorder=4,
            )
            for _, r in grp.iterrows():
                tag = " [Upstream]" if bool(r.get("is_tchibo_specialist", False)) else ""
                x_v, y_v = float(r["future_score_primary"]), float(r["present_score_primary"])
                dx, ha = (-8, "right") if x_v > xmin + 0.72 * (xmax - xmin) else (8, "left")
                dy, va = (-8, "top") if y_v > ymin + 0.75 * (ymax - ymin) else (6, "bottom")
                ax_main.annotate(
                    f"{_short_mq_label(str(r['firm']), 22)}{tag}",
                    (x_v, y_v),
                    xytext=(dx, dy),
                    textcoords="offset points",
                    ha=ha,
                    va=va,
                    fontsize=8.8,
                    fontweight="bold",
                )

    if tx is not None:
        ax_main.axvline(tx, color=POLITO_COLORS["grey"], ls="--", lw=1.15, zorder=2)
        ax_bot.axvline(tx, color=POLITO_COLORS["grey"], ls="--", lw=1.15, zorder=2)
    if ty is not None:
        ax_main.axhline(ty, color=POLITO_COLORS["grey"], ls="--", lw=1.15, zorder=2)
        ax_left.axhline(ty, color=POLITO_COLORS["grey"], ls="--", lw=1.15, zorder=2)

    # Quadrant corner watermarks
    n_leaders = int((both["quadrant"] == "Leaders").sum()) if not both.empty else 0
    ax_main.text(0.02, 0.97, "CHALLENGERS\n(Strong Legacy Execution)", transform=ax_main.transAxes, ha="left", va="top", fontsize=8.5, color=POLITO_COLORS["blue"], alpha=0.75, fontweight="bold")
    ax_main.text(0.98, 0.97, f"LEADERS\n({n_leaders} of {len(both)} Dual-Axis-Eligible\nFirms Are Leaders)", transform=ax_main.transAxes, ha="right", va="top", fontsize=8.5, color=POLITO_COLORS["navy"], alpha=0.75, fontweight="bold")
    ax_main.text(0.02, 0.03, "NICHE PLAYERS", transform=ax_main.transAxes, ha="left", va="bottom", fontsize=8.5, color=POLITO_COLORS["grey"], alpha=0.8, fontweight="bold")
    ax_main.text(0.98, 0.03, "VISIONARIES\n(High Future Momentum)", transform=ax_main.transAxes, ha="right", va="bottom", fontsize=8.5, color=POLITO_COLORS["orange"], alpha=0.8, fontweight="bold")

    ax_main.set_xlim(xmin, xmax)
    ax_main.set_ylim(ymin, ymax)
    ax_main.tick_params(labelleft=False, labelbottom=False)
    ax_main.grid(alpha=0.22)
    ax_main.set_title("Dual-Axis Strategic Magic Quadrant (Both Present & Future Scored)", fontsize=10.5, fontweight="bold")

    # --- Top-Left Rail: Legacy-Only Challengers (Present Score Only) ---
    if not legacy_only.empty:
        leg = legacy_only.sort_values("present_score_primary", ascending=False).reset_index(drop=True)
        ax_left.scatter([0.14] * len(leg), leg["present_score_primary"], s=85, color=POLITO_COLORS["blue"], marker="s", alpha=0.85, zorder=4)
        # Prevent vertical label overlap & clear horizontal tau_present_y line
        prev_y = None
        for _, r in leg.iterrows():
            yv = float(r["present_score_primary"])
            y_txt = yv + 1.0 if (ty is not None and abs(yv - ty) < 1.0) else yv
            if prev_y is not None and abs(prev_y - y_txt) < 2.4:
                y_txt = prev_y - 2.5
            prev_y = y_txt
            ax_left.annotate(
                f"{_short_mq_label(str(r['firm']), 14)} ({yv:.1f})",
                xy=(0.14, yv),
                xytext=(0.24, y_txt),
                fontsize=7.6,
                va="center",
                ha="left",
                arrowprops={"arrowstyle": "-", "color": POLITO_COLORS["grey"], "lw": 0.6} if abs(y_txt - yv) > 0.4 else None,
            )
    ax_left.set_xlim(0.0, 1.05)
    ax_left.set_xticks([])
    ax_left.set_ylabel("Ability to Execute · Present Value Score (Step 3: Clarivate 4D)", fontweight="bold")
    ax_left.set_title("Legacy-Only\n(2010–2018)", fontsize=9.5, fontweight="bold")
    ax_left.grid(axis="y", alpha=0.22)

    # --- Bottom-Right Rail: Top 10 Emerging Visionaries (5 clean lanes, 2 firms/lane -> zero overlap) ---
    if not future_only.empty:
        fut = future_only.sort_values("future_score_primary", ascending=True).reset_index(drop=True)
        n_f = len(fut)
        n_lanes = 5
        lanes = [0.12 + 0.76 * k / (n_lanes - 1) for k in range(n_lanes)]
        # Pair left-half (0..4) with right-half (5..9) across the 5 lanes so horizontal gap is maximized
        y_pos = [float(lanes[i % n_lanes]) for i in range(n_f)]
        ax_bot.scatter(fut["future_score_primary"], y_pos, s=85, color=POLITO_COLORS["teal"], marker="^", alpha=0.9, zorder=4)
        x_span = max(xmax - xmin, 1.0)
        for i, (_, r) in enumerate(fut.iterrows()):
            xv = float(r["future_score_primary"])
            yv = y_pos[i]
            # Keep every label strictly inside [xmin, xmax]: flip near-left markers to the RIGHT and near-right markers to the LEFT
            if i < n_lanes:
                dx, ha = (7, "left") if (xv - xmin) < 0.28 * x_span else (-7, "right")
            elif (xmax - xv) < 0.25 * x_span:
                dx, ha = (-7, "right")
            else:
                dx, ha = (7, "left")
            ax_bot.annotate(
                f"{_short_mq_label(str(r['firm']), 17)} ({xv:.1f})",
                (xv, yv),
                xytext=(dx, 0),
                textcoords="offset points",
                va="center",
                ha=ha,
                fontsize=7.8,
                fontweight="bold" if str(r["firm"]) in {"WANDERCRAFT", "FIGURE AI", "APPTRONIK", "ABB SCHWEIZ"} else "normal",
            )
    ax_bot.set_ylim(0.0, 1.0)
    ax_bot.set_yticks([])
    ax_bot.set_xlabel("Completeness of Vision · Consensus Future Score (Step 4: Econometric + Predictive ML)", fontweight="bold")
    ax_bot.set_ylabel("Top 10 Emerging\nVisionaries\n(2020–2025)", fontsize=8.3, fontweight="bold")
    ax_bot.grid(axis="x", alpha=0.22)

    # --- Bottom-Left Corner: Legend & Panel Summary ---
    ax_corner.axis("off")
    n_emg = int((mq_df["quadrant"] == "Emerging Visionaries (Startup Watchlist)").sum()) if "quadrant" in mq_df.columns else 0
    n_early = int((mq_df["quadrant"] == "Early Entrants (Watchlist)").sum()) if "quadrant" in mq_df.columns else 0
    summary_lines = [
        "Panel Breakdown",
        f"• Dual-Axis Firms: {len(both)}",
        f"• Legacy-Only: {len(legacy_only)}",
        f"• Emerging Visionaries: {n_emg}",
        f"• Early Entrants: {n_early}",
        "",
        "Markers:",
        "● Dual-Axis (Present & Future)",
        "■ Legacy-Only (Step 3)",
        "▲ Emerging Visionary (Step 4)",
    ]
    ax_corner.text(0.04, 0.94, "\n".join(summary_lines), transform=ax_corner.transAxes, va="top", ha="left", fontsize=7.8, color="#263238", linespacing=1.38)

    fig.suptitle("Humanoid Robotics — Strategic Magic Quadrant & Generational Discontinuity (Electrolux Mandate)", fontsize=12.5, fontweight="bold", y=0.98)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.91, bottom=0.07)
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
