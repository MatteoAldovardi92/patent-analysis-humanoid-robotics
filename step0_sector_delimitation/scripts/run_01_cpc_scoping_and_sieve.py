"""Step 0 — Run 01 (Stage 0B): Empirical CPC Scoping, Volume Profiling & Boundary Audit on PATSTAT.

Builds on:
    - Run 00 (`config/cpc_taxonomy_verified.yaml`) and `config/sector_config.yaml`.

Outputs (under `step0_sector_delimitation/outputs/run_01_cpc_scoping/<env>/`):
    - cpc_prefix_counts.csv (unconditional vs. AND-keyword family/application counts)
    - cpc_prefix_samples.csv (random titles & abstracts per prefix for precision inspection)
    - boundary_overlap_summary.csv (cross-prefix overlap counts for boundary exclusions)
    - feedback_packet.md (decision-ready Markdown digest for collaborative review)
    - step0_sector_delimitation/reports/run_01_<env>_report.md (draft)

Usage:
    python3 step0_sector_delimitation/scripts/run_01_cpc_scoping_and_sieve.py --env TEST --sample-per-prefix 15
    python3 step0_sector_delimitation/scripts/run_01_cpc_scoping_and_sieve.py --env PROD --sample-per-prefix 20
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
    DEFAULT_VERIFIED_TAXONOMY,
    ensure_run_dir,
    extract_candidate_entries,
    load_sector_config,
    load_verified_taxonomy,
    write_run_manifest,
)
from src.step0.patstat_queries import (
    connect_patstat,
    count_prefix_pair_overlap,
    count_prefix_volume,
    sample_prefix_families,
)

BOUNDARY_OVERLAP_PAIRS = [
    ("B25J9/0006", "A61H3/00"),
    ("B62D57/032", "B62D57/024"),
    ("B62D57/032", "B62D57/028"),
    ("B25J15/0009", "B25J15/06"),
    ("B25J9/0003", "B25J11/008"),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0 Run 01: PATSTAT CPC scoping & precision sampling.")
    parser.add_argument("--env", choices=["TEST", "PROD"], default="TEST", help="PATSTAT environment.")
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to sector_config.yaml.")
    parser.add_argument(
        "--taxonomy",
        default=str(DEFAULT_VERIFIED_TAXONOMY),
        help="Path to cpc_taxonomy_verified.yaml produced by Run 00.",
    )
    parser.add_argument(
        "--skip-taxonomy-check",
        action="store_true",
        help="Allow running on TIP even if Run 00 verified taxonomy YAML has not been generated yet.",
    )
    parser.add_argument("--sample-per-prefix", type=int, default=15, help="Families sampled per prefix.")
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    if not args.skip_taxonomy_check:
        load_verified_taxonomy(args.taxonomy)

    year_min = int(cfg["time_window"]["year_min"])
    year_max = int(cfg["time_window"]["year_max"])
    keywords = list(cfg["lexical_anchors"]["humanoid_core"])
    candidates = extract_candidate_entries(cfg)

    print(f"Connecting to PATSTAT ({args.env}) for window {year_min}..{year_max} ...")
    bundle = connect_patstat(env=args.env)

    count_rows: list[dict[str, object]] = []
    sample_frames: list[pd.DataFrame] = []

    for idx, item in enumerate(candidates, start=1):
        sym = item["symbol"]
        tier = item["tier"]
        print(f"[{idx:02d}/{len(candidates):02d}] Profiling {sym} ({tier}) ...")

        n_app_all, n_fam_all = count_prefix_volume(
            bundle, sym, year_min=year_min, year_max=year_max, keywords=None
        )
        n_app_kw, n_fam_kw = count_prefix_volume(
            bundle, sym, year_min=year_min, year_max=year_max, keywords=keywords
        )
        kw_share = (n_fam_kw / n_fam_all) if n_fam_all > 0 else 0.0

        count_rows.append(
            {
                "tier": tier,
                "pillar": item["pillar"],
                "cpc_prefix": sym,
                "n_applns_unconditional": n_app_all,
                "n_families_unconditional": n_fam_all,
                "n_applns_with_kw": n_app_kw,
                "n_families_with_kw": n_fam_kw,
                "kw_family_share": round(kw_share, 4),
                "note": item["note"],
            }
        )

        sample_kw = keywords if tier == "tier2_with_keywords" else None
        samp = sample_prefix_families(
            bundle,
            sym,
            year_min=year_min,
            year_max=year_max,
            limit=args.sample_per_prefix,
            keywords=sample_kw,
        )
        if not samp.empty:
            samp.insert(1, "tier", tier)
            samp.insert(2, "pillar", item["pillar"])
            sample_frames.append(samp)

    overlap_rows = []
    for pref_a, pref_b in BOUNDARY_OVERLAP_PAIRS:
        n_ov = count_prefix_pair_overlap(bundle, pref_a, pref_b, year_min=year_min, year_max=year_max)
        overlap_rows.append({"prefix_a": pref_a, "prefix_b": pref_b, "overlap_docdb_families": n_ov})

    out_dir = ensure_run_dir("run_01_cpc_scoping", env=args.env)
    counts_df = pd.DataFrame(count_rows)
    samples_df = pd.concat(sample_frames, ignore_index=True) if sample_frames else pd.DataFrame()
    overlaps_df = pd.DataFrame(overlap_rows)

    counts_path = out_dir / "cpc_prefix_counts.csv"
    samples_path = out_dir / "cpc_prefix_samples.csv"
    overlaps_path = out_dir / "boundary_overlap_summary.csv"

    counts_df.to_csv(counts_path, index=False)
    samples_df.to_csv(samples_path, index=False)
    overlaps_df.to_csv(overlaps_path, index=False)

    # Compact inline preview of 2 sample titles per prefix for immediate feedback review
    preview_samples = (
        samples_df.groupby("cpc_prefix", group_keys=False)
        .head(2)[["cpc_prefix", "tier", "docdb_family_id", "earliest_filing_year", "appln_title"]]
        if not samples_df.empty
        else pd.DataFrame()
    )

    print("\nCPC Prefix Volume Profile:")
    print(
        counts_df[
            ["tier", "cpc_prefix", "n_families_unconditional", "n_families_with_kw", "kw_family_share"]
        ].to_string(index=False)
    )

    write_run_manifest(
        out_dir,
        run_id=f"STEP0-RUN01-{args.env}",
        script="step0_sector_delimitation/scripts/run_01_cpc_scoping_and_sieve.py",
        env=args.env,
        parameters={
            "year_min": year_min,
            "year_max": year_max,
            "n_prefixes": len(candidates),
            "sample_per_prefix": args.sample_per_prefix,
        },
        metrics={
            "prefixes_profiled": len(counts_df),
            "nonzero_prefixes": int((counts_df["n_families_unconditional"] > 0).sum()),
            "sampled_rows": len(samples_df),
        },
        artifacts=[
            str(counts_path.relative_to(PROJECT_ROOT)),
            str(samples_path.relative_to(PROJECT_ROOT)),
            str(overlaps_path.relative_to(PROJECT_ROOT)),
        ],
        tables=[
            (
                "CPC Prefix Volumes (Unconditional vs. AND Keywords)",
                counts_df[
                    [
                        "tier",
                        "pillar",
                        "cpc_prefix",
                        "n_families_unconditional",
                        "n_families_with_kw",
                        "kw_family_share",
                    ]
                ],
                50,
            ),
            ("Boundary Overlap Summary", overlaps_df, 20),
            ("Sample Titles Preview (2 per Prefix)", preview_samples, 60),
        ],
        decision_questions=[
            "Which Tier 1 candidates are clean enough to remain unconditional vs. demoted to Tier 2 (AND keywords)?",
            "Should any boundary codes (e.g., A61H3/00, B62D57/024, B25J15/06) be added to `exclude_cpc_prefixes`?",
            "Should `B25J9/0006` (Exoskeletons) be included in Tier 2 or excluded due to medical rehab overlap?",
            "Are any keywords in `lexical_anchors.humanoid_core` too noisy or missing obvious synonyms?",
        ],
        report_filename=f"run_01_{args.env.lower()}_report.md",
    )
    print(
        f"Feedback packet saved to {(out_dir / 'feedback_packet.md').relative_to(PROJECT_ROOT)}.\n"
        "Bring it back for collaborative review to lock Tier 1 / Tier 2 / exclusions before Run 02."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
