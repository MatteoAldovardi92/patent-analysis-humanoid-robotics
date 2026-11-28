"""Step 3 — Run 01: Empirical Grant-Lag Curve, `WINDOW` Selection & `MIN_FAMILIES` Panel Sizing (`T40`).

Implements (`40_present_value_score.ipynb [cell 5-13]`):
1. Plots EP grant rate by priority year alongside 3-yr / 5-yr / 7-yr forward citation completeness
   (`first_publn_year + w <= LAST_YEAR`, excluding `9999` sentinels) to empirically calibrate a
   right-truncation-free Present Score `WINDOW` (never hardcoding coffee-capsule bounds!).
2. Evaluates candidate `MIN_FAMILIES` noise gates across harmonized corporate assignees (`COMPANY` +
   `config/groups_map.yaml`), separating the scored `TOP` corporate panel from the `< MIN_FAMILIES`
   **Young Startup Watchlist** (evaluated via patent-level & Future Score indicators in Run 03).

Outputs (`step3_valuation_and_quadrant/outputs/run_01_calibration/<env>/`):
    - priority_year_grant_and_citation_curve.csv
    - min_families_gate_sensitivity.csv
    - selected_corporate_panel.csv
    - young_startup_watchlist.csv
    - fig_01_ep_grant_lag_and_window.png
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
    DEFAULT_GROUPS_MAP,
    DEFAULT_PIPELINE_CONFIG,
    DEFAULT_SECTOR_CONFIG,
    POLITO_COLORS,
    STEP3_DIR,
    ensure_step_run_dir,
    load_groups_map,
    load_pipeline_config,
    load_sector_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.common.tip_helpers import connect_patstat, patstat_models, query_in_chunks, resolve_sector_cohort, sa_primitives
from src.step2.competitive_metrics import harmonize_name
from src.step3.valuation_metrics import (
    compute_grant_lag_and_completeness_curve,
    evaluate_panel_gates,
)


def plot_grant_lag_curve(curve_df: pd.DataFrame, window: tuple[int, int], out_path: Path) -> str:
    """Plot EP Grant Rate (%) & 5-Year Citation Window Completeness (%) by Priority Year (`T40 [cell 7]`)."""
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    if not curve_df.empty:
        ax.axvspan(window[0] - 0.4, window[1] + 0.4, color=POLITO_COLORS["light"], alpha=0.8, label=f"Configured WINDOW ({window[0]}-{window[1]})")
        ax.plot(curve_df["priority_year"], curve_df["ep_grant_rate_pct"], color=POLITO_COLORS["navy"], marker="o", lw=2.2, label="EP Grant Rate (%)")
        ax.plot(curve_df["priority_year"], curve_df["fwd5_complete_pct"], color=POLITO_COLORS["orange"], ls="--", lw=1.9, label="5-Yr Citation Completeness (%)")
        ax.set_ylim(0, 105)
    ax.set_xlabel("Priority Year (`MIN(earliest_filing_year)`)")
    ax.set_ylabel("Percentage (%)")
    ax.set_title("Empirical Calibration of Present-Score `WINDOW` (EP Examination & Citation Lag)", fontweight="bold")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, fontsize=8.5)
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 3 Run 01: Grant-lag calibration & firm panel sizing.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--groups-map", default=str(DEFAULT_GROUPS_MAP), help="Path to config/groups_map.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute gates from cached CSVs.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    groups_map = load_groups_map(args.groups_map)

    s1, s2, s3 = pipe_cfg["step1"], pipe_cfg["step2"], pipe_cfg["step3"]
    year_min, year_max = int(s1["year_min"]), int(s1["year_max"])
    method = str(s2.get("name_cleaning_method", "cleanco"))
    cfg_win = tuple(int(x) for x in s3["present_window"])
    fut_win = tuple(int(x) for x in s3["future_window"])
    last_cit_yr = int(s3.get("last_citation_year", 2025))
    min_fams = 2 if env == "TEST" else int(s3.get("min_families", 10))
    max_firms = int(s3.get("max_scored_firms", 25))
    min_rec = 1 if env == "TEST" else int(s3.get("min_recent_families", 5))
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP3_DIR, "run_01_calibration", env=env)
    fams_cache = out_dir / "raw_families_publn.csv"
    ep_cache = out_dir / "raw_ep_grants.csv"
    owners_cache = out_dir / "raw_company_owners.csv"

    if args.from_cache and fams_cache.exists() and ep_cache.exists() and owners_cache.exists():
        fams_df = pd.read_csv(fams_cache)
        ep_df = pd.read_csv(ep_cache)
        owners_df = pd.read_csv(owners_cache)
    else:
        print(f"[Step 3 Run 01] Connecting to PATSTAT ({env}) ...")
        patstat, db = connect_patstat(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()

        _, _, _, func, _, _, _ = sa_primitives()
        models = patstat_models()
        TLS201, TLS206, TLS207 = models["TLS201_APPLN"], models["TLS206_PERSON"], models["TLS207_PERS_APPLN"]

        fams_df = query_in_chunks(
            patstat,
            fam_ids,
            lambda ch: (
                db.query(
                    TLS201.docdb_family_id,
                    func.min(TLS201.earliest_filing_year).label("priority_year"),
                    func.min(TLS201.earliest_publn_year).label("first_publn_year"),
                )
                .filter(
                    TLS201.appln_id < 900_000_000,
                    TLS201.earliest_filing_year < 9999,
                    TLS201.ipr_type == "PI" if strict_pi else True,
                    TLS201.docdb_family_id.in_(ch),
                )
                .group_by(TLS201.docdb_family_id)
            ),
            chunk_size=2500,
        )
        fams_df = fams_df[fams_df["priority_year"].between(year_min, year_max)].reset_index(drop=True)

        ep_df = query_in_chunks(
            patstat,
            fam_ids,
            lambda ch: db.query(
                TLS201.appln_id,
                TLS201.docdb_family_id,
                TLS201.earliest_filing_year.label("priority_year"),
                TLS201.granted,
            ).filter(
                TLS201.appln_id < 900_000_000,
                TLS201.appln_auth == "EP",
                TLS201.ipr_type == "PI" if strict_pi else True,
                TLS201.docdb_family_id.in_(ch),
            ),
            chunk_size=2500,
        )

        owners_df = query_in_chunks(
            patstat,
            fam_ids,
            lambda ch: (
                db.query(
                    TLS201.docdb_family_id,
                    TLS206.psn_name,
                    TLS206.psn_sector,
                )
                .join(TLS207, TLS207.appln_id == TLS201.appln_id)
                .join(TLS206, TLS206.person_id == TLS207.person_id)
                .filter(
                    TLS201.appln_id < 900_000_000,
                    TLS207.applt_seq_nr > 0,
                    TLS201.ipr_type == "PI" if strict_pi else True,
                    TLS201.docdb_family_id.in_(ch),
                )
                .distinct()
            ),
            chunk_size=2500,
        )
        fams_df.to_csv(fams_cache, index=False)
        ep_df.to_csv(ep_cache, index=False)
        owners_df.to_csv(owners_cache, index=False)

    curve_df, suggested_win = compute_grant_lag_and_completeness_curve(
        fams_df, ep_df, last_citation_year=last_cit_yr
    )

    # Filter corporate assignees (`COMPANY`) and apply verified `GROUPS` (`T40 [cell 11]`)
    comp_owners = owners_df[owners_df["psn_sector"].fillna("").astype(str).str.upper().str.contains("COMPANY")].copy()
    comp_owners["firm"] = comp_owners["psn_name"].map(lambda n: harmonize_name(n, method=method, groups_map=groups_map))
    fam_firm_all = comp_owners[["docdb_family_id", "firm"]].drop_duplicates()

    gate_df, top_firms, watch_df = evaluate_panel_gates(
        fam_firm_all,
        fams_df,
        present_window=(cfg_win[0], cfg_win[1]),
        future_window=(fut_win[0], fut_win[1]),
        chosen_min_families=min_fams,
        max_scored_firms=max_firms,
        min_recent_families=min_rec,
    )

    yr_map = fams_df.set_index("docdb_family_id")["priority_year"]
    ff_win = fam_firm_all[fam_firm_all["docdb_family_id"].map(yr_map).between(cfg_win[0], cfg_win[1])]
    win_cnts = ff_win.groupby("firm")["docdb_family_id"].nunique()
    panel_df = pd.DataFrame(
        [{"rank_by_volume": idx + 1, "firm": f, "window_families": int(win_cnts.get(f, 0))} for idx, f in enumerate(top_firms)]
    )

    curve_out = out_dir / "priority_year_grant_and_citation_curve.csv"
    gate_out = out_dir / "min_families_gate_sensitivity.csv"
    panel_out = out_dir / "selected_corporate_panel.csv"
    watch_out = out_dir / "young_startup_watchlist.csv"

    curve_df.to_csv(curve_out, index=False)
    gate_df.to_csv(gate_out, index=False)
    panel_df.to_csv(panel_out, index=False)
    watch_df.to_csv(watch_out, index=False)

    fig1_rel = plot_grant_lag_curve(curve_df, (cfg_win[0], cfg_win[1]), out_dir / "fig_01_ep_grant_lag_and_window.png")

    write_step_feedback_packet(
        STEP3_DIR,
        out_dir,
        run_id=f"STEP3-RUN01-{env}",
        script="step3_valuation_and_quadrant/scripts/run_01_grant_lag_and_panel_calibration.py",
        env=env,
        parameters={
            "configured_present_window": list(cfg_win),
            "suggested_empirical_window": list(suggested_win),
            "min_families_gate": min_fams,
            "max_scored_firms": max_firms,
        },
        metrics={
            "total_families_in_configured_window": int(fams_df["priority_year"].between(cfg_win[0], cfg_win[1]).sum()),
            "scored_corporate_panel_firms": len(panel_df),
            "young_startup_watchlist_firms": len(watch_df),
        },
        artifacts=[
            str(curve_out.relative_to(PROJECT_ROOT)),
            str(gate_out.relative_to(PROJECT_ROOT)),
            str(panel_out.relative_to(PROJECT_ROOT)),
            str(watch_out.relative_to(PROJECT_ROOT)),
            fig1_rel,
        ],
        tables=[
            ("EP Grant-Rate & Citation Completeness Curve by Priority Year", curve_df.tail(16), 16),
            ("`MIN_FAMILIES` Portfolio Noise-Gate Sensitivity", gate_df, 10),
            ("Selected `TOP` Corporate Panel (`>= MIN_FAMILIES` in Window)", panel_df, 25),
            ("Young Startup / Emerging Entrant Watchlist (`< MIN_FAMILIES` in Window, Active Recently)", watch_df.head(20), 20),
        ],
        decision_questions=[
            f"Compare `configured_present_window={list(cfg_win)}` against `suggested_empirical_window={list(suggested_win)}` in `fig_01_ep_grant_lag_and_window.png`.",
            "Confirm `min_families` in `config/pipeline_config.yaml` balances statistical stability against panel breadth.",
            "Proceed to Step 3 Run 02 (`make step3-run02 ENV=PROD`) to compute the Clarivate 4D Present Value Score & LOO audit.",
        ],
        report_filename=f"run_01_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
