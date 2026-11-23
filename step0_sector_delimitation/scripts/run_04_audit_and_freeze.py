"""Step 0 — Run 04 (Stage 0E): 100-Family Manual Precision/Recall/F1 Audit & Master Cohort Freeze.

Builds on:
    - Run 02 (`step0_sector_delimitation/outputs/run_02_query_a/<env>/query_a_families.csv`)
    - Run 03 (`step0_sector_delimitation/outputs/run_03_query_b/<env>/query_b_ranked.csv`)

Two-mode workflow (following Lecture 15 & T21 [cell 57]):
    Mode 1 (`--mode sample`):
        Builds `Query A | Query B`, draws a reproducible stratified sample of `100` DOCDB families
        across `A_and_B`, `A_only`, and `B_only_residual`, and writes `audit_100_families_to_label.csv`
        plus `feedback_packet.md`.

    Mode 2 (`--mode freeze`):
        Reads `audit_100_families_labeled.csv`, computes Precision, Recall, and F1 for `A`, `B`,
        `A | B`, and `A & B`, freezes `step0_sector_delimitation/outputs/frozen/<env>/step0_master_*.csv`,
        and writes the final Gate 0 `feedback_packet.md` + report draft.

Usage:
    python3 step0_sector_delimitation/scripts/run_04_audit_and_freeze.py --env PROD --mode sample
    python3 step0_sector_delimitation/scripts/run_04_audit_and_freeze.py --env PROD --mode freeze --propagate-b-only
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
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


def evaluate_query(selected: np.ndarray, truth: np.ndarray) -> dict[str, float | int]:
    """Compute Precision, Recall, and F1 for binary selection mask vs ground truth (T21 [cell 57])."""
    sel = np.asarray(selected, dtype=bool)
    tru = np.asarray(truth, dtype=bool)
    tp = int((sel & tru).sum())
    n_sel = int(sel.sum())
    n_tru = int(tru.sum())
    precision = tp / n_sel if n_sel > 0 else 0.0
    recall = tp / n_tru if n_tru > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return {
        "selected": n_sel,
        "true_positives": tp,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def build_union_pool(qa_df: pd.DataFrame, qb_df: pd.DataFrame) -> pd.DataFrame:
    """Merge Query A families and Query B top-k families into a single deduplicated table."""
    qa_cols = ["docdb_family_id", "earliest_filing_year", "appln_title", "appln_abstract"]
    qa_sub = qa_df[[c for c in qa_cols if c in qa_df.columns]].copy()
    qa_sub["in_query_a"] = True

    qb_sel = qb_df[qb_df["in_sbert_topk"]].copy() if "in_sbert_topk" in qb_df.columns else qb_df.iloc[0:0].copy()
    qb_cols = ["docdb_family_id", "earliest_filing_year", "appln_title", "appln_abstract", "query_b_score"]
    qb_sub = qb_sel[[c for c in qb_cols if c in qb_sel.columns]].copy()
    qb_sub["in_query_b"] = True

    merged = pd.merge(
        qa_sub,
        qb_sub,
        on="docdb_family_id",
        how="outer",
        suffixes=("_a", "_b"),
    )
    merged["in_query_a"] = merged["in_query_a"].eq(True)
    merged["in_query_b"] = merged["in_query_b"].eq(True)

    for col in ("earliest_filing_year", "appln_title", "appln_abstract"):
        col_a, col_b = f"{col}_a", f"{col}_b"
        if col_a in merged.columns and col_b in merged.columns:
            merged[col] = merged[col_a].combine_first(merged[col_b])
            merged = merged.drop(columns=[col_a, col_b])

    def _stratum(row: pd.Series) -> str:
        if row["in_query_a"] and row["in_query_b"]:
            return "A_and_B"
        if row["in_query_a"]:
            return "A_only"
        return "B_only_residual"

    merged["stratum"] = merged.apply(_stratum, axis=1)
    return merged.sort_values(by=["stratum", "docdb_family_id"]).reset_index(drop=True)


def draw_stratified_sample(union_df: pd.DataFrame, sample_size: int, random_state: int) -> pd.DataFrame:
    """Draw up to ``sample_size`` families proportionally across A&B, A-only, and B-only strata."""
    if len(union_df) <= sample_size:
        sample = union_df.copy()
    else:
        rng = np.random.default_rng(random_state)
        parts: list[pd.DataFrame] = []
        counts = union_df["stratum"].value_counts()
        remaining = sample_size
        strata = list(counts.index)

        for idx, stratum in enumerate(strata):
            grp = union_df[union_df["stratum"] == stratum]
            if idx == len(strata) - 1:
                take = min(len(grp), remaining)
            else:
                prop = max(1, int(round(sample_size * len(grp) / len(union_df))))
                take = min(len(grp), prop, remaining)
            chosen = rng.choice(grp.index.to_numpy(), size=take, replace=False)
            parts.append(union_df.loc[chosen])
            remaining -= take
        sample = pd.concat(parts, ignore_index=True)

    sample = sample.sample(frac=1.0, random_state=random_state).reset_index(drop=True)
    sample["is_relevant"] = ""
    sample["notes"] = ""
    return sample


def run_sample_mode(env: str, cfg: dict[str, object]) -> int:
    run02_dir = ensure_run_dir("run_02_query_a", env=env)
    run03_dir = ensure_run_dir("run_03_query_b", env=env)
    qa_path = run02_dir / "query_a_families.csv"
    qb_path = run03_dir / "query_b_ranked.csv"

    for p, cmd in [
        (qa_path, f"python3 step0_sector_delimitation/scripts/run_02_query_a_extraction.py --env {env}"),
        (qb_path, f"python3 step0_sector_delimitation/scripts/run_03_query_b_semantic_residual.py --env {env}"),
    ]:
        if not p.exists():
            raise FileNotFoundError(f"Missing prerequisite {p}. Run `{cmd}` first.")

    qa_df = pd.read_csv(qa_path)
    qb_df = pd.read_csv(qb_path)
    union_df = build_union_pool(qa_df, qb_df)

    audit_cfg = cfg["audit"]
    sample_n = int(audit_cfg.get("sample_size", 100))
    seed = int(audit_cfg.get("random_state", 42))
    sample_df = draw_stratified_sample(union_df, sample_size=sample_n, random_state=seed)

    out_dir = ensure_run_dir("run_04_audit", env=env)
    union_path = out_dir / "union_candidate_families.csv"
    sample_path = out_dir / "audit_100_families_to_label.csv"
    union_df.to_csv(union_path, index=False)
    sample_df.to_csv(sample_path, index=False)

    stratum_df = (
        union_df.groupby("stratum", as_index=False)
        .agg(union_families=("docdb_family_id", "nunique"))
        .merge(
            sample_df.groupby("stratum", as_index=False).agg(sampled_for_audit=("docdb_family_id", "nunique")),
            on="stratum",
            how="left",
        )
    )

    write_run_manifest(
        out_dir,
        run_id=f"STEP0-RUN04-SAMPLE-{env}",
        script="step0_sector_delimitation/scripts/run_04_audit_and_freeze.py",
        env=env,
        parameters={"mode": "sample", "sample_size": sample_n, "random_state": seed},
        metrics={
            "union_families": len(union_df),
            "sampled_for_audit": len(sample_df),
        },
        artifacts=[
            str(union_path.relative_to(PROJECT_ROOT)),
            str(sample_path.relative_to(PROJECT_ROOT)),
        ],
        tables=[("Union & Stratified Audit Sample Counts", stratum_df, 10)],
        decision_questions=[
            f"Manually label `is_relevant` (0/1) in `{sample_path.relative_to(PROJECT_ROOT)}` and save as `audit_100_families_labeled.csv`.",
            "Bring back borderline cases to align on inclusion/exclusion boundary rules before running `--mode freeze`.",
        ],
        report_filename=f"run_04_sample_{env.lower()}_report.md",
    )
    return 0


def run_freeze_mode(
    env: str,
    cfg: dict[str, object],
    strategy: str,
    labeled_path: Path | None,
    propagate_b_only: bool = False,
) -> int:
    out_dir = ensure_run_dir("run_04_audit", env=env)
    union_path = out_dir / "union_candidate_families.csv"
    if not union_path.exists():
        raise FileNotFoundError(f"Missing {union_path}. Run `--mode sample` before `--mode freeze`.")

    lbl_path = labeled_path or (out_dir / "audit_100_families_labeled.csv")
    if not lbl_path.exists():
        raise FileNotFoundError(
            f"Labeled audit file not found at {lbl_path}. "
            "Complete manual labeling of audit_100_families_to_label.csv first."
        )

    labeled_df = pd.read_csv(lbl_path)
    if "is_relevant" not in labeled_df.columns or labeled_df["is_relevant"].isna().any():
        raise ValueError(f"Column 'is_relevant' in {lbl_path} must be completely filled with 0/1 values.")

    truth = labeled_df["is_relevant"].astype(int).astype(bool).to_numpy()
    mask_a = labeled_df["in_query_a"].astype(bool).to_numpy()
    mask_b = labeled_df["in_query_b"].astype(bool).to_numpy()

    scorecard = pd.DataFrame(
        [
            {"strategy": "A", **evaluate_query(mask_a, truth)},
            {"strategy": "B", **evaluate_query(mask_b, truth)},
            {"strategy": "A_or_B", **evaluate_query(mask_a | mask_b, truth)},
            {"strategy": "A_and_B", **evaluate_query(mask_a & mask_b, truth)},
        ]
    )
    metrics_path = out_dir / "audit_metrics.csv"
    scorecard.to_csv(metrics_path, index=False)
    print("\n100-Family Audit Scorecard:")
    print(scorecard.to_string(index=False))

    union_df = pd.read_csv(union_path)
    if strategy == "A":
        keep = union_df["in_query_a"].astype(bool)
    elif strategy == "B":
        keep = union_df["in_query_b"].astype(bool)
    elif strategy == "A_or_B":
        keep = union_df["in_query_a"].astype(bool) | union_df["in_query_b"].astype(bool)
    elif strategy == "A_and_B":
        keep = union_df["in_query_a"].astype(bool) & union_df["in_query_b"].astype(bool)
    else:
        raise ValueError(f"Unsupported freeze strategy: {strategy!r}")

    frozen_fams = union_df[keep].copy().reset_index(drop=True)
    frozen_ids = set(frozen_fams["docdb_family_id"].astype(int).tolist())

    run02_apps_path = ensure_run_dir("run_02_query_a", env=env) / "query_a_applications.csv"
    apps_df = pd.read_csv(run02_apps_path) if run02_apps_path.exists() else pd.DataFrame()
    frozen_apps = (
        apps_df[apps_df["docdb_family_id"].isin(frozen_ids)].copy() if not apps_df.empty else pd.DataFrame()
    )
    unpropagated_b_only = (
        sorted(frozen_ids - set(frozen_apps["docdb_family_id"].astype(int).tolist()))
        if not frozen_apps.empty
        else sorted(frozen_ids)
    )

    if propagate_b_only and unpropagated_b_only:
        from src.step0.patstat_queries import connect_patstat, propagate_families_to_applications

        print(f"Propagating {len(unpropagated_b_only):,} B-only families on PATSTAT ({env}) ...")
        bundle = connect_patstat(env=env)
        extra_apps = propagate_families_to_applications(bundle, unpropagated_b_only)
        frozen_apps = pd.concat([frozen_apps, extra_apps], ignore_index=True).drop_duplicates(
            subset=["appln_id"]
        )
        unpropagated_b_only = sorted(
            frozen_ids - set(frozen_apps["docdb_family_id"].astype(int).tolist())
        )

    frozen_dir = ensure_run_dir("frozen", env=env)
    frozen_fams_path = frozen_dir / "step0_master_families.csv"
    frozen_apps_path = frozen_dir / "step0_master_applications.csv"
    frozen_fams.to_csv(frozen_fams_path, index=False)
    frozen_apps.to_csv(frozen_apps_path, index=False)

    chosen_row = scorecard[scorecard["strategy"] == strategy].iloc[0].to_dict()
    write_run_manifest(
        frozen_dir,
        run_id=f"STEP0-FREEZE-{env}",
        script="step0_sector_delimitation/scripts/run_04_audit_and_freeze.py",
        env=env,
        parameters={"mode": "freeze", "strategy": strategy, "labeled_file": str(lbl_path)},
        metrics={
            "frozen_docdb_families": len(frozen_fams),
            "frozen_applications": len(frozen_apps),
            "unpropagated_b_only_families": len(unpropagated_b_only),
            "audit_precision": chosen_row["precision"],
            "audit_recall": chosen_row["recall"],
            "audit_f1": chosen_row["f1"],
        },
        artifacts=[
            str(metrics_path.relative_to(PROJECT_ROOT)),
            str(frozen_fams_path.relative_to(PROJECT_ROOT)),
            str(frozen_apps_path.relative_to(PROJECT_ROOT)),
        ],
        tables=[("100-Family Audit Scorecard (Precision / Recall / F1)", scorecard, 10)],
        decision_questions=[
            "Does the chosen strategy meet the Lecture 15 target (~70-80% recall with strong precision)?",
            "Approve signing off Gate 0 in PROGRESS_BOARD.md and moving to Step 1.",
        ],
        report_filename=f"run_04_freeze_{env.lower()}_report.md",
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0 Run 04: 100-family audit & master cohort freeze.")
    parser.add_argument("--env", choices=["TEST", "PROD"], default="PROD", help="PATSTAT environment.")
    parser.add_argument("--mode", choices=["sample", "freeze"], required=True, help="Audit stage to run.")
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to sector_config.yaml.")
    parser.add_argument(
        "--strategy",
        choices=["A", "B", "A_or_B", "A_and_B"],
        default=None,
        help="Freeze strategy (defaults to audit.freeze_strategy in sector_config.yaml).",
    )
    parser.add_argument("--labeled-csv", default=None, help="Optional custom path to labeled audit CSV.")
    parser.add_argument(
        "--propagate-b-only",
        action="store_true",
        help="Connect to PATSTAT during freeze to expand B-only residual families into master applications.",
    )
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    if args.mode == "sample":
        return run_sample_mode(args.env, cfg)

    strategy = args.strategy or str(cfg["audit"].get("freeze_strategy", "A_or_B"))
    lbl_path = Path(args.labeled_csv) if args.labeled_csv else None
    return run_freeze_mode(
        args.env,
        cfg,
        strategy=strategy,
        labeled_path=lbl_path,
        propagate_b_only=args.propagate_b_only,
    )


if __name__ == "__main__":
    raise SystemExit(main())
