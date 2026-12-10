"""Temporary Step 0 V2 utility: refresh text & publication columns on the 100-family gold set.

Safe to delete once the V1 gold CSV has been refreshed and spot-checked on TIP.

Usage:
    make fix_sample
    python3 step0_sector_delimitation/scripts/fix_validation_sample.py --env PROD
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.step0.patstat_queries import connect_patstat, fetch_family_texts_for_ids

DEFAULT_INPUT = (
    PROJECT_ROOT / "step0_sector_delimitation" / "outputs" / "run_02_gold_labels" / "validation_sample_matteo.csv"
)
DEFAULT_OUTPUT = (
    PROJECT_ROOT
    / "step0_sector_delimitation"
    / "outputs"
    / "run_02_gold_labels"
    / "validation_sample_matteo_v2_texts.csv"
)
DEFAULT_DIFF = (
    PROJECT_ROOT
    / "step0_sector_delimitation"
    / "outputs"
    / "run_02_gold_labels"
    / "validation_sample_text_diff.csv"
)
REFRESH_COLS = ["title", "abstract", "publn_auth", "publn_nr", "publn_kind", "google_patents_url"]


def _build_google_patents_url(row: pd.Series) -> str:
    auth = "" if pd.isna(row.get("publn_auth")) else str(row.get("publn_auth")).strip()
    nr = "" if pd.isna(row.get("publn_nr")) else str(row.get("publn_nr")).strip()
    kind = "" if pd.isna(row.get("publn_kind")) else str(row.get("publn_kind")).strip()
    if auth and nr:
        return f"https://patents.google.com/patent/{auth}{nr}{kind}/en"
    return ""


def _norm_series(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series([""] * len(df), index=df.index, dtype="object")
    return df[col].fillna("").astype(str).str.strip()


def refresh_validation_sample(
    old_df: pd.DataFrame,
    fresh_texts_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Replace only text/publication columns on ``old_df`` and return ``(updated_df, diff_df)``."""
    orig_cols = list(old_df.columns)
    base = old_df.copy()
    base["docdb_family_id"] = base["docdb_family_id"].astype("int64")

    fresh = fresh_texts_df.copy()
    fresh["docdb_family_id"] = fresh["docdb_family_id"].astype("int64")
    fresh["google_patents_url"] = fresh.apply(_build_google_patents_url, axis=1)
    fresh = fresh[["docdb_family_id", *REFRESH_COLS]].drop_duplicates(subset=["docdb_family_id"])

    keep_cols = [c for c in base.columns if c not in REFRESH_COLS]
    updated = base[keep_cols].merge(fresh, on="docdb_family_id", how="left")

    # Preserve original column order, appending any missing refresh columns at the end
    final_cols = [c for c in orig_cols if c in updated.columns] + [
        c for c in REFRESH_COLS if c not in orig_cols
    ]
    updated = updated[final_cols]

    old_title = _norm_series(base, "title")
    new_title = _norm_series(updated, "title")
    old_abs = _norm_series(base, "abstract")
    new_abs = _norm_series(updated, "abstract")
    old_url = _norm_series(base, "google_patents_url")
    new_url = _norm_series(updated, "google_patents_url")

    title_changed = old_title != new_title
    abstract_changed = old_abs != new_abs
    url_changed = old_url != new_url
    any_changed = title_changed | abstract_changed | url_changed

    diff_df = pd.DataFrame(
        {
            "docdb_family_id": base["docdb_family_id"],
            "final_label": _norm_series(base, "final_label"),
            "title_changed": title_changed,
            "abstract_changed": abstract_changed,
            "url_changed": url_changed,
            "old_title": old_title,
            "new_title": new_title,
            "old_abstract": old_abs,
            "new_abstract": new_abs,
            "old_url": old_url,
            "new_url": new_url,
        }
    )
    diff_df = diff_df[any_changed].reset_index(drop=True)
    return updated, diff_df


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Re-fetch English-priority texts & coherent publn URLs for the 100-family gold set."
    )
    parser.add_argument("--input", default=str(DEFAULT_INPUT), help="Existing labeled gold CSV (kept untouched).")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Output refreshed gold CSV.")
    parser.add_argument("--diff-out", default=str(DEFAULT_DIFF), help="Output CSV of changed rows for spot-checking.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment (default: PROD).")
    args = parser.parse_args()

    in_path = Path(args.input)
    out_path = Path(args.output)
    diff_path = Path(args.diff_out)

    if not in_path.is_file():
        print(f"ERROR: Input gold CSV not found: {in_path}", file=sys.stderr)
        return 1

    old_df = pd.read_csv(in_path, dtype=str, keep_default_na=False)
    fam_ids = old_df["docdb_family_id"].astype(int).tolist()
    print(f"Loaded {len(old_df)} labeled families from {in_path}")

    print(f"Connecting to PATSTAT ({args.env.upper()}) and fetching clean English-priority texts + publications ...")
    patstat, db = connect_patstat(env=args.env.upper())
    fresh_df = fetch_family_texts_for_ids(patstat, db, fam_ids, strict_pi=True)

    updated_df, diff_df = refresh_validation_sample(old_df, fresh_df)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    updated_df.to_csv(out_path, index=False)
    diff_df.to_csv(diff_path, index=False)

    text_diff = diff_df[diff_df["title_changed"] | diff_df["abstract_changed"]]
    url_only = diff_df[~(diff_df["title_changed"] | diff_df["abstract_changed"])]
    unchanged = len(old_df) - len(diff_df)

    print("\n=== Validation Sample Refresh Summary ===")
    print(f"  Total families            : {len(old_df)}")
    print(f"  Completely unchanged      : {unchanged}")
    print(f"  URL-only fixed            : {len(url_only)}")
    print(f"  Title/Abstract changed    : {len(text_diff)}  <-- spot-check ONLY these")
    print(f"  Refreshed gold CSV saved  : {out_path}")
    print(f"  Diff report saved         : {diff_path}")

    if not text_diff.empty:
        print("\n--- Rows to Spot-Check (Title or Abstract Changed) ---")
        for _, r in text_diff.iterrows():
            print(
                f"  fam={r['docdb_family_id']} | label={r['final_label'] or '(blank)'} | "
                f"title_chg={r['title_changed']} abs_chg={r['abstract_changed']}"
            )
            if r["title_changed"]:
                print(f"    OLD title: {r['old_title'][:110]}")
                print(f"    NEW title: {r['new_title'][:110]}")
            print(f"    URL      : {r['new_url']}")
    else:
        print("\nNo title or abstract texts changed — zero spot-checking needed!")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
