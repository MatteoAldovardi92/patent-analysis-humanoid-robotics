"""Step 0 — Run 04: Semantic Residual Precision Audit (Wilson CI) & Master Cohort Freeze.

Evaluates the manually labelled 30-family Semantic Residual audit CSV (`core` / `borderline` / `no`),
computes strict (`core`) and broad (`core + borderline`) precision with 95% Wilson confidence
intervals, and freezes the final Step 0 master cohort:
    - `v2_hybrid`: Query v1.2 UNION Semantic Residual (recommended if broad precision >= 75%-80%)
    - `v12_only`:  Query v1.2 alone (if Semantic Residual precision is below threshold)

Output:
    - step0_sector_delimitation/outputs/frozen/<env>/step0_master_families.csv
    - step0_sector_delimitation/outputs/run_04_freeze/<env>/feedback_packet.md & run_manifest.json

Usage:
    python3 step0_sector_delimitation/scripts/run_04_residual_audit_and_freeze.py \
        --env PROD --strategy v2_hybrid \
        --residual-labeled step0_sector_delimitation/outputs/run_03_semantic_residual/prod/semantic_residual_to_label.csv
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
    resolve_gold_label,
    wilson_ci,
    write_run_manifest,
)


def summarize_residual_audit(df: pd.DataFrame) -> dict[str, float | int]:
    """Compute strict & broad precision and 95% Wilson CIs on labelled Semantic Residual rows."""
    labels = df.apply(resolve_gold_label, axis=1)
    valid = labels[labels != ""]
    n = int(len(valid))
    n_core = int((valid == "core").sum())
    n_border = int((valid == "borderline").sum())
    n_no = int((valid == "no").sum())
    n_broad = n_core + n_border

    p_strict, lo_s, hi_s = wilson_ci(n_core, n)
    p_broad, lo_b, hi_b = wilson_ci(n_broad, n)
    return {
        "n_labelled": n,
        "n_core": n_core,
        "n_borderline": n_border,
        "n_no": n_no,
        "strict_precision": round(p_strict, 4),
        "strict_ci_low": round(lo_s, 4),
        "strict_ci_high": round(hi_s, 4),
        "broad_precision": round(p_broad, 4),
        "broad_ci_low": round(lo_b, 4),
        "broad_ci_high": round(hi_b, 4),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0 Run 04: Audit Semantic Residual & freeze Step 0 cohort.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument(
        "--strategy",
        default=None,
        choices=["v12_only", "v2_hybrid"],
        help="Override freeze_strategy from config/sector.yaml.",
    )
    parser.add_argument(
        "--residual-labeled",
        default=None,
        help="Optional path to labelled semantic_residual_to_label.csv for precision/Wilson CI audit.",
    )
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    env = args.env.upper()
    strategy = args.strategy or str(cfg["semantic_search"].get("freeze_strategy", "v2_hybrid"))

    run01_dir = ensure_run_dir("run_01_query_v12", env=env)
    run03_dir = ensure_run_dir("run_03_semantic_residual", env=env)
    v12_path = run01_dir / "v12_families.csv"
    if not v12_path.exists():
        raise FileNotFoundError(f"Missing {v12_path}. Run Run 01 first.")

    v12_df = pd.read_csv(v12_path)
    v12_df["source_block"] = "query_v12"

    audit_metrics: dict[str, float | int] = {}
    if args.residual_labeled:
        res_lab_df = pd.read_csv(args.residual_labeled, dtype=str, keep_default_na=False)
        audit_metrics = summarize_residual_audit(res_lab_df)

    if strategy == "v2_hybrid":
        res_path = run03_dir / "semantic_residual_families.csv"
        if not res_path.exists():
            raise FileNotFoundError(f"Missing {res_path}. Run Run 03 on {env} first, or use --strategy v12_only.")
        res_df = pd.read_csv(res_path)
        res_part = pd.DataFrame(
            {
                "docdb_family_id": res_df["docdb_family_id"].astype(int),
                "priority_year": res_df["priority_year"],
                "found_by": "semantic_residual",
                "truncated": res_df["priority_year"] >= int(cfg["years"]["truncated_from"]),
                "source_block": "semantic_residual",
            }
        )
        master_df = (
            pd.concat([v12_df, res_part], ignore_index=True)
            .drop_duplicates(subset=["docdb_family_id"], keep="first")
            .reset_index(drop=True)
        )
    else:
        master_df = v12_df.copy()

    frozen_dir = ensure_run_dir("frozen", env=env)
    master_path = frozen_dir / "step0_master_families.csv"
    master_df.to_csv(master_path, index=False)

    out_dir = ensure_run_dir("run_04_freeze", env=env)
    block_counts = master_df["source_block"].value_counts().reset_index()
    block_counts.columns = ["source_block", "families"]

    metrics = {
        "freeze_strategy": strategy,
        "master_families": len(master_df),
        "v12_families": int((master_df["source_block"] == "query_v12").sum()),
        "semantic_residual_added": int((master_df["source_block"] == "semantic_residual").sum()),
        **audit_metrics,
    }
    write_run_manifest(
        out_dir,
        run_id=f"STEP0-RUN04-{env}",
        script="step0_sector_delimitation/scripts/run_04_residual_audit_and_freeze.py",
        env=env,
        parameters={"strategy": strategy, "residual_labeled": str(args.residual_labeled or "")},
        metrics=metrics,
        artifacts=[str(master_path.relative_to(PROJECT_ROOT))],
        tables=[("Frozen Master Cohort Composition", block_counts, 10)],
        decision_questions=[
            "Confirm final Step 0 master cohort size and residual precision Wilson CI.",
            "Sign off Gate 0 in PROGRESS_BOARD.md and transition to Step 1.",
        ],
        report_filename=f"run_04_{env.lower()}_freeze_report.md",
    )
    print(f"Frozen Step 0 master cohort ({len(master_df):,} families) written to {master_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
