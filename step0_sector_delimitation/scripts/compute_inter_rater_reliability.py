#!/usr/bin/env python3
"""Compute dual-annotator inter-rater reliability (Cohen's kappa) for Step 0.

Compares Matteo Aldovardi's and Shabab Abdullah's independent manual labels on:
  1. Gold validation sample (n = 100 DOCDB families)
  2. Query v2.0 delta audit sample (n = 30 DOCDB families), both post-rubric
     (current CSV on disk) and pre-rubric independent (Git commit 8a27ba9, when
     available in local Git history)
  3. Combined sample (n = 130 DOCDB families)

Metrics computed (zero external ML dependencies; pure NumPy-free / pandas math):
  - 3-class exact agreement & confusion matrix (order: no, borderline, core)
  - 3-class Cohen's kappa: unweighted, linear-weighted, quadratic-weighted
  - Binary Cohen's kappa: Relevant (core + borderline) vs. No
  - Binary Cohen's kappa: Core vs. Other (borderline + no)

Usage:
  python3 step0_sector_delimitation/scripts/compute_inter_rater_reliability.py
  python3 step0_sector_delimitation/scripts/compute_inter_rater_reliability.py --write-json
"""

from __future__ import annotations

import argparse
from io import StringIO
import json
from pathlib import Path
import subprocess
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
ORDERED_LABELS: tuple[str, ...] = ("no", "borderline", "core")

DEFAULT_GOLD_MATTEO = (
    REPO_ROOT
    / "step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo_v2_texts.csv"
)
DEFAULT_GOLD_SHABAB = (
    REPO_ROOT
    / "step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_shabab.csv"
)
DEFAULT_DELTA_MATTEO = (
    REPO_ROOT
    / "step0_sector_delimitation/outputs/run_01_query_v12/prod/delta_v20_labeled_matteo.csv"
)
DEFAULT_DELTA_SHABAB = (
    REPO_ROOT
    / "step0_sector_delimitation/outputs/run_01_query_v12/prod/delta_v20_labeled.csv"
)
DEFAULT_OUTPUT_JSON = (
    REPO_ROOT
    / "step0_sector_delimitation/outputs/run_02_gold_labels/inter_rater_reliability.json"
)
INDEPENDENT_DELTA_COMMIT = "8a27ba9"
INDEPENDENT_DELTA_GIT_PATH = (
    "step0_sector_delimitation/outputs/run_01_query_v12/prod/delta_v20_labeled.csv"
)


def _load_labels(df: pd.DataFrame, label_col: str = "final_label") -> pd.Series:
    """Return Series indexed by docdb_family_id (str) with normalized labels."""
    if "docdb_family_id" not in df.columns or label_col not in df.columns:
        raise ValueError(
            f"Expected columns 'docdb_family_id' and '{label_col}', found {list(df.columns)}"
        )
    out = df[["docdb_family_id", label_col]].copy()
    out["docdb_family_id"] = out["docdb_family_id"].astype(str).str.strip()
    out[label_col] = out[label_col].astype(str).str.strip().str.lower()
    if out["docdb_family_id"].duplicated().any():
        raise ValueError("Duplicate docdb_family_id values detected in label CSV.")
    return out.set_index("docdb_family_id")[label_col]


def load_csv_labels(path: Path, label_col: str = "final_label") -> pd.Series:
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    return _load_labels(df, label_col=label_col)


def load_git_csv_labels(
    commit: str,
    rel_path: str,
    label_col: str = "final_label",
) -> pd.Series | None:
    """Load a historical CSV from Git if the commit is available locally."""
    try:
        proc = subprocess.run(
            ["git", "show", f"{commit}:{rel_path}"],
            cwd=REPO_ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None
    df = pd.read_csv(StringIO(proc.stdout), dtype=str, keep_default_na=False)
    return _load_labels(df, label_col=label_col)


def weighted_cohen_kappa(
    cm: list[list[int]],
    weight_type: str = "unweighted",
) -> float:
    """Compute unweighted, linear-weighted, or quadratic-weighted Cohen's kappa.

    Uses the standard disagreement-weight formulation:
        kappa = 1 - (sum_{i,j} w_{ij} O_{ij}) / (sum_{i,j} w_{ij} E_{ij})
    """
    k = len(cm)
    total = sum(sum(row) for row in cm)
    if total == 0:
        return float("nan")

    row_sums = [sum(row) for row in cm]
    col_sums = [sum(cm[i][j] for i in range(k)) for j in range(k)]

    num = 0.0
    den = 0.0
    for i in range(k):
        for j in range(k):
            if weight_type == "unweighted":
                w = 0.0 if i == j else 1.0
            elif weight_type == "linear":
                w = abs(i - j) / (k - 1) if k > 1 else 0.0
            elif weight_type == "quadratic":
                w = ((i - j) / (k - 1)) ** 2 if k > 1 else 0.0
            else:
                raise ValueError(f"Unknown weight_type: {weight_type}")
            o_ij = cm[i][j] / total
            e_ij = (row_sums[i] * col_sums[j]) / (total * total)
            num += w * o_ij
            den += w * e_ij

    if den == 0.0:
        return float("nan")
    return 1.0 - (num / den)


def evaluate_pair(s_matteo: pd.Series, s_shabab: pd.Series) -> dict[str, Any]:
    """Align two annotator Series on docdb_family_id and compute all IRR metrics."""
    common_ids = s_matteo.index.intersection(s_shabab.index)
    if len(common_ids) == 0:
        raise ValueError("No overlapping docdb_family_id values between the two files.")

    a = s_matteo.loc[common_ids]
    b = s_shabab.loc[common_ids]

    valid = set(ORDERED_LABELS)
    mask = a.isin(valid) & b.isin(valid)
    a, b = a[mask], b[mask]
    n = int(len(a))

    idx = {lab: i for i, lab in enumerate(ORDERED_LABELS)}
    cm = [[0 for _ in ORDERED_LABELS] for _ in ORDERED_LABELS]
    for va, vb in zip(a, b):
        cm[idx[va]][idx[vb]] += 1

    n_agree = sum(cm[i][i] for i in range(len(ORDERED_LABELS)))

    def _binary_metrics(pos_set: set[str]) -> dict[str, Any]:
        ba = [1 if v in pos_set else 0 for v in a]
        bb = [1 if v in pos_set else 0 for v in b]
        bcm = [[0, 0], [0, 0]]
        for x, y in zip(ba, bb):
            bcm[x][y] += 1
        b_agree = bcm[0][0] + bcm[1][1]
        return {
            "agreement": round(b_agree / n, 4),
            "n_agree": int(b_agree),
            "cohen_kappa": round(weighted_cohen_kappa(bcm, "unweighted"), 4),
        }

    return {
        "n": n,
        "matteo_counts": {lab: int((a == lab).sum()) for lab in ORDERED_LABELS},
        "shabab_counts": {lab: int((b == lab).sum()) for lab in ORDERED_LABELS},
        "three_class": {
            "exact_agreement": round(n_agree / n, 4),
            "n_agree": int(n_agree),
            "cohen_kappa_unweighted": round(weighted_cohen_kappa(cm, "unweighted"), 4),
            "cohen_kappa_linear_weighted": round(weighted_cohen_kappa(cm, "linear"), 4),
            "cohen_kappa_quadratic_weighted": round(
                weighted_cohen_kappa(cm, "quadratic"), 4
            ),
            "confusion_matrix_rows_matteo_cols_shabab_order_no_borderline_core": cm,
        },
        "binary_relevant_core_or_borderline_vs_no": _binary_metrics(
            {"core", "borderline"}
        ),
        "binary_core_vs_other": _binary_metrics({"core"}),
    }


def compute_all_irr(
    gold_matteo: Path = DEFAULT_GOLD_MATTEO,
    gold_shabab: Path = DEFAULT_GOLD_SHABAB,
    delta_matteo: Path = DEFAULT_DELTA_MATTEO,
    delta_shabab: Path = DEFAULT_DELTA_SHABAB,
    independent_delta_commit: str | None = INDEPENDENT_DELTA_COMMIT,
) -> dict[str, Any]:
    """Compute the full inter-rater reliability report dictionary."""
    g_m = load_csv_labels(gold_matteo)
    g_s = load_csv_labels(gold_shabab)
    d_m = load_csv_labels(delta_matteo)
    d_s_post = load_csv_labels(delta_shabab)

    d_s_ind = (
        load_git_csv_labels(independent_delta_commit, INDEPENDENT_DELTA_GIT_PATH)
        if independent_delta_commit
        else None
    )

    report: dict[str, Any] = {
        "annotators": ["Matteo Aldovardi", "Shabab Abdullah"],
        "sources": {
            "gold_100_matteo": str(gold_matteo.relative_to(REPO_ROOT)),
            "gold_100_shabab": str(gold_shabab.relative_to(REPO_ROOT)),
            "delta_30_matteo": str(delta_matteo.relative_to(REPO_ROOT)),
            "delta_30_shabab_post_rubric": str(delta_shabab.relative_to(REPO_ROOT)),
            "delta_30_shabab_independent_commit": independent_delta_commit,
        },
        "gold_100": evaluate_pair(g_m, g_s),
    }

    if d_s_ind is not None:
        report["delta_30_independent"] = evaluate_pair(d_m, d_s_ind)

    report["delta_30_post_rubric"] = evaluate_pair(d_m, d_s_post)

    if d_s_ind is not None:
        report["combined_130_with_independent_delta"] = evaluate_pair(
            pd.concat([g_m, d_m]), pd.concat([g_s, d_s_ind])
        )

    report["combined_130_with_post_rubric_delta"] = evaluate_pair(
        pd.concat([g_m, d_m]), pd.concat([g_s, d_s_post])
    )

    report["notes"] = (
        "Binary relevant (core+borderline vs no) kappa on gold_100 is 0.5928 despite "
        "95.0% raw agreement due to the high-prevalence paradox (91% Matteo vs 96% "
        "Shabab relevant rate -> high chance agreement). Three-class unweighted kappa "
        "is 0.7800 on gold_100 and 0.7363 / 0.8191 across all 130 families."
    )
    return report


def print_summary(report: dict[str, Any]) -> None:
    sections = [
        ("gold_100", "Gold Validation (n=100)"),
        ("delta_30_independent", "Delta Audit Pre-Rubric (n=30, git 8a27ba9)"),
        ("delta_30_post_rubric", "Delta Audit Post-Rubric (n=30)"),
        ("combined_130_with_independent_delta", "Combined (n=130, independent delta)"),
        ("combined_130_with_post_rubric_delta", "Combined (n=130, post-rubric delta)"),
    ]
    header = (
        f"{'Split':<44} {'n':>4} {'Agree':>7} {'k_unw':>7} {'k_lin':>7} "
        f"{'k_quad':>7} {'k_rel':>7} {'k_core':>7}"
    )
    print(header)
    print("-" * len(header))
    for key, label in sections:
        if key not in report:
            continue
        sec = report[key]
        tc = sec["three_class"]
        br = sec["binary_relevant_core_or_borderline_vs_no"]
        bc = sec["binary_core_vs_other"]
        print(
            f"{label:<44} {sec['n']:>4d} "
            f"{tc['exact_agreement']*100:>6.2f}% "
            f"{tc['cohen_kappa_unweighted']:>7.4f} "
            f"{tc['cohen_kappa_linear_weighted']:>7.4f} "
            f"{tc['cohen_kappa_quadratic_weighted']:>7.4f} "
            f"{br['cohen_kappa']:>7.4f} "
            f"{bc['cohen_kappa']:>7.4f}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compute dual-annotator Cohen's kappa for Step 0 validation labels."
    )
    parser.add_argument("--gold-matteo", type=Path, default=DEFAULT_GOLD_MATTEO)
    parser.add_argument("--gold-shabab", type=Path, default=DEFAULT_GOLD_SHABAB)
    parser.add_argument("--delta-matteo", type=Path, default=DEFAULT_DELTA_MATTEO)
    parser.add_argument("--delta-shabab", type=Path, default=DEFAULT_DELTA_SHABAB)
    parser.add_argument(
        "--skip-git-independent",
        action="store_true",
        help="Skip reading Shabab's pre-rubric delta labels from Git commit 8a27ba9.",
    )
    parser.add_argument(
        "--write-json",
        action="store_true",
        help=f"Write JSON output to --output (default: {DEFAULT_OUTPUT_JSON.relative_to(REPO_ROOT)}).",
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_JSON)
    args = parser.parse_args()

    report = compute_all_irr(
        gold_matteo=args.gold_matteo,
        gold_shabab=args.gold_shabab,
        delta_matteo=args.delta_matteo,
        delta_shabab=args.delta_shabab,
        independent_delta_commit=None
        if args.skip_git_independent
        else INDEPENDENT_DELTA_COMMIT,
    )
    print_summary(report)

    if args.write_json:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"\nWrote {args.output}")


if __name__ == "__main__":
    main()
