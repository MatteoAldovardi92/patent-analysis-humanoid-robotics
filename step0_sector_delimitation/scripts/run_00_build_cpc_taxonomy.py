"""Step 0 — Run 00: Build & Verify CPC Taxonomy from Official CPCTitleListYYYYMM.zip.

Input:
    - Official CPCTitleListYYYYMM.zip (default: /tmp/CPCTitleList202608.zip)
    - config/sector.yaml (Query v1.2 class prefixes: B25J, B62D57/032)

Output:
    - config/cpc_taxonomy_verified.yaml (passes `scripts/cpc_tools.py audit-yaml --strict`)
    - step0_sector_delimitation/outputs/run_00_cpc_taxonomy/cpc_verification_report.csv
    - step0_sector_delimitation/outputs/run_00_cpc_taxonomy/feedback_packet.md
    - step0_sector_delimitation/reports/run_00_local_report.md (draft)

Usage:
    python3 step0_sector_delimitation/scripts/run_00_build_cpc_taxonomy.py --download
    python3 step0_sector_delimitation/scripts/run_00_build_cpc_taxonomy.py --zip /tmp/CPCTitleList202608.zip
"""

from __future__ import annotations

import argparse
import shutil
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
    get_class_prefixes,
    load_sector_config,
    write_run_manifest,
)

OFFICIAL_CPC_URL_TEMPLATE = (
    "https://www.cooperativepatentclassification.org/sites/default/files/cpc/bulk/"
    "CPCTitleList{version}.zip"
)


def maybe_download_cpc_zip(zip_path: Path, version: str, download: bool) -> Path:
    """Download the official CPC title list zip with a standard User-Agent if requested and missing."""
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
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, zip_path.open("wb") as out:
        shutil.copyfileobj(resp, out)
    return zip_path


def _infer_main_group(symbol: str) -> str:
    """Infer parent main group (e.g. B62D57/032 -> B62D57/00; subclass B25J -> B25J)."""
    norm = normalize_cpc(symbol)
    if "/" in norm:
        head, _ = norm.split("/", 1)
        return f"{head}/00"
    return norm


def build_verified_taxonomy(
    cpc_dict: dict[str, tuple[int | str, str, str]],
    cfg: dict[str, Any],
    *,
    zip_name: str,
) -> tuple[dict[str, Any], pd.DataFrame, list[str]]:
    """Construct zero-hallucination taxonomy dict and verification DataFrame from config/sector.yaml."""
    prefixes = get_class_prefixes(cfg)
    groups: dict[str, dict[str, Any]] = {}
    report_rows: list[dict[str, Any]] = []
    missing_codes: list[str] = []

    for raw_sym in prefixes:
        sym = normalize_cpc(raw_sym)
        mg = _infer_main_group(sym)

        if mg not in cpc_dict:
            missing_codes.append(mg)
            report_rows.append(
                {
                    "scheme_role": "query_v12_prefix",
                    "main_group": mg,
                    "symbol": sym,
                    "status": "MISSING",
                    "live_level": None,
                    "official_title": "",
                    "lineage": "",
                }
            )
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
                    "scheme_role": "query_v12_prefix",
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
                    }
                )

        report_rows.append(
            {
                "scheme_role": "query_v12_prefix",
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
            "query_version": str(cfg.get("query_version", "v1.2")),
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
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument(
        "--out-yaml",
        default=str(DEFAULT_VERIFIED_TAXONOMY),
        help="Destination path for cpc_taxonomy_verified.yaml.",
    )
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    version = str(cfg.get("cpc_scheme_version", "202608"))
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
                "Verified Query v1.2 CPC Prefixes",
                report_df[["scheme_role", "symbol", "live_level", "official_title"]],
                30,
            )
        ],
        decision_questions=[
            "Confirm Query v1.2 class prefixes (B25J, B62D57/032) match official CPC 2026-08 definitions.",
            "Proceed to Run 01 (`run_01_query_v12_extraction.py --env TEST` -> `--env PROD`) on EPO TIP.",
        ],
        report_filename="run_00_local_report.md",
    )
    print(f"Verified CPC taxonomy written to {out_yaml}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
