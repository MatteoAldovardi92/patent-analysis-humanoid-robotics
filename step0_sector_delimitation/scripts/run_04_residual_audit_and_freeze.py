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
import math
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


def summarize_stratified_precision(
    strata: list[tuple[str, int, dict[str, float | int]]],
    z: float = 1.959963984540054,
) -> dict[str, float | int]:
    """Combine stratum-level audit summaries with exact population weights ``N_h / N``."""
    valid_strata = [(name, N_h, s) for name, N_h, s in strata if N_h > 0 and int(s.get("n_labelled", 0)) > 0]
    total_N = sum(N_h for _, N_h, _ in valid_strata)
    if total_N <= 0:
        return {}

    def _combine(key: str) -> tuple[float, float, float]:
        est = 0.0
        var = 0.0
        for _, N_h, s in valid_strata:
            w = N_h / total_N
            p_h = float(s[key])
            n_h = int(s["n_labelled"])
            est += w * p_h
            var += (w * w) * (p_h * (1.0 - p_h) / max(n_h, 1))
        se = math.sqrt(var)
        return est, max(0.0, est - z * se), min(1.0, est + z * se)

    p_s, lo_s, hi_s = _combine("strict_precision")
    p_b, lo_b, hi_b = _combine("broad_precision")
    return {
        "stratified_population_N": int(total_N),
        "stratified_strict_precision": round(p_s, 4),
        "stratified_strict_ci_low": round(lo_s, 4),
        "stratified_strict_ci_high": round(hi_s, 4),
        "stratified_broad_precision": round(p_b, 4),
        "stratified_broad_ci_low": round(lo_b, 4),
        "stratified_broad_ci_high": round(hi_b, 4),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0 Run 04: Audit Query v2.0 delta & Semantic Residual, then freeze Step 0 cohort.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument(
        "--strategy",
        default=None,
        choices=["v12_only", "v20_only", "v2_hybrid"],
        help="Override freeze_strategy from config/sector.yaml (v20_only / v12_only = Boolean only; v2_hybrid = Boolean U Residual).",
    )
    parser.add_argument(
        "--gold-labeled",
        default=str(PROJECT_ROOT / "step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo_v2_texts.csv"),
        help="Optional path to labelled 100-family baseline gold set for stratified precision.",
    )
    parser.add_argument(
        "--delta-labeled",
        default=None,
        help="Optional path to labelled Query v2.0 delta audit CSV (delta_v20_to_label.csv).",
    )
    parser.add_argument(
        "--residual-labeled",
        default=None,
        help="Optional path to labelled semantic_residual_to_label.csv for precision/Wilson CI audit.",
    )
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    query_version = str(cfg.get("query_version", "v1.2"))
    env = args.env.upper()
    strategy = args.strategy or str(cfg["semantic_search"].get("freeze_strategy", "v2_hybrid"))

    run01_dir = ensure_run_dir("run_01_query_v12", env=env)
    run03_dir = ensure_run_dir("run_03_semantic_residual", env=env)
    v12_path = run01_dir / "v12_families.csv"
    if not v12_path.exists():
        raise FileNotFoundError(f"Missing {v12_path}. Run Run 01 first.")

    v12_df = pd.read_csv(v12_path)
    if "query_block" in v12_df.columns:
        v12_df["source_block"] = v12_df["query_block"].map(
            lambda b: "query_v12_baseline" if str(b) == "v12_baseline" else "query_v20_delta"
        )
    else:
        v12_df["source_block"] = "query_v12"

    audit_metrics: dict[str, float | int] = {}
    strata: list[tuple[str, int, dict[str, float | int]]] = []
    n_base = int((v12_df["source_block"].isin(["query_v12", "query_v12_baseline"])).sum())
    n_delta = int((v12_df["source_block"] == "query_v20_delta").sum())

    if args.gold_labeled and Path(args.gold_labeled).exists():
        gold_df = pd.read_csv(args.gold_labeled, dtype=str, keep_default_na=False)
        gold_audit = summarize_residual_audit(gold_df)
        strata.append(("v12_baseline", n_base, gold_audit))
        audit_metrics.update({f"gold_{k}": v for k, v in gold_audit.items()})

    if args.delta_labeled:
        delta_lab_df = pd.read_csv(args.delta_labeled, dtype=str, keep_default_na=False)
        delta_audit = summarize_residual_audit(delta_lab_df)
        strata.append(("v20_delta", n_delta, delta_audit))
        audit_metrics.update({f"delta_{k}": v for k, v in delta_audit.items()})

    res_audit: dict[str, float | int] = {}
    if args.residual_labeled:
        res_lab_df = pd.read_csv(args.residual_labeled, dtype=str, keep_default_na=False)
        res_audit = summarize_residual_audit(res_lab_df)
        audit_metrics.update(res_audit)

    if strategy == "v2_hybrid":
        res_path = run03_dir / "semantic_residual_families.csv"
        if not res_path.exists():
            raise FileNotFoundError(f"Missing {res_path}. Run Run 03 on {env} first, or use --strategy v20_only.")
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
        n_res_added = int((master_df["source_block"] == "semantic_residual").sum())
        if res_audit:
            strata.append(("semantic_residual", n_res_added, res_audit))
    else:
        master_df = v12_df.copy()

    stratified_metrics = summarize_stratified_precision(strata)

    frozen_dir = ensure_run_dir("frozen", env=env)
    master_path = frozen_dir / "step0_master_families.csv"
    master_df.to_csv(master_path, index=False)

    out_dir = ensure_run_dir("run_04_freeze", env=env)
    block_counts = master_df["source_block"].value_counts().reset_index()
    block_counts.columns = ["source_block", "families"]

    metrics = {
        "query_version": query_version,
        "freeze_strategy": strategy,
        "master_families": len(master_df),
        "v12_baseline_families": n_base,
        "v20_delta_families": n_delta,
        "semantic_residual_added": int((master_df["source_block"] == "semantic_residual").sum()),
        **audit_metrics,
        **stratified_metrics,
    }
    write_run_manifest(
        out_dir,
        run_id=f"STEP0-RUN04-{env}",
        script="step0_sector_delimitation/scripts/run_04_residual_audit_and_freeze.py",
        env=env,
        parameters={
            "query_version": query_version,
            "strategy": strategy,
            "gold_labeled": str(args.gold_labeled or ""),
            "delta_labeled": str(args.delta_labeled or ""),
            "residual_labeled": str(args.residual_labeled or ""),
        },
        metrics=metrics,
        artifacts=[str(master_path.relative_to(PROJECT_ROOT))],
        tables=[("Frozen Master Cohort Composition", block_counts, 10)],
        decision_questions=[
            "Confirm final Step 0 V2 master cohort size, stratified precision, and residual Wilson CI vs. frozen V1 (3,801 families).",
            "Sign off Gate 0 V2 in PROGRESS_BOARD.md before deciding whether to cascade into Steps 1–5.",
        ],
        report_filename=f"run_04_{env.lower()}_freeze_report.md",
    )
    print(f"Frozen Step 0 master cohort ({len(master_df):,} families) written to {master_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
