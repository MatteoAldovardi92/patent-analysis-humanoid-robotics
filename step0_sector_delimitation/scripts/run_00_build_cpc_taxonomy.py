"""Step 0 — Run 00 (Stage 0A): Build & Verify CPC Taxonomy from Official CPCTitleListYYYYMM.zip.

Input:
    - Official CPCTitleListYYYYMM.zip (default: /tmp/CPCTitleList202608.zip)
    - config/sector_config.yaml

Output:
    - config/cpc_taxonomy_verified.yaml (passes `scripts/cpc_tools.py audit-yaml --strict`)
    - step0_sector_delimitation/outputs/run_00_cpc_taxonomy/cpc_verification_report.csv
    - step0_sector_delimitation/outputs/run_00_cpc_taxonomy/feedback_packet.md
    - step0_sector_delimitation/reports/run_00_local_report.md (draft)

Usage:
    python3 step0_sector_delimitation/scripts/run_00_build_cpc_taxonomy.py --zip /tmp/CPCTitleList202608.zip
"""

from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.cpc_tools import DEFAULT_CPC_ZIP, load_cpc_dictionary, normalize_cpc
from src.step0.config_loader import (
    DEFAULT_SECTOR_CONFIG,
    DEFAULT_VERIFIED_TAXONOMY,
    ensure_run_dir,
    extract_candidate_entries,
    load_sector_config,
    write_run_manifest,
)

OFFICIAL_CPC_URL_TEMPLATE = (
    "https://www.cooperativepatentclassification.org/sites/default/files/cpc/bulk/"
    "CPCTitleList{version}.zip"
)


def maybe_download_cpc_zip(zip_path: Path, version: str, download: bool) -> Path:
    """Download the official CPC title list zip if requested and missing."""
    if zip_path.exists():
        return zip_path
    if not download:
        raise FileNotFoundError(
            f"CPC zip not found at '{zip_path}'.\n"
            f"Either pass --zip /path/to/CPCTitleListYYYYMM.zip, or re-run with --download "
            f"(URL: {OFFICIAL_CPC_URL_TEMPLATE.format(version=version)})."
        )
    url = OFFICIAL_CPC_URL_TEMPLATE.format(version=version)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading official CPC title list from {url} -> {zip_path} ...")
    urllib.request.urlretrieve(url, zip_path)
    return zip_path


def build_verified_taxonomy(
    cpc_dict: dict[str, tuple[int | str, str, str]],
    cfg: dict[str, Any],
    *,
    zip_name: str,
) -> tuple[dict[str, Any], pd.DataFrame, list[str]]:
    """Construct zero-hallucination taxonomy dict and verification DataFrame."""
    entries = extract_candidate_entries(cfg)
    groups: dict[str, dict[str, Any]] = {}
    report_rows: list[dict[str, Any]] = []
    missing_codes: list[str] = []

    for item in entries:
        sym = normalize_cpc(item["symbol"])
        mg = normalize_cpc(item["main_group"])

        if mg not in cpc_dict:
            missing_codes.append(mg)
            continue
        mg_lvl, mg_title, mg_lineage = cpc_dict[mg]
        if mg not in groups:
            groups[mg] = {
                "official_title": mg_title,
                "level": mg_lvl,
                "lineage": mg_lineage,
                "subgroups_level_2": [],
            }

        if sym not in cpc_dict:
            missing_codes.append(sym)
            report_rows.append(
                {
                    "tier": item["tier"],
                    "pillar": item["pillar"],
                    "main_group": mg,
                    "symbol": sym,
                    "status": "MISSING",
                    "live_level": None,
                    "official_title": "",
                    "lineage": "",
                }
            )
            continue

        lvl, title, lineage = cpc_dict[sym]
        if sym != mg:
            existing_syms = {s["symbol"] for s in groups[mg]["subgroups_level_2"]}
            if sym not in existing_syms:
                groups[mg]["subgroups_level_2"].append(
                    {
                        "symbol": sym,
                        "level": lvl,
                        "description": title,
                        "lineage": lineage,
                        "tier": item["tier"],
                        "pillar": item["pillar"],
                        "note": item["note"],
                    }
                )

        report_rows.append(
            {
                "tier": item["tier"],
                "pillar": item["pillar"],
                "main_group": mg,
                "symbol": sym,
                "status": "VERIFIED",
                "live_level": lvl,
                "official_title": title,
                "lineage": lineage,
            }
        )

    taxonomy = {
        "metadata": {
            "source_zip": zip_name,
            "total_dictionary_symbols": len(cpc_dict),
            "verified_main_groups": len(groups),
            "verified_candidate_symbols": sum(1 for r in report_rows if r["status"] == "VERIFIED"),
            "status": "verified_against_live_cpc_zip",
        },
        "groups": groups,
    }
    return taxonomy, pd.DataFrame(report_rows), sorted(set(missing_codes))


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0 Run 00: Build verified CPC taxonomy YAML.")
    parser.add_argument("--zip", default=DEFAULT_CPC_ZIP, help="Path to CPCTitleListYYYYMM.zip.")
    parser.add_argument("--download", action="store_true", help="Download CPCTitleList zip if absent.")
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to sector_config.yaml.")
    parser.add_argument(
        "--out-yaml",
        default=str(DEFAULT_VERIFIED_TAXONOMY),
        help="Destination path for cpc_taxonomy_verified.yaml.",
    )
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    version = str(cfg.get("metadata", {}).get("cpc_scheme_version", "202608"))
    zip_path = maybe_download_cpc_zip(Path(args.zip), version=version, download=args.download)

    print(f"Loading official CPC dictionary from {zip_path} ...")
    cpc_dict = load_cpc_dictionary(zip_path)
    print(f"Loaded {len(cpc_dict):,} official CPC symbols.")

    taxonomy, report_df, missing = build_verified_taxonomy(cpc_dict, cfg, zip_name=zip_path.name)

    out_dir = ensure_run_dir("run_00_cpc_taxonomy")
    report_path = out_dir / "cpc_verification_report.csv"
    report_df.to_csv(report_path, index=False)

    if missing:
        print(f"ERROR: {len(missing)} CPC symbol(s) missing from {zip_path.name}: {missing}", file=sys.stderr)
        print(f"Inspect {report_path} and fix config/sector_config.yaml before proceeding.", file=sys.stderr)
        return 1

    out_yaml = Path(args.out_yaml)
    out_yaml.parent.mkdir(parents=True, exist_ok=True)
    with out_yaml.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(taxonomy, handle, sort_keys=False, allow_unicode=True, width=110)

    metrics = {
        "dictionary_symbols": len(cpc_dict),
        "verified_main_groups": taxonomy["metadata"]["verified_main_groups"],
        "verified_candidate_symbols": taxonomy["metadata"]["verified_candidate_symbols"],
        "missing_symbols": 0,
    }
    write_run_manifest(
        out_dir,
        run_id="STEP0-RUN00",
        script="step0_sector_delimitation/scripts/run_00_build_cpc_taxonomy.py",
        env="LOCAL",
        parameters={"cpc_zip": str(zip_path), "sector_config": str(args.config)},
        metrics=metrics,
        artifacts=[str(out_yaml.relative_to(PROJECT_ROOT)), str(report_path.relative_to(PROJECT_ROOT))],
        tables=[
            (
                "Verified Candidate CPC Prefixes",
                report_df[["tier", "pillar", "symbol", "live_level", "official_title"]],
                50,
            )
        ],
        decision_questions=[
            "Confirm all verified official CPC titles match the intended Electrolux H1/H2 pillars.",
            "Decide if any additional candidate subgroups from CPCTitleList should be added before Run 01.",
            "Approve launching Run 01 on PATSTAT TEST first, then PROD.",
        ],
        report_filename="run_00_local_report.md",
    )
    print(f"Verified CPC taxonomy written to {out_yaml}")
    print(
        "Next step: review feedback_packet.md, then run "
        "`python3 step0_sector_delimitation/scripts/run_01_cpc_scoping_and_sieve.py --env TEST` on TIP."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
