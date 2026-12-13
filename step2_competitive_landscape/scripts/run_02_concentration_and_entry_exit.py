"""Step 2 — Run 02: Concentration Suite, Entry/Exit Dynamics & Subfield Growth (`T11`).

Implements:
1. All 6 Liston-Heyes & Pilkington (2004) inventive concentration measures (`CR4`, `CR8`, `HH`,
   `1/HH`, `CV`, Lorenz & Gini, Lotka `L` + p-value) across corporate firms (`type == "firm"`)
   and all applicants, plus `WINDOW`-year rolling consolidation curves (`T11 [cell 43-44]`).
2. Country-level 6-metric rankings, pairwise Kendall's $\\tau_b$ rank concordance, and 2D
   Effective Size vs. Homogeneity scatter (`T11 [cell 33-37]`).
3. Chunked 5,000-`psn_id` global PATSTAT query for `first_patent_year` ever in any field (`T11 [cell 40]`),
   separating incumbents vs. entrants and *de alio* diversifiers vs. *de novo* startups, plus
   right-censored `rate_of_disappearance_pct` (`T11 [cell 45-50]`).
4. 5-year two-period CPC subfield growth map (`PAST` vs. `RECENT`, `T11 [cell 51-55]`).

Outputs (`step2_competitive_landscape/outputs/run_02_concentration_entry/<env>/`):
    - sector_six_concentration_measures.csv
    - rolling_concentration_windows.csv
    - country_concentration_and_2d.csv
    - kendall_tau_concordance.csv
    - top_incumbents_and_entrants.csv
    - yearly_entry_and_exit_series.csv
    - two_period_subfield_growth.csv
    - fig_01_lorenz_and_rolling_hh.png
    - fig_02_entry_exit_and_subfields.png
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

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_GROUPS_MAP,
    DEFAULT_PIPELINE_CONFIG,
    DEFAULT_SECTOR_CONFIG,
    POLITO_COLORS,
    STEP2_DIR,
    ensure_step_run_dir,
    load_groups_map,
    load_pipeline_config,
    load_sector_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.common.tip_helpers import connect_patstat, patstat_models, query_in_chunks, resolve_sector_cohort
from src.step2.competitive_metrics import (
    compute_country_kendall_and_2d,
    compute_entry_exit_and_top_players,
    compute_rolling_concentration,
    compute_two_period_subfield_growth,
    fetch_global_first_patent_years,
    fetch_sector_applicants_raw,
    lorenz_curve,
    prepare_applicants,
    six_measures,
)


def plot_lorenz_and_rolling(
    firm_counts: np.ndarray,
    gini_val: float,
    rolling_df: pd.DataFrame,
    out_path: Path,
) -> str:
    """Plot Lorenz inequality curve & rolling `WINDOW`-year `CR4` / `1/HH` trajectory."""
    from matplotlib.ticker import MaxNLocator

    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.8))

    u, v = lorenz_curve(firm_counts)
    axes[0].plot([0, 1], [0, 1], ls="--", color=POLITO_COLORS["grey"], lw=1.1, label="Equality diagonal")
    axes[0].plot(u, v, color=POLITO_COLORS["navy"], lw=2.2, label=f"Lorenz curve (Gini = {gini_val:.3f})")
    axes[0].fill_between(u, v, u, color=POLITO_COLORS["light"], alpha=0.6)
    axes[0].set_xlabel("Cumulative Share of Corporate Firms")
    axes[0].set_ylabel("Cumulative Share of Patent Families")
    axes[0].set_title("Inventive Inequality: Lorenz Curve", fontweight="bold")
    axes[0].grid(alpha=0.25)
    axes[0].legend(frameon=False, fontsize=8.5)

    if not rolling_df.empty:
        ax_r = axes[1]
        l1 = ax_r.plot(rolling_df["window_end"], rolling_df["CR4_pct"], color=POLITO_COLORS["orange"], marker="o", lw=2.0, label="CR4 (%)")
        ax_r.set_xlabel("End Year of Rolling Window")
        ax_r.set_ylabel("CR4 (%)", color=POLITO_COLORS["orange"])
        ax_r.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax_r2 = ax_r.twinx()
        l2 = ax_r2.plot(rolling_df["window_end"], rolling_df["numbers_equivalent_1_HH"], color=POLITO_COLORS["navy"], ls="--", marker="s", lw=1.8, label="1 / HH (Numbers-Equivalent)")
        ax_r2.set_ylabel("Numbers-Equivalent Firms (1 / HH)", color=POLITO_COLORS["navy"])
        ax_r.set_title("Consolidation Trajectory Over Rolling Windows", fontweight="bold")
        ax_r.grid(alpha=0.25)
        lines = l1 + l2
        ax_r.legend(
            lines,
            [ln.get_label() for ln in lines],
            loc="center left",
            bbox_to_anchor=(0.01, 0.44),
            frameon=False,
            fontsize=8.2,
        )

    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def plot_entry_exit_and_subfields(ee_df: pd.DataFrame, sub_df: pd.DataFrame, out_path: Path) -> str:
    """Plot *de alio* vs. *de novo* entry + disappearance rate, and 5-year subfield growth."""
    from matplotlib.ticker import MaxNLocator

    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.0))

    if not ee_df.empty:
        post_burn = ee_df.iloc[2:] if len(ee_df) > 3 else ee_df
        axes[0].bar(post_burn["year"], post_burn["new_to_patenting_de_novo"], color=POLITO_COLORS["teal"], label="De novo (new to patenting)")
        axes[0].bar(
            post_burn["year"],
            post_burn["new_de_alio_diversifiers"],
            bottom=post_burn["new_to_patenting_de_novo"],
            color=POLITO_COLORS["blue"],
            label="De alio (diversifying incumbents)",
        )
        axes[0].xaxis.set_major_locator(MaxNLocator(integer=True))
        axes[0].set_xlabel("Priority Year (Post Burn-In)")
        axes[0].set_ylabel("Entering Applicants")
        axes[0].set_title("Annual Entry: De Novo Startups vs. De Alio Incumbents", fontweight="bold")
        axes[0].legend(frameon=False, fontsize=8)
        axes[0].grid(alpha=0.25)

    if not sub_df.empty and len(sub_df.columns) >= 4:
        col_r = sub_df.columns[2]
        pretty_win = col_r.replace("families_", "").replace("_", "–")
        valid = sub_df.dropna(subset=["growth_pct"]).head(15)
        if not valid.empty:
            axes[1].scatter(valid[col_r], valid["growth_pct"], s=75, color=POLITO_COLORS["orange"], alpha=0.88, zorder=3)
            # Label top-volume + top-growth subfields with non-overlapping offsets
            to_label = pd.concat([valid.head(10), valid.nlargest(3, "growth_pct")]).drop_duplicates(subset=["subfield"])
            custom_offsets = {
                "B25J9/16": (-6, 7),
                "B62D57/032": (-6, 8),
                "B25J11/00": (6, 6),
                "B25J19/00": (7, 5),
                "B25J9/10": (6, 4),
                "B25J15/0009": (7, -3),
                "B25J17/02": (-4, 13),
                "B25J13/08": (8, -13),
                "B25J19/02": (7, -2),
                "B25J17/00": (7, -9),
                "B25J18/00": (7, -3),
            }
            for _, r in to_label.iterrows():
                code = str(r["subfield"])
                dx, dy = custom_offsets.get(code, (5, 4))
                ha = "right" if dx < 0 else "left"
                axes[1].annotate(
                    code,
                    (r[col_r], r["growth_pct"]),
                    xytext=(dx, dy),
                    textcoords="offset points",
                    ha=ha,
                    fontsize=8.0,
                    fontweight="bold" if code in {"B25J9/16", "B62D57/032", "B25J18/00"} else "normal",
                )
            axes[1].axhline(0, color=POLITO_COLORS["grey"], ls="--", lw=1.0)
            axes[1].margins(x=0.12, y=0.08)
            axes[1].set_xlabel(f"Families in Recent 5-Year Window ({pretty_win})")
            axes[1].set_ylabel("5-Year Growth vs. Prior Period (%)")
            axes[1].set_title("Fastest-Growing Robotics CPC Subfields", fontweight="bold")
            axes[1].grid(alpha=0.25)

    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 2 Run 02: Concentration suite, entry/exit & subfield growth.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--groups-map", default=str(DEFAULT_GROUPS_MAP), help="Path to config/groups_map.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute metrics from cached CSVs without TIP.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    groups_map = load_groups_map(args.groups_map)

    s1, s2 = pipe_cfg["step1"], pipe_cfg["step2"]
    year_min = int(s1["year_min"])
    year_max = int(s1["year_max"])
    last_complete = int(s1["last_complete_year"])
    method = str(s2.get("name_cleaning_method", "cleanco"))
    split_yr = int(s2.get("split_year_incumbent", 2016))
    roll_win = int(s2.get("concentration_rolling_window", 3))
    mask_yrs = int(s2.get("disappearance_mask_years", 3))
    top_n = int(s2.get("top_n_firms", 20))
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    run01_dir = ensure_step_run_dir(STEP2_DIR, "run_01_harmonization", env=env)
    out_dir = ensure_step_run_dir(STEP2_DIR, "run_02_concentration_entry", env=env)

    first_ever_cache = out_dir / "raw_first_patent_ever.csv"
    fam_cpc_cache = out_dir / "raw_family_cpc_years.csv"
    run01_raw = run01_dir / "raw_sector_applicants.csv"

    if args.from_cache and run01_raw.exists() and first_ever_cache.exists():
        raw_apps = pd.read_csv(run01_raw)
        first_ever_df = pd.read_csv(first_ever_cache)
        fam_cpc_df = pd.read_csv(fam_cpc_cache) if fam_cpc_cache.exists() else pd.DataFrame()
    else:
        print(f"[Step 2 Run 02] Connecting to PATSTAT ({env}) ...")
        patstat, db = connect_patstat(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()

        if run01_raw.exists():
            raw_apps = pd.read_csv(run01_raw)
        else:
            raw_apps = fetch_sector_applicants_raw(
                patstat, db, fam_ids, year_min=year_min, year_max=year_max, strict_pi=strict_pi
            )
            raw_apps.to_csv(run01_raw, index=False)

        first_ever_df = fetch_global_first_patent_years(patstat, db, raw_apps["psn_id"].dropna().tolist(), year_max=year_max)
        first_ever_df.to_csv(first_ever_cache, index=False)

        models = patstat_models()
        TLS201, TLS224 = models["TLS201_APPLN"], models["TLS224_APPLN_CPC"]

        def _q_cpc(chunk: list[int]):
            return (
                db.query(TLS201.docdb_family_id, TLS201.earliest_filing_year, TLS224.cpc_class_symbol)
                .join(TLS224, TLS201.appln_id == TLS224.appln_id)
                .filter(TLS201.appln_id < 900_000_000, TLS201.earliest_filing_year < 9999, TLS201.docdb_family_id.in_(chunk))
            )

        cpc_rows = query_in_chunks(patstat, fam_ids, _q_cpc, chunk_size=2500)
        if not cpc_rows.empty:
            fy = cpc_rows.groupby("docdb_family_id")["earliest_filing_year"].min()
            cpc_rows["year"] = cpc_rows["docdb_family_id"].map(fy)
            fam_cpc_df = cpc_rows[["docdb_family_id", "year", "cpc_class_symbol"]].drop_duplicates()
        else:
            fam_cpc_df = pd.DataFrame()
        fam_cpc_df.to_csv(fam_cpc_cache, index=False)

    links_df, _ = prepare_applicants(raw_apps, method=method, groups_map=groups_map)
    comp_links = links_df[links_df["year"].between(year_min, last_complete)]

    firm_counts = comp_links[comp_links["type"] == "firm"].groupby("applicant")["unit_id"].nunique().values
    all_counts = comp_links.groupby("applicant")["unit_id"].nunique().values

    m_firms = {"scope": "corporate_firms_only", "distinct_families": int(comp_links.loc[comp_links["type"] == "firm", "unit_id"].nunique()), **six_measures(firm_counts)}
    m_all = {"scope": "all_applicants", "distinct_families": int(comp_links["unit_id"].nunique()), **six_measures(all_counts)}
    conc_df = pd.DataFrame([m_firms, m_all])

    rolling_df = compute_rolling_concentration(links_df, year_min=year_min, last_complete_year=last_complete, window=roll_win, firms_only=True)
    ctry_2d_df, kendall_df = compute_country_kendall_and_2d(links_df, last_complete_year=last_complete, min_firms=2 if env == "TEST" else 5)
    top_players_df, ee_df = compute_entry_exit_and_top_players(
        links_df,
        first_ever_df,
        year_min=year_min,
        last_complete_year=last_complete,
        split_year=split_yr,
        disappearance_mask_years=mask_yrs,
        top_n=top_n,
    )
    sub_growth_df = compute_two_period_subfield_growth(fam_cpc_df, last_complete_year=last_complete)

    conc_out = out_dir / "sector_six_concentration_measures.csv"
    roll_out = out_dir / "rolling_concentration_windows.csv"
    ctry_out = out_dir / "country_concentration_and_2d.csv"
    ken_out = out_dir / "kendall_tau_concordance.csv"
    top_out = out_dir / "top_incumbents_and_entrants.csv"
    ee_out = out_dir / "yearly_entry_and_exit_series.csv"
    sub_out = out_dir / "two_period_subfield_growth.csv"

    conc_df.to_csv(conc_out, index=False)
    rolling_df.to_csv(roll_out, index=False)
    ctry_2d_df.to_csv(ctry_out, index=False)
    kendall_df.to_csv(ken_out, index=False)
    top_players_df.to_csv(top_out, index=False)
    ee_df.to_csv(ee_out, index=False)
    sub_growth_df.to_csv(sub_out, index=False)

    fig1_rel = plot_lorenz_and_rolling(firm_counts, float(m_firms["Gini"] or 0.0), rolling_df, out_dir / "fig_01_lorenz_and_rolling_hh.png")
    fig2_rel = plot_entry_exit_and_subfields(ee_df, sub_growth_df, out_dir / "fig_02_entry_exit_and_subfields.png")

    write_step_feedback_packet(
        STEP2_DIR,
        out_dir,
        run_id=f"STEP2-RUN02-{env}",
        script="step2_competitive_landscape/scripts/run_02_concentration_and_entry_exit.py",
        env=env,
        parameters={
            "split_year_incumbent": split_yr,
            "rolling_window": roll_win,
            "disappearance_mask_years": mask_yrs,
            "groups_rules": len(groups_map),
        },
        metrics={
            "corporate_firms_complete": m_firms["firms"],
            "firm_CR4_pct": m_firms["CR4_pct"],
            "firm_HH": m_firms["HH"],
            "firm_1_over_HH": m_firms["numbers_equivalent_1_HH"],
            "firm_Gini": m_firms["Gini"],
            "firm_Lotka_L": m_firms["Lotka_L"],
        },
        artifacts=[
            str(conc_out.relative_to(PROJECT_ROOT)),
            str(roll_out.relative_to(PROJECT_ROOT)),
            str(ctry_out.relative_to(PROJECT_ROOT)),
            str(ken_out.relative_to(PROJECT_ROOT)),
            str(top_out.relative_to(PROJECT_ROOT)),
            str(ee_out.relative_to(PROJECT_ROOT)),
            str(sub_out.relative_to(PROJECT_ROOT)),
            fig1_rel,
            fig2_rel,
        ],
        tables=[
            ("Six Inventive Concentration Measures (`T11 [cell 43]`)", conc_df, 5),
            (f"Top {top_n} Players: Incumbents vs. Entrants (`de alio` vs `de novo`)", top_players_df, top_n),
            ("Yearly Entry & Exit Dynamics (Post Burn-In)", ee_df.tail(14), 14),
            ("5-Year CPC Subfield Growth (`PAST` vs `RECENT`)", sub_growth_df.head(15), 15),
        ],
        decision_questions=[
            "Assess whether `HH`, `1/HH`, and entry rates indicate a Fluid or Transitional Abernathy-Utterback phase.",
            "Note any Political/Economic/Technological entry shocks in `yearly_entry_and_exit_series.csv` for Step 5 PEST.",
            "Proceed to Step 2 Run 03 (`make step2-run03 ENV=PROD`) for EP Citation Networks, Tchibo Screen & NPL Science.",
        ],
        report_filename=f"run_02_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
