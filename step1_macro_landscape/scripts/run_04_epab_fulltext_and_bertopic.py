"""Step 1 — Run 04: EPAB Full-Text Extraction & Reproducible `BERTopic` Topic Evolution (`T20`, `T21`).

Implements:
1. Streams English European Patent (`EP`) publications for the frozen Step 0 cohort via `EPABClient`
   (handling `B1` missing-abstract fallback to `A1`/`A2` or PATSTAT English abstracts). Also caches
   English `claims` for reuse in Step 3 Legal Indicators!
2. Optionally falls back (or supplements via `--include-patstat-abstracts`) to PATSTAT English
   titles + abstracts across all offices so non-EP global robotics families can also be topic-modeled.
3. Fits reproducible `BERTopic` (`SentenceTransformer("graziasveva93/sbert-adapt-ub")` `384`-dim,
   `UMAP(random_state=42)`, `HDBSCAN(min_cluster_size=15)`, `CountVectorizer` with
   `ENGLISH_STOP_WORDS | PATENT_STOP_WORDS | SECTOR_WORDS` and NO `min_df`!).
4. Computes annual topic share trajectories (`pd.crosstab` dropping outlier `Topic -1`) and maps
   each discovered `BERTopic` theme onto the Innovation Maturity Matrix ($R$ vs. $\\log_{10} N$).

Outputs (`step1_macro_landscape/outputs/run_04_epab_bertopic/<env>/`):
    - epab_en_corpus.csv
    - bertopic_document_topics.csv
    - bertopic_topic_summary.csv
    - bertopic_annual_topic_shares.csv
    - bertopic_topic_maturity.csv
    - fig_06_bertopic_share_evolution.png
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_PIPELINE_CONFIG,
    DEFAULT_SECTOR_CONFIG,
    STEP1_DIR,
    ensure_step_run_dir,
    load_pipeline_config,
    load_sector_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.common.tip_helpers import connect_epab, connect_patstat, resolve_sector_cohort
from src.step0.patstat_queries import fetch_family_texts_for_ids
from src.step1.macro_metrics import (
    compute_maturity_matrix,
    compute_topic_evolution_shares,
    fetch_epab_cohort_corpus,
    fit_reproducible_bertopic,
)


def _clean_topic_label(raw_name: str, max_tokens: int = 4) -> str:
    """Format a BERTopic name cleanly on whole-word boundaries (no mid-word truncation)."""
    parts = [p.strip() for p in str(raw_name).split("_") if p.strip()]
    if not parts:
        return str(raw_name)
    return "_".join(parts[:max_tokens])


def plot_topic_evolution(shares_df: pd.DataFrame, topic_info: pd.DataFrame, out_path: Path) -> str:
    """Plot 100% stacked area chart of `BERTopic` annual topic shares (`T21 [cell 66]`)."""
    fig, ax = plt.subplots(figsize=(11.8, 5.5))
    if not shares_df.empty:
        name_map = dict(zip(topic_info["Topic"], topic_info["Name"]))
        top_cols = shares_df.mean(axis=0).sort_values(ascending=False).head(10).index.tolist()
        plot_df = shares_df[top_cols].copy() * 100.0
        has_other = len(top_cols) < shares_df.shape[1]
        if has_other:
            plot_df["Other topics"] = 100.0 - plot_df.sum(axis=1)
        plot_df = plot_df.rename(
            columns=lambda c: "Other topics" if c == "Other topics" else _clean_topic_label(name_map.get(c, c), max_tokens=4)
        )
        tab10 = plt.get_cmap("tab10")
        colors = [
            "#CFD8DC" if col == "Other topics" else tab10(i % 10)
            for i, col in enumerate(plot_df.columns)
        ]
        plot_df.plot.area(ax=ax, alpha=0.88, linewidth=0.6, color=colors)
        y0, y1 = int(plot_df.index.min()), int(plot_df.index.max())
        ax.set_xlim(y0, y1)
        ax.set_ylim(0, 100)
        ticks = sorted(set(list(range(y0, y1 + 1, 5)) + [y1]))
        ax.set_xticks(ticks)
        ax.set_xlabel("Priority Year (Complete Window)")
        ax.set_ylabel("Share of Clustered Families (%)")
        ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=False, fontsize=8)
    ax.set_title("Humanoid Robotics — Dynamic BERTopic Subfield Share Evolution (Outliers Excluded)", fontweight="bold")
    ax.grid(alpha=0.2)
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 1 Run 04: EPAB full-text streaming & BERTopic evolution.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="TIP environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument(
        "--include-patstat-abstracts",
        action="store_true",
        help="Supplement non-EP cohort families with English PATSTAT titles+abstracts for broader topic coverage.",
    )
    parser.add_argument("--from-cache", action="store_true", help="Re-fit BERTopic on cached `epab_en_corpus.csv` offline.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    s1 = pipe_cfg["step1"]
    bt_cfg = s1["bertopic"]

    year_min = int(s1["year_min"])
    year_max = int(s1["year_max"])
    last_complete = int(s1["last_complete_year"])
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP1_DIR, "run_04_epab_bertopic", env=env)
    corpus_path = out_dir / "epab_en_corpus.csv"

    if args.from_cache and corpus_path.exists():
        corpus_df = pd.read_csv(corpus_path)
        print(f"Loaded cached full-text corpus ({len(corpus_df):,} rows) from {corpus_path}.")
    else:
        print(f"[Step 1 Run 04] Connecting to PATSTAT & EPAB ({env}) ...")
        patstat, db = connect_patstat(env=env)
        epab = connect_epab(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()

        corpus_df = fetch_epab_cohort_corpus(
            epab, patstat, db, fam_ids, batch_size=int(bt_cfg.get("epab_batch_size", 5000)), strict_pi=strict_pi
        )

        if args.include_patstat_abstracts or corpus_df.empty:
            covered = set(corpus_df["docdb_family_id"].astype(int)) if not corpus_df.empty else set()
            rem_ids = [fid for fid in fam_ids if fid not in covered]
            if rem_ids:
                pts_txt = fetch_family_texts_for_ids(patstat, db, rem_ids, strict_pi=strict_pi)
                yr_map = dict(zip(cohort_df["docdb_family_id"].astype(int), cohort_df["priority_year"]))
                pts_txt["year"] = pts_txt["docdb_family_id"].map(yr_map)
                pts_txt["title_en"] = pts_txt["title"].fillna("")
                pts_txt["abstract_en"] = pts_txt["abstract"].fillna("")
                pts_txt["epab_claims"] = ""
                pts_txt["pub_kinds"] = "PATSTAT_FALLBACK"
                pts_txt["text_for_sbert"] = (
                    pts_txt["title_en"].astype(str).str.strip() + ". " + pts_txt["abstract_en"].astype(str).str.strip()
                ).str.strip(" .")
                # Keep predominantly Latin/English text (avoiding pandas .str.isascii AttributeError
                # and preserving English abstracts with symbols like °, ±, μ, or em-dashes).
                is_latin_en = pts_txt["text_for_sbert"].map(
                    lambda s: len(s) > 25 and (sum(ord(ch) < 128 for ch in s) / len(s)) >= 0.85
                )
                pts_txt = pts_txt[is_latin_en]
                corpus_df = pd.concat([corpus_df, pts_txt], ignore_index=True).drop_duplicates("docdb_family_id")

        corpus_df = corpus_df[corpus_df["year"].between(year_min, year_max)].reset_index(drop=True)
        corpus_df.to_csv(corpus_path, index=False)

    if corpus_df.empty:
        raise RuntimeError("No English EPAB/PATSTAT documents found for BERTopic modeling.")

    emb_cache = out_dir / "X_epab_sbert.npy"
    assigned_df, topic_info, bt_diag = fit_reproducible_bertopic(
        corpus_df,
        text_col="text_for_sbert",
        year_col="year",
        model_name=str(bt_cfg["model_name"]),
        batch_size=int(bt_cfg.get("batch_size", 64)),
        umap_n_neighbors=int(bt_cfg.get("umap_n_neighbors", 15)),
        umap_n_components=int(bt_cfg.get("umap_n_components", 5)),
        umap_min_dist=float(bt_cfg.get("umap_min_dist", 0.0)),
        random_state=int(bt_cfg.get("random_state", 42)),
        min_cluster_size=int(bt_cfg.get("min_cluster_size", 15)),
        sector_stop_words=bt_cfg.get("sector_stop_words", []),
        cached_embeddings_path=emb_cache,
    )

    shares_df = compute_topic_evolution_shares(assigned_df, year_col="year", topic_col="topic", last_complete_year=last_complete)

    # Compute Maturity Matrix ($R$ vs $\log_{10} N$) on substantive BERTopic clusters!
    in_topics = assigned_df[assigned_df["topic"] != -1].copy()
    topic_counts = in_topics.groupby(["topic", "year"], as_index=False).size().rename(columns={"size": "n_frac"})
    t_mat_df, _ = compute_maturity_matrix(
        topic_counts,
        cat_col="topic",
        year_min=year_min,
        last_complete_year=last_complete,
        min_cumulative_weight=3.0,
    )
    if not t_mat_df.empty:
        t_mat_df = t_mat_df.merge(topic_info[["Topic", "Name", "Count"]], left_on="topic", right_on="Topic", how="left")

    docs_out = out_dir / "bertopic_document_topics.csv"
    info_out = out_dir / "bertopic_topic_summary.csv"
    shares_out = out_dir / "bertopic_annual_topic_shares.csv"
    tmat_out = out_dir / "bertopic_topic_maturity.csv"

    assigned_df[["docdb_family_id", "year", "title_en", "pub_kinds", "topic"]].to_csv(docs_out, index=False)
    topic_info.to_csv(info_out, index=False)
    shares_df.reset_index().to_csv(shares_out, index=False)
    t_mat_df.to_csv(tmat_out, index=False)

    fig6_rel = plot_topic_evolution(shares_df, topic_info, out_dir / "fig_06_bertopic_share_evolution.png")

    ep_claims_count = int((corpus_df.get("epab_claims", pd.Series(dtype=str)).fillna("").str.len() > 20).sum())
    write_step_feedback_packet(
        STEP1_DIR,
        out_dir,
        run_id=f"STEP1-RUN04-{env}",
        script="step1_macro_landscape/scripts/run_04_epab_fulltext_and_bertopic.py",
        env=env,
        parameters={
            "model_name": bt_cfg["model_name"],
            "random_state": bt_cfg["random_state"],
            "min_cluster_size": bt_diag["min_cluster_size_used"],
            "include_patstat_abstracts": bool(args.include_patstat_abstracts),
        },
        metrics={
            **bt_diag,
            "ep_documents_with_claims_cached": ep_claims_count,
        },
        artifacts=[
            str(corpus_path.relative_to(PROJECT_ROOT)),
            str(docs_out.relative_to(PROJECT_ROOT)),
            str(info_out.relative_to(PROJECT_ROOT)),
            str(shares_out.relative_to(PROJECT_ROOT)),
            str(tmat_out.relative_to(PROJECT_ROOT)),
            fig6_rel,
        ],
        tables=[
            ("Discovered `BERTopic` Summary (`Topic -1` = HDBSCAN Noise)", topic_info[["Topic", "Count", "Name"]].head(20), 20),
            ("Topic Maturity Matrix ($R$ vs. $\\log_{10} N$)", t_mat_df, 15),
        ],
        decision_questions=[
            "Review `bertopic_topic_summary.csv`: if generic words still dominate topic labels, append them to `step1.bertopic.sector_stop_words` and re-run with `--from-cache`.",
            "Check `outlier_topic_minus1_share`: if > 25%, lower `min_cluster_size` in `config/pipeline_config.yaml` and re-run with `--from-cache`.",
            "Sign off Gate 1 in `PROGRESS_BOARD.md` and proceed to Step 2 (`make step2-run01 ENV=PROD`).",
        ],
        report_filename=f"run_04_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
