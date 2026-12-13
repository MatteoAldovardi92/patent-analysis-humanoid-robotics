"""Step 2 — Run 01: Applicant Extraction, `PATSTAT_500` Gold Benchmark & Entity Harmonization (`T11`).

Implements:
1. Benchmarks name-cleaning methods (`raw`, `dictionary`, `cleanco`, `cleanco + groups_map.yaml`)
   against the course's 3,192-row hand-labelled gold standard `PATSTAT_500_label_datav4.csv`
   (Pairwise Precision, Recall, $F_1$, and V-measure). Note: works locally even with `--offline-gold-only`!
2. Extracts all applicants (`applt_seq_nr > 0`) of the frozen Step 0 cohort, applies DOCDB family
   country borrowing for missing domestic `CN`/`JP` country codes, tabulates `psn_sector` institutional
   composition (`COMPANY`, `UNIVERSITY`, `GOV NON-PROFIT`, `INDIVIDUAL`), and exports the top 200
   cleaned assignees + merged variant audit so we can verify `config/groups_map.yaml` together!

Outputs (`step2_competitive_landscape/outputs/run_01_harmonization/<env>/`):
    - patstat_500_gold_benchmark.csv
    - raw_sector_applicants.csv
    - harmonized_applicant_family_links.csv
    - merged_subsidiary_variants_audit.csv
    - institutional_sector_breakdown.csv
    - top_200_assignees_for_groups_review.csv
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_GROUPS_MAP,
    DEFAULT_PIPELINE_CONFIG,
    DEFAULT_SECTOR_CONFIG,
    STEP2_DIR,
    ensure_step_run_dir,
    load_groups_map,
    load_pipeline_config,
    load_sector_config,
    write_step_feedback_packet,
)
from src.common.tip_helpers import connect_patstat, resolve_sector_cohort
from src.step1.macro_metrics import borrow_person_countries_across_family
from src.step2.competitive_metrics import (
    benchmark_gold_standard_500,
    fetch_sector_applicants_raw,
    prepare_applicants,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 2 Run 01: Applicant extraction & entity harmonization.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--groups-map", default=str(DEFAULT_GROUPS_MAP), help="Path to config/groups_map.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Re-harmonize cached `raw_sector_applicants.csv` after updating `groups_map.yaml`.")
    parser.add_argument("--offline-gold-only", action="store_true", help="Run `PATSTAT_500` gold benchmark locally without TIP.")
    args = parser.parse_args()

    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    groups_map = load_groups_map(args.groups_map)

    s1 = pipe_cfg["step1"]
    s2 = pipe_cfg["step2"]
    year_min = int(s1["year_min"])
    year_max = int(s1["year_max"])
    last_complete = int(s1["last_complete_year"])
    method = str(s2.get("name_cleaning_method", "cleanco"))
    top_limit = int(s2.get("top_raw_export_limit", 200))
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    env_label = "OFFLINE" if args.offline_gold_only else args.env.upper()
    out_dir = ensure_step_run_dir(STEP2_DIR, "run_01_harmonization", env=env_label)

    # 1. Benchmark against `PATSTAT_500_label_datav4.csv` (`T11 [cell 12-15]`)
    gold_path = PROJECT_ROOT / str(s2.get("patstat_500_gold_relpath", ""))
    gold_bench_df = benchmark_gold_standard_500(gold_path, groups_map=groups_map)
    gold_out = out_dir / "patstat_500_gold_benchmark.csv"
    gold_bench_df.to_csv(gold_out, index=False)

    artifacts = [str(gold_out.relative_to(PROJECT_ROOT))]
    tables = [("`PATSTAT_500` Entity Harmonization Benchmark (`T11`)", gold_bench_df, 10)]
    metrics: dict[str, object] = {
        "name_cleaning_method": method,
        "verified_groups_rules_count": len(groups_map),
        "gold_cleanco_f1": float(gold_bench_df.loc[2, "F1"]) if len(gold_bench_df) >= 3 else None,
    }

    if not args.offline_gold_only:
        raw_path = out_dir / "raw_sector_applicants.csv"
        if args.from_cache and raw_path.exists():
            raw_df = pd.read_csv(raw_path)
        else:
            print(f"[Step 2 Run 01] Connecting to PATSTAT ({env_label}) ...")
            patstat, db = connect_patstat(env=env_label)
            cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env_label, master_csv=args.master_csv)
            fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()
            raw_df = fetch_sector_applicants_raw(
                patstat, db, fam_ids, year_min=year_min, year_max=year_max, strict_pi=strict_pi
            )
            raw_df.to_csv(raw_path, index=False)

        # Apply DOCDB family country borrowing for missing domestic CN/JP applicant countries before modal lookup
        if not raw_df.empty:
            borrow_in = raw_df.rename(columns={"unit_id": "docdb_family_id"}).assign(role="applicant")
            borrowed_ctry, _ = borrow_person_countries_across_family(borrow_in)
            if not borrowed_ctry.empty:
                b_map = borrowed_ctry.drop_duplicates(["appln_id", "person_id"]).set_index(["appln_id", "person_id"])["ctry_clean"]
                idx_keys = pd.MultiIndex.from_frame(raw_df[["appln_id", "person_id"]])
                filled = b_map.reindex(idx_keys).to_numpy()
                raw_df["ctry"] = raw_df["ctry"].fillna("").where(raw_df["ctry"].fillna("").str.strip() != "", filled)

        links_df, merged_audit_df = prepare_applicants(raw_df, method=method, groups_map=groups_map)

        comp_links = links_df[links_df["year"] <= last_complete]
        sec_breakdown = (
            comp_links.groupby("type", as_index=False)
            .agg(
                consolidated_applicants=("applicant", "nunique"),
                family_ownership_links=("unit_id", "count"),
                distinct_families=("unit_id", "nunique"),
            )
            .sort_values("distinct_families", ascending=False)
        )

        top_assignees = (
            links_df.groupby(["applicant", "type", "ctry"], dropna=False, as_index=False)
            .agg(
                families_all_years=("unit_id", "nunique"),
                first_year=("year", "min"),
                last_year=("year", "max"),
            )
            .sort_values("families_all_years", ascending=False)
            .head(top_limit)
            .fillna({"ctry": ""})
        )

        links_out = out_dir / "harmonized_applicant_family_links.csv"
        audit_out = out_dir / "merged_subsidiary_variants_audit.csv"
        sec_out = out_dir / "institutional_sector_breakdown.csv"
        top_out = out_dir / "top_200_assignees_for_groups_review.csv"

        links_df.to_csv(links_out, index=False)
        merged_audit_df.to_csv(audit_out, index=False)
        sec_breakdown.to_csv(sec_out, index=False)
        top_assignees.to_csv(top_out, index=False)

        artifacts.extend(
            [
                str(raw_path.relative_to(PROJECT_ROOT)),
                str(links_out.relative_to(PROJECT_ROOT)),
                str(audit_out.relative_to(PROJECT_ROOT)),
                str(sec_out.relative_to(PROJECT_ROOT)),
                str(top_out.relative_to(PROJECT_ROOT)),
            ]
        )
        metrics.update(
            {
                "raw_distinct_psn_names": int(raw_df["psn_name"].nunique()) if not raw_df.empty else 0,
                "consolidated_applicants": int(links_df["applicant"].nunique()) if not links_df.empty else 0,
                "consolidated_firms_company": int(links_df.loc[links_df["type"] == "firm", "applicant"].nunique()) if not links_df.empty else 0,
                "merged_multi_variant_groups": int(merged_audit_df["applicant"].nunique()) if not merged_audit_df.empty else 0,
            }
        )
        tables.extend(
            [
                ("Institutional Sector Breakdown (`psn_sector`, Complete Years)", sec_breakdown, 10),
                ("Top 30 Consolidated Assignees (Review for `config/groups_map.yaml`)", top_assignees.head(30), 30),
                ("Audit of Merged `psn_name` Variants (Top 25)", merged_audit_df.head(25), 25),
            ]
        )

    write_step_feedback_packet(
        STEP2_DIR,
        out_dir,
        run_id=f"STEP2-RUN01-{env_label}",
        script="step2_competitive_landscape/scripts/run_01_applicant_harmonization.py",
        env=env_label,
        parameters={"method": method, "groups_rules": len(groups_map), "last_complete_year": last_complete},
        metrics=metrics,
        artifacts=artifacts,
        tables=tables,
        decision_questions=[
            "Inspect `top_200_assignees_for_groups_review.csv` for split corporate parents/subsidiaries or Chinese/English aliases.",
            "Add verified parent -> regex rules to `config/groups_map.yaml` and re-run `make step2-run01 ENV=PROD CACHE=1` to audit merges.",
            "Once `merged_subsidiary_variants_audit.csv` has zero false-positive merges, launch Step 2 Run 02 (`make step2-run02 ENV=PROD`).",
        ],
        report_filename=f"run_01_{env_label.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
