"""Step 0 — Run 01: Query v1.2 Extraction (CPC UNION IPC), Seed Recall, Sanity Checks & 100-Family Validation Sample.

Aligned with `config/sector.yaml` (Query v1.2: B25J / B62D57/032 across CPC + IPC intersected
with baseline + extra_included humanoid keywords).

Outputs (under `step0_sector_delimitation/outputs/run_01_query_v12/<env>/`):
    - v12_families.csv                (DOCDB family table with priority_year, found_by, truncated)
    - seed_recall_report.csv          (15 hand-picked Google Patents seeds: strict core & broad recall)
    - missed_seed_diagnostics.json    (CPC, IPC, matched keywords & abstract preview for missed seeds)
    - top_applicants.csv              (Top 30 corporate/institutional applicants)
    - known_players_check.csv         (13 known humanoid players + Chinese aliases)
    - validation_sample_to_label.csv  (100 random families with title, abstract, publn link & blank label columns)
    - feedback_packet.md & run_manifest.json

Usage:
    python3 step0_sector_delimitation/scripts/run_01_query_v12_extraction.py --env TEST
    python3 step0_sector_delimitation/scripts/run_01_query_v12_extraction.py --env PROD
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.step0.config_loader import (
    DEFAULT_SECTOR_CONFIG,
    ensure_run_dir,
    get_active_keywords,
    get_class_prefixes,
    load_sector_config,
    write_run_manifest,
)
from src.step0.patstat_queries import (
    block_keyword_only,
    build_v12_family_table,
    check_seed_recall,
    connect_patstat,
    diagnose_family,
    fetch_family_texts_for_ids,
    known_players_for_families,
    top_applicants_for_families,
    v12_sector_family_subquery,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0 Run 01: Query v1.2 extraction & validation sample.")
    parser.add_argument("--env", default="TEST", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument(
        "--no-strict-pi",
        action="store_true",
        help="Disable ipr_type == 'PI' filter (only for Utility Model inflation comparison).",
    )
    parser.add_argument(
        "--skip-keyword-only",
        action="store_true",
        help="Skip the optional class-free keyword-only diagnostic query.",
    )
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    prefixes = get_class_prefixes(cfg)
    keywords = get_active_keywords(cfg)
    years = cfg["years"]
    year_min = int(years["min"])
    year_max = int(years["max"])
    truncated_from = int(years["truncated_from"])
    strict_pi = False if args.no_strict_pi else bool(cfg.get("strict_pi", True))

    env = args.env.upper()
    out_dir = ensure_run_dir("run_01_query_v12", env=env)

    print(f"Connecting to PATSTAT ({env}) | strict_pi={strict_pi} ...")
    patstat, db = connect_patstat(env=env)

    # 1. Query v1.2 family table (CPC UNION IPC)
    families_df, branch_summary = build_v12_family_table(
        patstat,
        db,
        prefixes=prefixes,
        keywords=keywords,
        year_min=year_min,
        year_max=year_max,
        truncated_from=truncated_from,
        strict_pi=strict_pi,
    )
    fams_path = out_dir / "v12_families.csv"
    families_df.to_csv(fams_path, index=False)
    retrieved_set = set(families_df["docdb_family_id"].astype(int))
    print(f"Query v1.2 retrieved {len(families_df):,} families in {year_min}-{year_max} ({branch_summary})")

    # 2. 15-seed recall & missed-seed diagnostics
    seed_df, seed_summary = check_seed_recall(db, cfg["seeds"], retrieved_set)
    seed_path = out_dir / "seed_recall_report.csv"
    seed_df.to_csv(seed_path, index=False)

    missed_diags = []
    for _, row in seed_df[seed_df["in_patstat"] & ~seed_df["found"]].iterrows():
        diag = diagnose_family(db, int(row["docdb_family_id"]), prefixes=prefixes, keywords=keywords)
        diag["seed"] = row["seed"]
        diag["label"] = row["label"]
        missed_diags.append(diag)
    missed_path = out_dir / "missed_seed_diagnostics.json"
    missed_path.write_text(json.dumps(missed_diags, indent=2), encoding="utf-8")

    # 3. Top applicants & known humanoid players sanity check
    sector_subq = v12_sector_family_subquery(db, prefixes, keywords, strict_pi=strict_pi)
    top_app_df = top_applicants_for_families(patstat, db, sector_subq, limit=30, strict_pi=strict_pi)
    top_app_path = out_dir / "top_applicants.csv"
    top_app_df.to_csv(top_app_path, index=False)

    player_terms = list(cfg["known_players"])
    for alias_terms in (cfg.get("known_player_aliases") or {}).values():
        player_terms.extend(alias_terms)
    known_series = known_players_for_families(patstat, db, sector_subq, player_terms, strict_pi=strict_pi)
    known_df = known_series.reset_index().rename(columns={"index": "player"})
    known_path = out_dir / "known_players_check.csv"
    known_df.to_csv(known_path, index=False)

    # 4. Optional class-free keyword-only diagnostic
    kw_only_count = None
    if not args.skip_keyword_only:
        kw_fams = patstat.df(block_keyword_only(db, keywords, strict_pi=strict_pi))
        kw_only_count = int(kw_fams["docdb_family_id"].nunique())

    # 5. Draw 100-family validation sample with titles, abstracts & representative publication numbers
    val_cfg = cfg["validation"]
    sample_n = min(int(val_cfg.get("sample_size", 100)), len(families_df))
    seed = int(val_cfg.get("random_seed", 42))
    sample_base = families_df.sample(n=sample_n, random_state=seed).reset_index(drop=True)
    text_df = fetch_family_texts_for_ids(patstat, db, sample_base["docdb_family_id"].tolist(), strict_pi=strict_pi)
    val_sample = sample_base.merge(text_df, on="docdb_family_id", how="left")
    val_sample["google_patents_url"] = val_sample.apply(
        lambda r: (
            f"https://patents.google.com/patent/{r['publn_auth']}{r['publn_nr']}{r['publn_kind'] or ''}/en"
            if pd.notna(r.get("publn_auth")) and pd.notna(r.get("publn_nr"))
            else ""
        ),
        axis=1,
    )
    val_sample["label_1"] = ""
    val_sample["label_2"] = ""
    val_sample["final_label"] = ""
    val_sample["notes"] = ""
    val_path = out_dir / "validation_sample_to_label.csv"
    val_sample.to_csv(val_path, index=False)

    metrics = {
        **branch_summary,
        "seed_recall_strict_core": seed_summary["strict_core"],
        "seed_recall_broad_all": seed_summary["broad_all"],
        "seeds_not_in_patstat": seed_summary["not_in_patstat"],
        "validation_sample_rows": len(val_sample),
    }
    if kw_only_count is not None:
        metrics["keyword_only_families_all_classes"] = kw_only_count

    write_run_manifest(
        out_dir,
        run_id=f"STEP0-RUN01-{env}",
        script="step0_sector_delimitation/scripts/run_01_query_v12_extraction.py",
        env=env,
        parameters={
            "prefixes": prefixes,
            "keywords": keywords,
            "year_min": year_min,
            "year_max": year_max,
            "truncated_from": truncated_from,
            "strict_pi": strict_pi,
        },
        metrics=metrics,
        artifacts=[
            str(fams_path.relative_to(PROJECT_ROOT)),
            str(seed_path.relative_to(PROJECT_ROOT)),
            str(missed_path.relative_to(PROJECT_ROOT)),
            str(top_app_path.relative_to(PROJECT_ROOT)),
            str(known_path.relative_to(PROJECT_ROOT)),
            str(val_path.relative_to(PROJECT_ROOT)),
        ],
        tables=[
            ("15-Seed Recall Report", seed_df, 20),
            ("Known Humanoid Players Check", known_df, 25),
            ("Top 20 Applicants", top_app_df, 20),
        ],
        decision_questions=[
            "Review 15-seed recall and missed-seed diagnostics (e.g., Agility Robotics / Sony ZMP).",
            "Distribute `validation_sample_to_label.csv` across the 5-package double-blind split (`make label`).",
            "After manual gold-set labelling & adjudication (`make eval-labels`), launch Run 03 Semantic Search.",
        ],
        report_filename=f"run_01_{env.lower()}_report.md",
    )
    print(f"Done. Validation sample ready at: {val_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
