"""Step 1 — Run 03: Geography — IP5 Target Markets vs. R&D Origin & DOCDB Borrowing Sensitivity.

Implements (`T02 [cell 39-44]`, `T10 [cell 63-65]`):
1. Filing office protection shares (`appln_auth` at application level summing to `100%` across
   `IP5` + `WO` + `Other`, alongside overlapping family-level office counts).
2. Fractional country shares (`applicant` ownership HQ vs. `inventor` R&D origin) with trimmed
   `person_ctry_code` (`NULL`, `''`, and `'  '` handled).
3. Missing-country audit by filing office (exposing domestic `CN`/`JP` missing `person_ctry_code`)
   paired with the **DOCDB Family Borrowing** sensitivity table!

Outputs (`step1_macro_landscape/outputs/run_03_geography/<env>/`):
    - office_protection_shares_ip5.csv
    - country_fractional_raw_vs_borrowed.csv
    - missing_country_by_office_audit.csv
    - fig_05_ip5_offices_and_origins.png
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
    DEFAULT_PIPELINE_CONFIG,
    DEFAULT_SECTOR_CONFIG,
    POLITO_COLORS,
    STEP1_DIR,
    ensure_step_run_dir,
    load_pipeline_config,
    load_sector_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.common.tip_helpers import connect_patstat, resolve_sector_cohort
from src.step1.macro_metrics import (
    borrow_person_countries_across_family,
    fetch_sector_geography_data,
    split_equally_dataframe,
)


def compute_office_shares(
    apps_df: pd.DataFrame,
    *,
    ip5_offices: list[str],
    last_complete_year: int,
) -> pd.DataFrame:
    """Compute application-level office shares (sum = 100%) and overlapping family counts (`T02 [cell 40-41]`)."""
    if apps_df.empty:
        return pd.DataFrame(columns=["office_bucket", "applications", "appln_share_pct", "families_overlapping"])

    app_comp = apps_df[apps_df["appln_filing_year"] <= last_complete_year].copy()
    fam_comp = apps_df[apps_df["family_year"] <= last_complete_year].copy()

    def _bucket(auth: str) -> str:
        a = str(auth).strip()
        if a in ip5_offices or a == "WO":
            return a
        return "Other"

    app_comp["office_bucket"] = app_comp["appln_auth"].map(_bucket)
    fam_comp["office_bucket"] = fam_comp["appln_auth"].map(_bucket)

    total_apps = max(len(app_comp), 1)
    app_counts = app_comp.groupby("office_bucket")["appln_id"].nunique()
    fam_counts = fam_comp.groupby("office_bucket")["docdb_family_id"].nunique()

    order = [o for o in (*ip5_offices, "WO", "Other") if o in app_counts.index or o in fam_counts.index]
    rows = []
    for ob in order:
        n_a = int(app_counts.get(ob, 0))
        n_f = int(fam_counts.get(ob, 0))
        rows.append(
            {
                "office_bucket": ob,
                "applications": n_a,
                "appln_share_pct": round(100.0 * n_a / total_apps, 2),
                "families_overlapping": n_f,
            }
        )
    return pd.DataFrame(rows).sort_values("applications", ascending=False).reset_index(drop=True)


def compute_country_comparison(
    links_df: pd.DataFrame,
    borrowed_df: pd.DataFrame,
    *,
    last_complete_year: int,
) -> pd.DataFrame:
    """Compare fractional family country shares (`applicant` & `inventor`) before vs. after DOCDB borrowing."""
    if links_df.empty:
        return pd.DataFrame()

    raw_known = links_df[
        (links_df["year"] <= last_complete_year) & (links_df["ctry"].fillna("").str.strip() != "")
    ].copy()
    raw_known["person_ctry"] = raw_known["person_id"].astype(str) + "_" + raw_known["ctry"].str.strip()

    bor_known = borrowed_df[borrowed_df["year"] <= last_complete_year].copy()
    bor_known["person_ctry"] = bor_known["person_id"].astype(str) + "_" + bor_known["ctry_clean"]

    frames: list[pd.Series] = []
    cols_names: list[str] = []
    for role in ("applicant", "inventor"):
        r_sub = raw_known[raw_known["role"] == role]
        r_frac = split_equally_dataframe(
            r_sub.rename(columns={"docdb_family_id": "unit_id", "person_ctry": "category"}),
            unit_col="unit_id",
            year_col="year",
            cat_col="category",
        )
        if not r_frac.empty:
            r_frac["ctry"] = r_frac["category"].str.split("_").str[-1]
            s_raw = r_frac.groupby("ctry")["n_frac"].sum()
            s_raw_pct = 100.0 * s_raw / max(float(s_raw.sum()), 1e-9)
        else:
            s_raw_pct = pd.Series(dtype=float)

        b_sub = bor_known[bor_known["role"] == role]
        b_frac = split_equally_dataframe(
            b_sub.rename(columns={"docdb_family_id": "unit_id", "person_ctry": "category"}),
            unit_col="unit_id",
            year_col="year",
            cat_col="category",
        )
        if not b_frac.empty:
            b_frac["ctry"] = b_frac["category"].str.split("_").str[-1]
            s_bor = b_frac.groupby("ctry")["n_frac"].sum()
            s_bor_pct = 100.0 * s_bor / max(float(s_bor.sum()), 1e-9)
        else:
            s_bor_pct = pd.Series(dtype=float)

        frames.extend([s_raw_pct, s_bor_pct])
        cols_names.extend([f"{role}_raw_share_pct", f"{role}_borrowed_share_pct"])

    comp = pd.concat(frames, axis=1)
    comp.columns = cols_names
    comp = comp.fillna(0.0).round(2)
    comp["inventor_borrowing_delta_pp"] = (comp["inventor_borrowed_share_pct"] - comp["inventor_raw_share_pct"]).round(2)
    return (
        comp.sort_values("inventor_borrowed_share_pct", ascending=False)
        .reset_index()
        .rename(columns={"index": "ctry"})
    )


def plot_geography_summary(office_df: pd.DataFrame, ctry_df: pd.DataFrame, out_path: Path) -> str:
    """Plot IP5 Destination Shares vs. Top 10 Inventor Countries (Raw vs. DOCDB Borrowed)."""
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))

    if not office_df.empty:
        o_sub = office_df.iloc[::-1]
        bars0 = axes[0].barh(o_sub["office_bucket"], o_sub["appln_share_pct"], color=POLITO_COLORS["navy"])
        xmax0 = max(float(o_sub["appln_share_pct"].max()), 1.0)
        axes[0].set_xlim(0, xmax0 * 1.15)
        for bar, val in zip(bars0, o_sub["appln_share_pct"]):
            axes[0].text(
                bar.get_width() + xmax0 * 0.015,
                bar.get_y() + bar.get_height() / 2.0,
                f"{float(val):.1f}%",
                va="center",
                ha="left",
                fontsize=8.2,
                color="#263238",
            )
        axes[0].set_xlabel("Share of Sector Applications (%)")
        axes[0].set_title("Target Markets: IP5 + PCT Filing Share", fontweight="bold")
        axes[0].grid(axis="x", alpha=0.25)

    if not ctry_df.empty:
        c_sub = ctry_df.head(10).iloc[::-1]
        y = np.arange(len(c_sub))
        h = 0.38
        axes[1].barh(y - h / 2, c_sub["inventor_raw_share_pct"], height=h, color=POLITO_COLORS["grey"], label="Raw inventor country code")
        axes[1].barh(y + h / 2, c_sub["inventor_borrowed_share_pct"], height=h, color=POLITO_COLORS["orange"], label="With DOCDB Family Borrowing")
        max_delta = float((c_sub["inventor_borrowed_share_pct"] - c_sub["inventor_raw_share_pct"]).abs().max())
        axes[1].set_yticks(y)
        axes[1].set_yticklabels(c_sub["ctry"])
        axes[1].set_xlabel("Fractional Family Share (%)")
        axes[1].set_title("R&D Origin: Top 10 Inventor Countries", fontweight="bold")
        axes[1].text(
            0.98,
            0.22,
            f"Raw vs. borrowed shares nearly identical\n(max |Δ| = {max_delta:.2f} pp across Top 10)",
            transform=axes[1].transAxes,
            ha="right",
            va="bottom",
            fontsize=7.8,
            color="#455A64",
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "edgecolor": "#CFD8DC", "alpha": 0.9},
        )
        axes[1].grid(axis="x", alpha=0.25)
        axes[1].legend(frameon=False, fontsize=8.5, loc="lower right")

    fig.suptitle("Humanoid Robotics — Market Protection vs. Inventive Origin", fontsize=12, fontweight="bold", y=1.02)
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 1 Run 03: IP5 markets vs. R&D origin & DOCDB borrowing.")
    parser.add_argument("--env", default="TEST", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute from cached raw geography CSVs.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    s1 = pipe_cfg["step1"]

    year_min = int(s1["year_min"])
    year_max = int(s1["year_max"])
    last_complete = int(s1["last_complete_year"])
    ip5 = [str(x) for x in s1.get("ip5_offices", ["CN", "EP", "JP", "KR", "US"])]
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP1_DIR, "run_03_geography", env=env)
    raw_apps_path = out_dir / "raw_sector_applications.csv"
    raw_links_path = out_dir / "raw_person_links.csv"

    if args.from_cache and raw_apps_path.exists() and raw_links_path.exists():
        apps_df = pd.read_csv(raw_apps_path)
        links_df = pd.read_csv(raw_links_path)
    else:
        print(f"[Step 1 Run 03] Connecting to PATSTAT ({env}) ...")
        patstat, db = connect_patstat(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()
        apps_df, links_df = fetch_sector_geography_data(
            patstat, db, fam_ids, year_min=year_min, year_max=year_max, strict_pi=strict_pi
        )
        apps_df.to_csv(raw_apps_path, index=False)
        links_df.to_csv(raw_links_path, index=False)

    office_df = compute_office_shares(apps_df, ip5_offices=ip5, last_complete_year=last_complete)

    # Audit missing `person_ctry_code` by office (`T10 [cell 64]`)
    if not links_df.empty:
        links_df["missing_ctry"] = links_df["ctry"].fillna("").astype(str).str.strip() == ""
        miss_audit = (
            links_df.groupby(["appln_auth", "role"], as_index=False)
            .agg(person_rows=("person_id", "count"), missing_ctry_pct=("missing_ctry", lambda s: round(100.0 * s.mean(), 2)))
            .sort_values("person_rows", ascending=False)
        )
    else:
        miss_audit = pd.DataFrame(columns=["appln_auth", "role", "person_rows", "missing_ctry_pct"])

    borrowed_df, borrow_stats = borrow_person_countries_across_family(links_df)
    ctry_df = compute_country_comparison(links_df, borrowed_df, last_complete_year=last_complete)

    off_out = out_dir / "office_protection_shares_ip5.csv"
    ctry_out = out_dir / "country_fractional_raw_vs_borrowed.csv"
    miss_out = out_dir / "missing_country_by_office_audit.csv"
    office_df.to_csv(off_out, index=False)
    ctry_df.to_csv(ctry_out, index=False)
    miss_audit.to_csv(miss_out, index=False)

    fig5_rel = plot_geography_summary(office_df, ctry_df, out_dir / "fig_05_ip5_offices_and_origins.png")

    ip5_share = float(office_df.loc[office_df["office_bucket"].isin(ip5), "appln_share_pct"].sum()) if not office_df.empty else 0.0
    write_step_feedback_packet(
        STEP1_DIR,
        out_dir,
        run_id=f"STEP1-RUN03-{env}",
        script="step1_macro_landscape/scripts/run_03_geography_markets_vs_origin.py",
        env=env,
        parameters={"last_complete_year": last_complete, "ip5_offices": ip5},
        metrics={
            "ip5_combined_appln_share_pct": round(ip5_share, 2),
            **borrow_stats,
        },
        artifacts=[
            str(off_out.relative_to(PROJECT_ROOT)),
            str(ctry_out.relative_to(PROJECT_ROOT)),
            str(miss_out.relative_to(PROJECT_ROOT)),
            fig5_rel,
        ],
        tables=[
            ("Target Markets: IP5 + WO Filing Shares (`appln_id` vs. Overlapping Families)", office_df, 10),
            ("Top 15 Countries: Applicant HQ vs. Inventor Origin (Raw vs. DOCDB Borrowed)", ctry_df.head(15), 15),
            ("Missing `person_ctry_code` Audit by Office (`T10 [cell 64]`)", miss_audit.head(14), 14),
        ],
        decision_questions=[
            "Inspect `missing_country_by_office_audit.csv` to quantify domestic CN/JP missingness and DOCDB borrowing recovery.",
            "Compare IP5 filing market shares against R&D origin shares to spot domestic-only vs. globalized ecosystems.",
            "Proceed to Step 1 Run 04 (`make step1-run04 ENV=PROD`) for EPAB full-text extraction & BERTopic trajectories.",
        ],
        report_filename=f"run_03_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
