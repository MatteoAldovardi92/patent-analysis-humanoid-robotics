"""Step 0 — Run 02 (Stage 0C): Tiered Query A Extraction & DOCDB Family Propagation.

Builds on:
    - Run 01 (`step0_sector_delimitation/outputs/run_01_cpc_scoping/<env>/`)
    - Refined `config/sector_config.yaml` (Tier 1, Tier 2, optional exclusions, keywords).

Outputs (under `step0_sector_delimitation/outputs/run_02_query_a/<env>/`):
    - query_a_families.csv & query_a_applications.csv
    - query_a_block_counts.csv, query_a_yearly_profile.csv, query_a_top_authorities.csv
    - focal_candidates_to_label.csv (shortlist to pick 5-10 gold-standard Focal Patents)
    - feedback_packet.md & step0_sector_delimitation/reports/run_02_<env>_report.md (draft)

Usage:
    python3 step0_sector_delimitation/scripts/run_02_query_a_extraction.py --env TEST
    python3 step0_sector_delimitation/scripts/run_02_query_a_extraction.py --env PROD
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.step0.config_loader import (
    DEFAULT_SECTOR_CONFIG,
    ensure_run_dir,
    load_sector_config,
    write_run_manifest,
)
from src.step0.patstat_queries import (
    connect_patstat,
    normalize_cpc_prefix,
    propagate_families_to_applications,
    query_seed_family_ids,
)


def summarize_families(
    apps_df: pd.DataFrame,
    *,
    t1_fams: set[int],
    t2_fams: set[int],
    kw_fams: set[int],
) -> pd.DataFrame:
    """Collapse application-level rows to one canonical English-preferred row per DOCDB family."""
    if apps_df.empty:
        return pd.DataFrame()

    df = apps_df.copy()
    df["_has_en_abstr"] = (df["appln_abstract_lg"].astype(str).str.lower() == "en") & df[
        "appln_abstract"
    ].notna()
    df["_has_en_title"] = (df["appln_title_lg"].astype(str).str.lower() == "en") & df[
        "appln_title"
    ].notna()
    auth_rank = {"EP": 0, "WO": 1, "US": 2}
    df["_auth_rank"] = df["appln_auth"].map(lambda a: auth_rank.get(str(a), 3))

    fam_stats = (
        df.groupby("docdb_family_id", as_index=False)
        .agg(
            earliest_filing_year=("earliest_filing_year", "min"),
            n_applications=("appln_id", "nunique"),
            n_authorities=("appln_auth", "nunique"),
            any_granted=("granted", lambda s: bool((s == "Y").any())),
        )
    )

    rep = (
        df.sort_values(
            by=["docdb_family_id", "_has_en_abstr", "_has_en_title", "_auth_rank", "appln_id"],
            ascending=[True, False, False, True, True],
        )
        .drop_duplicates(subset=["docdb_family_id"])
        [["docdb_family_id", "appln_id", "appln_auth", "appln_title", "appln_abstract"]]
        .rename(columns={"appln_id": "rep_appln_id", "appln_auth": "rep_appln_auth"})
    )

    out = fam_stats.merge(rep, on="docdb_family_id", how="left")
    out["in_tier1_cpc"] = out["docdb_family_id"].isin(t1_fams)
    out["in_tier2_cpc_kw"] = out["docdb_family_id"].isin(t2_fams)
    out["in_kw_diag"] = out["docdb_family_id"].isin(kw_fams)
    return out.sort_values(by=["earliest_filing_year", "docdb_family_id"]).reset_index(drop=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0 Run 02: Query A extraction & family propagation.")
    parser.add_argument("--env", choices=["TEST", "PROD"], default="TEST", help="PATSTAT environment.")
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to sector_config.yaml.")
    parser.add_argument(
        "--include-kw-only",
        action="store_true",
        help="Also union pure keyword matches (default: Tier 1 | (Tier 2 & KW) only).",
    )
    parser.add_argument("--focal-shortlist-n", type=int, default=50, help="Rows exported for focal picking.")
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    year_min = int(cfg["time_window"]["year_min"])
    year_max = int(cfg["time_window"]["year_max"])
    cpc_cfg = cfg["cpc_candidates"]

    tier1_codes = [normalize_cpc_prefix(x["symbol"]) for x in (cpc_cfg.get("tier1_unconditional") or [])]
    tier2_codes = [normalize_cpc_prefix(x["symbol"]) for x in (cpc_cfg.get("tier2_with_keywords") or [])]
    excl_codes = [normalize_cpc_prefix(x) for x in (cpc_cfg.get("exclude_cpc_prefixes") or [])]
    keywords = list(cfg["lexical_anchors"]["humanoid_core"])

    print(f"Connecting to PATSTAT ({args.env}) for Query A ({year_min}..{year_max}) ...")
    bundle = connect_patstat(env=args.env)

    print("1/4 Querying Block T1 (Tier 1 unconditional CPC) ...")
    t1_fams = query_seed_family_ids(
        bundle, cpc_prefixes=tier1_codes, keywords=None, year_min=year_min, year_max=year_max
    )

    print("2/4 Querying Block T2 (Tier 2 CPC AND humanoid keywords) ...")
    t2_fams = query_seed_family_ids(
        bundle, cpc_prefixes=tier2_codes, keywords=keywords, year_min=year_min, year_max=year_max
    )

    print("3/4 Querying Block KW_DIAG (pure humanoid keywords diagnostic) ...")
    kw_fams = query_seed_family_ids(
        bundle, cpc_prefixes=None, keywords=keywords, year_min=year_min, year_max=year_max
    )

    excl_fams: set[int] = set()
    if excl_codes:
        print(f"Applying explicit CPC exclusions: {excl_codes} ...")
        excl_fams = query_seed_family_ids(
            bundle, cpc_prefixes=excl_codes, keywords=None, year_min=year_min, year_max=year_max
        )

    seed_fams = (t1_fams | t2_fams | (kw_fams if args.include_kw_only else set())) - excl_fams
    print(f"4/4 Propagating {len(seed_fams):,} seed DOCDB families to all valid PI applications ...")
    apps_df = propagate_families_to_applications(bundle, sorted(seed_fams))
    fams_df = summarize_families(apps_df, t1_fams=t1_fams, t2_fams=t2_fams, kw_fams=kw_fams)

    block_counts = pd.DataFrame(
        [
            {"block": "T1_tier1_cpc", "count": len(t1_fams)},
            {"block": "T2_tier2_cpc_and_kw", "count": len(t2_fams)},
            {"block": "T1_and_T2_overlap", "count": len(t1_fams & t2_fams)},
            {"block": "KW_DIAG_pure_keywords", "count": len(kw_fams)},
            {"block": "EXCL_cpc_excluded", "count": len(excl_fams)},
            {"block": "QUERY_A_FINAL_FAMILIES", "count": len(fams_df)},
            {"block": "QUERY_A_PROPAGATED_APPLNS", "count": len(apps_df)},
        ]
    )

    yearly_df = (
        fams_df.groupby("earliest_filing_year", as_index=False)
        .agg(n_families=("docdb_family_id", "nunique"), n_applications=("n_applications", "sum"))
        if not fams_df.empty
        else pd.DataFrame(columns=["earliest_filing_year", "n_families", "n_applications"])
    )
    auth_df = (
        apps_df.groupby("appln_auth", as_index=False)
        .agg(n_applications=("appln_id", "nunique"), n_families=("docdb_family_id", "nunique"))
        .sort_values(by="n_applications", ascending=False)
        .head(15)
        if not apps_df.empty
        else pd.DataFrame(columns=["appln_auth", "n_applications", "n_families"])
    )

    out_dir = ensure_run_dir("run_02_query_a", env=args.env)
    fams_path = out_dir / "query_a_families.csv"
    apps_path = out_dir / "query_a_applications.csv"
    blocks_path = out_dir / "query_a_block_counts.csv"
    yearly_path = out_dir / "query_a_yearly_profile.csv"
    auth_path = out_dir / "query_a_top_authorities.csv"
    focal_path = out_dir / "focal_candidates_to_label.csv"

    fams_df.to_csv(fams_path, index=False)
    apps_df.to_csv(apps_path, index=False)
    block_counts.to_csv(blocks_path, index=False)
    yearly_df.to_csv(yearly_path, index=False)
    auth_df.to_csv(auth_path, index=False)

    if not fams_df.empty:
        focal_df = (
            fams_df[fams_df["appln_abstract"].notna()]
            .sort_values(
                by=["in_tier1_cpc", "in_tier2_cpc_kw", "n_authorities", "earliest_filing_year"],
                ascending=[False, False, False, False],
            )
            .head(args.focal_shortlist_n)
            .copy()
        )
    else:
        focal_df = pd.DataFrame()
    focal_df.to_csv(focal_path, index=False)

    print("\nQuery A Block Summary:")
    print(block_counts.to_string(index=False))

    focal_preview = (
        focal_df[["docdb_family_id", "earliest_filing_year", "n_authorities", "in_tier1_cpc", "appln_title"]]
        if not focal_df.empty
        else pd.DataFrame()
    )

    write_run_manifest(
        out_dir,
        run_id=f"STEP0-RUN02-{args.env}",
        script="step0_sector_delimitation/scripts/run_02_query_a_extraction.py",
        env=args.env,
        parameters={
            "year_min": year_min,
            "year_max": year_max,
            "include_kw_only": args.include_kw_only,
            "n_tier1": len(tier1_codes),
            "n_tier2": len(tier2_codes),
            "n_exclusions": len(excl_codes),
            "n_keywords": len(keywords),
        },
        metrics={
            "t1_families": len(t1_fams),
            "t2_families": len(t2_fams),
            "kw_diag_families": len(kw_fams),
            "query_a_families": len(fams_df),
            "query_a_applications": len(apps_df),
        },
        artifacts=[
            str(fams_path.relative_to(PROJECT_ROOT)),
            str(apps_path.relative_to(PROJECT_ROOT)),
            str(blocks_path.relative_to(PROJECT_ROOT)),
            str(yearly_path.relative_to(PROJECT_ROOT)),
            str(auth_path.relative_to(PROJECT_ROOT)),
            str(focal_path.relative_to(PROJECT_ROOT)),
        ],
        tables=[
            ("Query A Block Counts", block_counts, 20),
            ("Top Filing Authorities (IP5 Check)", auth_df, 15),
            ("Annual Family & Application Profile", yearly_df, 30),
            ("Top 15 Focal Patent Candidates (Pick 5-10 for Run 03)", focal_preview, 15),
        ],
        decision_questions=[
            "Is the Query A family volume plausible and balanced across T1, T2, and IP5 authorities?",
            "Which 5-10 gold-standard DOCDB family IDs from focal_candidates_to_label.csv should we add to config/focal_patents.yaml (covering both H1 industrial & H2 domestic)?",
            "Should `KW_DIAG_pure_keywords` remain diagnostic-only or be inspected for missing CPC codes?",
        ],
        report_filename=f"run_02_{args.env.lower()}_report.md",
    )
    print(
        f"Feedback packet saved to {(out_dir / 'feedback_packet.md').relative_to(PROJECT_ROOT)}.\n"
        "Bring it back to pick 5-10 Focal Patents into config/focal_patents.yaml before Run 03."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
