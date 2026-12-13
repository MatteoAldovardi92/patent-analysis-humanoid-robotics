"""Step 4 — Run 02: Family A — Econometric Models & Rule-Based Future Scorecard (`Lecture 29 Part IV`).

Implements the Econometric & Rule-Based Future Scoring paradigm:
1. **Econometric Validation on Mature Historical Cohorts (`econometric_mature_window`)**:
   - **OLS + White HC1 Robust SEs (with Priority-Year Fixed Effects)** on $\\log(1 + \\text{fwd5\\_norm})$.
   - **Binomial Logit (IRLS)** on Top-20% 5-year citation breakthroughs (`Odds Ratios`, `Average Marginal
     Effects`, `McFadden Pseudo-R2`), empirically testing which $t_0$ *ex ante* indicators predict future impact!
2. **Tailored Rule-Based & Econometrically-Weighted Company Future Scorecard (`future_window`)**:
   - Scores recent filings (`2020-2025` vs. `2015-2019`) with **zero statistical training leakage** across
     `novelty_recomb` (`NR`), `originality_top10`, `science_closeness`, `hot_subfield_growth`, and inverted
     Search Report `X/Y` + `Claim 1` breadth (`claim1_breadth_and_legal`).
   - Compares **Expert Domain Weights** (`mean` & `rrf`) against **Econometrically Estimated Weights** (`Spearman r_s`)
     and exports a dedicated **Boutique Startup Visionary Watchlist** (`2 <= recent_families < min_recent_families`).

Outputs (`step4_future_scoring/outputs/run_02_econometric_future/<env>/`):
    - econometric_t0_impact_regressions.csv
    - company_econometric_and_rule_future_scorecard.csv
    - boutique_startup_future_watchlist.csv
    - fig_02_econometric_effects_and_rule_scorecard.png
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_PIPELINE_CONFIG,
    POLITO_COLORS,
    STEP4_DIR,
    ensure_step_run_dir,
    load_pipeline_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.step4.future_scoring import (
    compute_company_future_scorecard,
    fit_econometric_ex_ante_models,
)

ECONOMETRIC_REGRESSORS = [
    "novel_recomb",
    "originality",
    "n_npl_cites",
    "early_family_size_t0",
    "n_inventors",
    "n_cpc4",
    "no_xy_vulnerability",
    "claim_1_breadth_inv",
    "semantic_novelty_t0",
]


def _short_firm_label(name: str, max_len: int = 24) -> str:
    """Shorten long firm names cleanly at word boundaries."""
    s = str(name).strip()
    if len(s) <= max_len:
        return s
    words = s.split()
    out: list[str] = []
    for w in words:
        if out and len(" ".join(out + [w])) > max_len:
            break
        out.append(w)
    return (" ".join(out) if out else s[:max_len]).rstrip(" /-,")


def plot_econometrics_and_scorecard(coef_df: pd.DataFrame, future_df: pd.DataFrame, out_path: Path) -> str:
    """Plot 1-SD Econometric Coefficient Forest Plot (`HC1` 95% CI) & Top-20 Company Future Scorecard."""
    fig, axes = plt.subplots(1, 2, figsize=(14.4, 5.8))

    if not coef_df.empty:
        sub_c = coef_df.iloc[::-1].reset_index(drop=True)
        y = np.arange(len(sub_c))
        ci95 = 1.96 * sub_c["ols_hc1_se"]
        axes[0].errorbar(
            sub_c["ols_beta_1sd"],
            y,
            xerr=ci95,
            fmt="o",
            color=POLITO_COLORS["navy"],
            ecolor=POLITO_COLORS["blue"],
            elinewidth=1.8,
            capsize=3,
            label="OLS 1-SD Effect on log(1 + fwd5_norm) +/- 95% HC1 CI",
        )
        axes[0].axvline(0.0, color=POLITO_COLORS["orange"], ls="--", lw=1.2)
        axes[0].set_yticks(y)
        axes[0].set_yticklabels(sub_c["ex_ante_feature"], fontsize=8.5)
        axes[0].set_xlabel("Standardized Marginal Effect (Priority-Year FE Controlled)")
        axes[0].set_title("Econometric Validation of t0 Ex-Ante Signals", fontweight="bold")
        axes[0].grid(axis="x", alpha=0.25)

    if not future_df.empty:
        top20 = future_df.head(20).iloc[::-1]
        y2 = np.arange(len(top20))
        h = 0.38
        axes[1].barh(
            y2 + h / 2,
            top20["future_score_econometric_primary"],
            height=h,
            color=POLITO_COLORS["teal"],
            label="Rule-Based Primary (RRF)",
        )
        axes[1].barh(
            y2 - h / 2,
            top20["future_econometric_rrf"],
            height=h,
            color=POLITO_COLORS["orange"],
            label="Econometric-Weighted (RRF)",
        )
        axes[1].set_yticks(y2)
        axes[1].set_yticklabels([_short_firm_label(f, 24) for f in top20["firm"]], fontsize=8.2)
        axes[1].set_ylim(-0.7, len(top20) + 1.1)
        axes[1].set_xlabel("Family A Future Score (Completeness of Vision)")
        axes[1].set_title("Top 20 Firms: Rule-Based vs. Econometric Weights", fontweight="bold")
        axes[1].legend(frameon=False, fontsize=8.0, loc="upper right", ncol=2)
        axes[1].grid(axis="x", alpha=0.25)

    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 4 Run 02: Econometric & Rule-Based Future Scoring.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="Environment subfolder.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--from-cache", action="store_true", help="Compatibility flag (operates offline from Run 01 feature store).")
    args = parser.parse_args()

    env = args.env.upper()
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    s3, s4 = pipe_cfg["step3"], pipe_cfg["step4"]

    fut_win = tuple(int(x) for x in s4["future_window"])
    pri_win = tuple(int(x) for x in s4["future_prior_window"])
    econ_win = tuple(int(x) for x in s4.get("econometric_mature_window", [2005, 2019]))
    min_rec = 1 if env == "TEST" else int(s4.get("min_recent_families", 5))
    fut_weights = {str(k): float(v) for k, v in s4["future_weights"].items()}
    prim_method = str(s3.get("primary_aggregation_method", "rrf"))
    top_q = float(s4.get("predictive_ml", {}).get("target_top_quantile", 0.80))

    r1_dir = ensure_step_run_dir(STEP4_DIR, "run_01_ex_ante_features", env=env)
    ex_ante_path = r1_dir / "ex_ante_patent_features_t0.csv"
    targets_path = r1_dir / "historical_ex_post_targets.csv"
    owners_path = r1_dir / "company_owners_harmonized.csv"
    sub_path = r1_dir / "hot_subfield_acceleration_table.csv"

    if not ex_ante_path.is_file() or not owners_path.is_file():
        raise FileNotFoundError(
            f"Missing Step 4 Run 01 feature store at {r1_dir}. Execute `make step4-run01 ENV={env}` first."
        )

    ex_ante_df = pd.read_csv(ex_ante_path)
    targets_df = pd.read_csv(targets_path) if targets_path.is_file() else pd.DataFrame()
    fam_firm_df = pd.read_csv(owners_path)
    sub_df = pd.read_csv(sub_path) if sub_path.is_file() else pd.DataFrame()

    out_dir = ensure_step_run_dir(STEP4_DIR, "run_02_econometric_future", env=env)

    # 1. Econometric Models on Mature Window (`econometric_mature_window`)
    avail_reg = [c for c in ECONOMETRIC_REGRESSORS if c in ex_ante_df.columns and ex_ante_df[c].notna().sum() >= 5]
    if not targets_df.empty and avail_reg:
        mature_df = ex_ante_df[ex_ante_df["priority_year"].between(econ_win[0], econ_win[1])].merge(
            targets_df[["docdb_family_id", "fwd5_norm"]], on="docdb_family_id", how="inner"
        )
        coef_df, fit_stats, econ_w = fit_econometric_ex_ante_models(
            mature_df, avail_reg, citation_col="fwd5_norm", top_quantile=top_q
        )
    else:
        coef_df, fit_stats, econ_w = pd.DataFrame(), {"status": "no_targets"}, {}

    # 2. Identify Hot CPC4 Subfields & Compute Company Future Scorecard (`future_window`)
    if not sub_df.empty:
        med_f = max(int(sub_df["families_future_window"].median()), 2)
        hot_cpc4 = sub_df[sub_df["families_future_window"] >= med_f].head(3)["cpc4"].astype(str).tolist()
        if not hot_cpc4:
            hot_cpc4 = sub_df.head(2)["cpc4"].astype(str).tolist()
    else:
        hot_cpc4 = ["B25J"]

    future_df, boutique_df = compute_company_future_scorecard(
        ex_ante_df,
        fam_firm_df,
        future_window=fut_win,
        prior_window=pri_win,
        hot_subfields=hot_cpc4,
        future_weights=fut_weights,
        econometric_feature_weights=econ_w or None,
        min_recent_families=min_rec,
        method=prim_method,
    )

    rho_er, _ = (
        stats.spearmanr(future_df["future_score_econometric_primary"], future_df["future_econometric_rrf"])
        if len(future_df) >= 3
        else (np.nan, np.nan)
    )

    coef_out = out_dir / "econometric_t0_impact_regressions.csv"
    fut_out = out_dir / "company_econometric_and_rule_future_scorecard.csv"
    bout_out = out_dir / "boutique_startup_future_watchlist.csv"

    coef_df.to_csv(coef_out, index=False)
    future_df.to_csv(fut_out, index=False)
    boutique_df.to_csv(bout_out, index=False)

    fig2_rel = plot_econometrics_and_scorecard(
        coef_df, future_df, out_dir / "fig_02_econometric_effects_and_rule_scorecard.png"
    )

    write_step_feedback_packet(
        STEP4_DIR,
        out_dir,
        run_id=f"STEP4-RUN02-{env}",
        script="step4_future_scoring/scripts/run_02_econometric_and_rule_based_future.py",
        env=env,
        parameters={
            "econometric_mature_window": list(econ_win),
            "future_window": list(fut_win),
            "prior_window": list(pri_win),
            "min_recent_families": min_rec,
            "hot_cpc4_subfields": hot_cpc4,
        },
        metrics={
            **fit_stats,
            "firms_scored_family_a": len(future_df),
            "boutique_startups_watchlist": len(boutique_df),
            "expert_vs_econometric_weights_spearman_r": round(float(rho_er), 4) if pd.notna(rho_er) else None,
        },
        artifacts=[
            str(coef_out.relative_to(PROJECT_ROOT)),
            str(fut_out.relative_to(PROJECT_ROOT)),
            str(bout_out.relative_to(PROJECT_ROOT)),
            fig2_rel,
        ],
        tables=[
            ("Econometric Validation: OLS (HC1 + Year FE) & Logit Breakthrough Elasticities", coef_df, 15),
            ("Family A Company Future Scorecard (Rule-Based vs. Econometric Weights, Top 25)", future_df.head(25), 25),
            ("Boutique Startup Watchlist (`2..min_recent-1` Recent Families)", boutique_df.head(15), 15),
        ],
        decision_questions=[
            "Check which $t_0$ predictors carry statistically significant positive elasticities in `econometric_t0_impact_regressions.csv`.",
            "Compare Expert Theory Weights vs. Econometric Weights (`expert_vs_econometric_weights_spearman_r`).",
            "Proceed to Step 4 Run 03 (`make step4-run03 ENV=PROD`) for Family B: Supervised Predictive ML & Nascent-Sector Transfer.",
        ],
        report_filename=f"run_02_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
