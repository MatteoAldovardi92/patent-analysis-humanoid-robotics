"""Step 1 — Run 01: Temporal Dynamics, Truncation Calibration & Global PATSTAT Baseline (`T02`, `T10`).

Computes side-by-side DOCDB family (`MIN(earliest_filing_year)`) and application (`appln_filing_year`)
annual series, benchmarks cumulative % growth and CAGR against ALL PATSTAT `PI` inventions over
complete years (`<= LAST_COMPLETE_YEAR`), builds the `scope_profile` benchmark table (PCT share with
`appln_kind LIKE 'W%'`, mature grant rate, mean family size), and audits forward-citation skewness.

Outputs (`step1_macro_landscape/outputs/run_01_temporal_baseline/<env>/`):
    - annual_volume_and_growth.csv
    - growth_summary_vs_patstat.csv
    - scope_profile_comparison.csv
    - family_citation_skewness_by_year.csv
    - fig_01_volume_and_pct_dual.png
    - fig_02_cumulative_growth_vs_patstat.png
    - feedback_packet.md & run_manifest.json

Usage:
    python3 step1_macro_landscape/scripts/run_01_temporal_dynamics_and_baseline.py --env TEST
    python3 step1_macro_landscape/scripts/run_01_temporal_dynamics_and_baseline.py --env PROD
    python3 step1_macro_landscape/scripts/run_01_temporal_dynamics_and_baseline.py --env PROD --from-cache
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
    DEFAULT_SECTOR_CONFIG,
    POLITO_COLORS,
    STEP1_DIR,
    ensure_step_run_dir,
    load_pipeline_config,
    load_sector_config,
    save_matplotlib_figure,
    shade_truncated_window,
    write_step_feedback_packet,
)
from src.common.tip_helpers import connect_patstat, resolve_sector_cohort
from src.step1.macro_metrics import (
    build_patstat_scopes,
    compute_growth_vs_baseline,
    fetch_scope_annual_and_profile,
)


def plot_dual_volume(annual_df: pd.DataFrame, last_complete: int, year_max: int, out_path: Path) -> str:
    """Plot side-by-side Family vs. Application annual volume (`all` vs. `via PCT`) with truncation shading."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharex=True)
    for ax, (level, title) in zip(
        axes,
        [("family", "Inventions (DOCDB Families by Priority Year)"), ("application", "Filings (Applications by Filing Year)")],
    ):
        sub = annual_df[(annual_df["scope"] == "Humanoid robotics") & (annual_df["level"] == level)].sort_values("year")
        shade_truncated_window(ax, last_complete, year_max)
        if not sub.empty:
            ax.plot(sub["year"], sub["n"], color=POLITO_COLORS["navy"], lw=2.2, marker="o", ms=3.5, label="Total units")
            ax.plot(sub["year"], sub["n_pct"], color=POLITO_COLORS["orange"], lw=1.8, ls="--", label="Via PCT (WO)")
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Year")
        ax.set_ylabel("Count")
        ax.grid(alpha=0.25)
        ax.legend(frameon=False, fontsize=8.5)
    fig.suptitle("Humanoid Robotics — Dual-Unit Annual Patenting Volume", fontsize=12, fontweight="bold", y=1.02)
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def plot_cumulative_growth(enriched_df: pd.DataFrame, last_complete: int, out_path: Path) -> str:
    """Plot cumulative % growth over complete years: Humanoid Robotics vs. All PATSTAT Patents."""
    from matplotlib.ticker import MaxNLocator

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharex=True)
    for ax, (level, title) in zip(
        axes,
        [("family", "Family Level (Complete Priority Years)"), ("application", "Application Level (Complete Filing Years)")],
    ):
        sub = enriched_df[(enriched_df["level"] == level) & (enriched_df["year"] <= last_complete)].sort_values("year")
        for scope, label, color, ls in [
            ("Humanoid robotics", "Humanoid robotics", POLITO_COLORS["orange"], "-"),
            ("all patents", "All PATSTAT patents", POLITO_COLORS["navy"], "--"),
        ]:
            s_df = sub[sub["scope"] == scope]
            if not s_df.empty:
                ax.plot(s_df["year"], s_df["cum_growth_pct"], color=color, ls=ls, lw=2.2, label=label)
        ax.axhline(0, color=POLITO_COLORS["grey"], lw=0.8)
        if not sub.empty:
            y0, y1 = int(sub["year"].min()), int(sub["year"].max())
            ticks = sorted(set(list(range(y0, y1 + 1, 5)) + [y1]))
            ax.set_xticks(ticks)
        else:
            ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Year")
        ax.set_ylabel("Cumulative Growth Since Start (%)")
        ax.grid(alpha=0.25)
        ax.legend(frameon=False, fontsize=8.5)
    fig.suptitle("Sector Cumulative Growth (%) vs. Global PATSTAT Baseline (Patents of Invention)", fontsize=12, fontweight="bold", y=1.02)
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 1 Run 01: Temporal dynamics & PATSTAT baseline.")
    parser.add_argument("--env", default="TEST", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute growth & plots from cached raw CSVs without TIP.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    s1 = pipe_cfg["step1"]

    year_min = int(s1["year_min"])
    year_max = int(s1["year_max"])
    last_complete = int(s1.get("last_complete_year", year_max - int(s1.get("truncated_years", 3))))
    lag_win = tuple(int(x) for x in s1.get("lagged_grant_window", [2010, 2017]))
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP1_DIR, "run_01_temporal_baseline", env=env)
    ann_raw_path = out_dir / "raw_scope_annual_counts.csv"
    prof_path = out_dir / "scope_profile_comparison.csv"
    cit_path = out_dir / "family_citation_skewness_by_year.csv"

    cohort_source = "cached_csv"
    if args.from_cache and ann_raw_path.exists() and prof_path.exists():
        raw_annual_df = pd.read_csv(ann_raw_path)
        profile_df = pd.read_csv(prof_path)
        cit_df = pd.read_csv(cit_path) if cit_path.exists() else pd.DataFrame()
    else:
        print(f"[Step 1 Run 01] Connecting to PATSTAT ({env}) ...")
        patstat, db = connect_patstat(env=env)
        cohort_df, cohort_source = resolve_sector_cohort(
            patstat, db, sec_cfg, env=env, master_csv=args.master_csv
        )
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()
        print(f"Loaded {len(fam_ids):,} Step 0 cohort families from {cohort_source}.")

        scopes = build_patstat_scopes(
            db, fam_ids, year_min=year_min, year_max=year_max, strict_pi=strict_pi
        )
        raw_annual_df, profile_df, cit_df = fetch_scope_annual_and_profile(
            patstat,
            db,
            scopes,
            last_complete_year=last_complete,
            lagged_grant_window=(lag_win[0], lag_win[1]),
        )
        raw_annual_df.to_csv(ann_raw_path, index=False)
        profile_df.to_csv(prof_path, index=False)
        cit_df.to_csv(cit_path, index=False)

    enriched_df, growth_summary_df = compute_growth_vs_baseline(
        raw_annual_df,
        year_min=year_min,
        last_complete_year=last_complete,
    )
    ann_out = out_dir / "annual_volume_and_growth.csv"
    growth_out = out_dir / "growth_summary_vs_patstat.csv"
    enriched_df.to_csv(ann_out, index=False)
    growth_summary_df.to_csv(growth_out, index=False)

    fig1_rel = plot_dual_volume(enriched_df, last_complete, year_max, out_dir / "fig_01_volume_and_pct_dual.png")
    fig2_rel = plot_cumulative_growth(enriched_df, last_complete, out_dir / "fig_02_cumulative_growth_vs_patstat.png")

    sec_fam_row = growth_summary_df[
        (growth_summary_df["scope"] == "Humanoid robotics") & (growth_summary_df["level"] == "family")
    ]
    pat_fam_row = growth_summary_df[
        (growth_summary_df["scope"] == "all patents") & (growth_summary_df["level"] == "family")
    ]

    metrics = {
        "cohort_source": cohort_source,
        "complete_window": f"{year_min}-{last_complete}",
        "sector_families_complete": int(sec_fam_row["total_complete_window"].iloc[0]) if not sec_fam_row.empty else 0,
        "sector_family_cum_growth_pct": float(sec_fam_row["cum_growth_pct"].iloc[0]) if not sec_fam_row.empty else None,
        "patstat_family_cum_growth_pct": float(pat_fam_row["cum_growth_pct"].iloc[0]) if not pat_fam_row.empty else None,
        "sector_family_cagr_pct": float(sec_fam_row["cagr_pct"].iloc[0]) if not sec_fam_row.empty else None,
        "sector_pct_route_share_pct": float(sec_fam_row["pct_route_share_pct"].iloc[0]) if not sec_fam_row.empty else None,
    }

    artifacts = [
        str(ann_out.relative_to(PROJECT_ROOT)),
        str(growth_out.relative_to(PROJECT_ROOT)),
        str(prof_path.relative_to(PROJECT_ROOT)),
        str(cit_path.relative_to(PROJECT_ROOT)),
        fig1_rel,
        fig2_rel,
    ]
    tables = [
        ("Growth Summary vs. Global PATSTAT Baseline (Complete Window)", growth_summary_df, 10),
        ("Step 1 Scope Profile Benchmark (`T02 [cell 20]`)", profile_df, 10),
        ("Family Forward-Citation Skewness by Priority Year (`T10 [cell 28]`)", cit_df.tail(15), 15),
    ]
    write_step_feedback_packet(
        STEP1_DIR,
        out_dir,
        run_id=f"STEP1-RUN01-{env}",
        script="step1_macro_landscape/scripts/run_01_temporal_dynamics_and_baseline.py",
        env=env,
        parameters={
            "year_min": year_min,
            "year_max": year_max,
            "last_complete_year": last_complete,
            "lagged_grant_window": list(lag_win),
            "strict_pi": strict_pi,
        },
        metrics=metrics,
        artifacts=artifacts,
        tables=tables,
        decision_questions=[
            f"Verify empirical publication drop-off and confirm `last_complete_year: {last_complete}` in `config/pipeline_config.yaml`.",
            "Compare Humanoid Robotics cumulative growth & PCT share against global PATSTAT (`ipr_type='PI'`).",
            "Proceed to Step 1 Run 02 (`make step1-run02 ENV=PROD`) for Technology Mix, SRTA & Innovation Maturity Matrix.",
        ],
        report_filename=f"run_01_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
