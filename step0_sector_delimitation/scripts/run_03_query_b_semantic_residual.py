"""Step 0 — Run 03 (Stage 0D): Query B (BM25 vs Patent SBERT-adapt-ub, Focal Probe & Semantic Residual).

Builds on:
    - Run 02 (`step0_sector_delimitation/outputs/run_02_query_a/<env>/query_a_families.csv`)
    - `config/sector_config.yaml` (H1/H2 descriptions, candidate pool CPC prefixes, SBERT/UMAP params)
    - Optional `config/focal_patents.yaml` (5-10 curated gold-standard DOCDB family IDs from Run 02).

Outputs (under `step0_sector_delimitation/outputs/run_03_query_b/<env>/`):
    - candidate_pool.csv, sbert_embeddings.npy, query_b_ranked.csv
    - semantic_residual_for_review.csv, score_distribution_quantiles.csv, bm25_vs_sbert_overlap.json
    - umap_retrieval.png, feedback_packet.md
    - step0_sector_delimitation/reports/run_03_<env>_report.md (draft)

Usage:
    python3 step0_sector_delimitation/scripts/run_03_query_b_semantic_residual.py --env TEST
    python3 step0_sector_delimitation/scripts/run_03_query_b_semantic_residual.py --env PROD
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.step0.config_loader import (
    DEFAULT_FOCAL_PATENTS,
    DEFAULT_SECTOR_CONFIG,
    ensure_run_dir,
    load_focal_patents,
    load_sector_config,
    write_run_manifest,
)
from src.step0.patstat_queries import connect_patstat, fetch_candidate_pool_abstracts

TOKEN_RE = re.compile(r"\b[a-zA-Z0-9]+\b")


def tokenize(text: str) -> list[str]:
    """Lowercase alphanumeric tokenizer matching T01 [cell 73]."""
    return TOKEN_RE.findall(str(text).lower())


def share_truncated(model: object, texts: list[str]) -> tuple[float, float]:
    """Return ``(share_exceeding_max_seq_length, median_token_count)`` (T21 [cell 29])."""
    tokenizer = getattr(model, "tokenizer")
    max_len = int(getattr(model, "max_seq_length", 512))
    lengths = np.array([len(tokenizer(t, truncation=False)["input_ids"]) for t in texts], dtype=int)
    return float((lengths > max_len).mean()), float(np.median(lengths))


def compute_focal_scores(embeddings: np.ndarray, focal_indices: list[int]) -> np.ndarray:
    """Compute ``focal_score(i) = max_{f in F} cos(x_i, x_f)`` for L2-normalized rows."""
    if not focal_indices:
        return np.full(embeddings.shape[0], np.nan, dtype=float)
    sims = embeddings @ embeddings[focal_indices].T
    return sims.max(axis=1)


def summarize_score_quantiles(df: pd.DataFrame, score_cols: list[str]) -> pd.DataFrame:
    """Summarize empirical cosine/BM25 score quantiles to diagnose baseline floors."""
    rows = []
    for col in score_cols:
        s = df[col].dropna()
        if s.empty:
            continue
        q = s.quantile([0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99])
        rows.append(
            {
                "score": col,
                "p10": round(float(q[0.1]), 4),
                "p25": round(float(q[0.25]), 4),
                "median": round(float(q[0.5]), 4),
                "p75": round(float(q[0.75]), 4),
                "p90": round(float(q[0.9]), 4),
                "p95": round(float(q[0.95]), 4),
                "p99": round(float(q[0.99]), 4),
            }
        )
    return pd.DataFrame(rows)


def plot_umap_retrieval(
    embeddings: np.ndarray,
    probe_embeddings: np.ndarray,
    probe_names: list[str],
    bm25_top_mask: np.ndarray,
    sbert_top_mask: np.ndarray,
    umap_cfg: dict[str, object],
    fig_path: Path,
) -> None:
    """Project candidate pool + query probes onto a shared 2D cosine UMAP plane (T01 [cell 82-85])."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import umap

    stacked = np.vstack([embeddings, probe_embeddings])
    n_neighbors = min(int(umap_cfg.get("n_neighbors", 15)), max(2, len(stacked) - 1))
    reducer = umap.UMAP(
        n_components=int(umap_cfg.get("n_components", 2)),
        n_neighbors=n_neighbors,
        min_dist=float(umap_cfg.get("min_dist", 0.1)),
        metric=str(umap_cfg.get("metric", "cosine")),
        random_state=int(umap_cfg.get("random_state", 42)),
    )
    coords = reducer.fit_transform(stacked)
    pool_xy = coords[: len(embeddings)]
    probe_xy = coords[len(embeddings) :]

    both = bm25_top_mask & sbert_top_mask
    only_sbert = sbert_top_mask & ~bm25_top_mask
    only_bm25 = bm25_top_mask & ~sbert_top_mask
    rest = ~(bm25_top_mask | sbert_top_mask)

    fig, ax = plt.subplots(figsize=(9, 7))
    ax.scatter(pool_xy[rest, 0], pool_xy[rest, 1], s=8, alpha=0.2, color="#9e9e9e", label="Candidate pool")
    ax.scatter(pool_xy[only_bm25, 0], pool_xy[only_bm25, 1], s=18, alpha=0.7, color="#1f77b4", label="BM25 top-k only")
    ax.scatter(pool_xy[only_sbert, 0], pool_xy[only_sbert, 1], s=18, alpha=0.7, color="#ff7f0e", label="SBERT top-k only")
    ax.scatter(pool_xy[both, 0], pool_xy[both, 1], s=26, alpha=0.9, color="#2ca02c", label="BM25 & SBERT overlap")

    for i, name in enumerate(probe_names):
        ax.scatter(
            probe_xy[i, 0],
            probe_xy[i, 1],
            s=220,
            marker="*",
            edgecolor="black",
            linewidth=0.8,
            zorder=10,
            label=f"Probe: {name}",
        )

    ax.set_title("Step 0 Run 03 — Joint 2D Cosine UMAP: BM25 vs Patent SBERT-adapt-ub")
    ax.set_xlabel("UMAP 1")
    ax.set_ylabel("UMAP 2")
    ax.legend(loc="best", fontsize=8, frameon=True)
    fig.tight_layout()
    fig_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(fig_path, dpi=180)
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0 Run 03: Query B semantic retrieval & residual mining.")
    parser.add_argument("--env", choices=["TEST", "PROD"], default="TEST", help="PATSTAT environment.")
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to sector_config.yaml.")
    parser.add_argument("--focal-config", default=str(DEFAULT_FOCAL_PATENTS), help="Path to focal_patents.yaml.")
    parser.add_argument(
        "--reuse-pool",
        action="store_true",
        help="Reuse cached candidate_pool.csv from step0_sector_delimitation/outputs/run_03_query_b/<env>/.",
    )
    parser.add_argument("--skip-umap", action="store_true", help="Skip 2D UMAP plot generation.")
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    qb_cfg = cfg["query_b"]
    year_min = int(cfg["time_window"]["year_min"])
    year_max = int(cfg["time_window"]["year_max"])

    run02_dir = ensure_run_dir("run_02_query_a", env=args.env)
    qa_path = run02_dir / "query_a_families.csv"
    if not qa_path.exists():
        raise FileNotFoundError(
            f"Run 02 output not found at {qa_path}. "
            f"Run `python3 step0_sector_delimitation/scripts/run_02_query_a_extraction.py --env {args.env}` first."
        )
    qa_df = pd.read_csv(qa_path)
    qa_family_ids = set(qa_df["docdb_family_id"].dropna().astype(int).tolist()) if not qa_df.empty else set()

    out_dir = ensure_run_dir("run_03_query_b", env=args.env)
    pool_path = out_dir / "candidate_pool.csv"

    if args.reuse_pool and pool_path.exists():
        print(f"Reusing cached candidate pool from {pool_path} ...")
        pool_df = pd.read_csv(pool_path)
    else:
        max_fams = int(qb_cfg["max_pool_families_prod" if args.env == "PROD" else "max_pool_families_test"])
        print(f"Connecting to PATSTAT ({args.env}) to fetch candidate pool (max {max_fams:,} families) ...")
        bundle = connect_patstat(env=args.env)
        pool_df = fetch_candidate_pool_abstracts(
            bundle,
            qb_cfg["candidate_pool_cpc_prefixes"],
            year_min=year_min,
            year_max=year_max,
            max_families=max_fams,
        )
        pool_df.to_csv(pool_path, index=False)

    if pool_df.empty:
        print("Candidate pool is empty (expected on tiny TEST samples if no matching English abstracts).")
        return 0

    titles = pool_df["appln_title"].fillna("").astype(str).str.strip()
    abstracts = pool_df["appln_abstract"].fillna("").astype(str).str.strip()
    raw_texts = [f"{t}. {a}" if t else a for t, a in zip(titles, abstracts)]

    from rank_bm25 import BM25Okapi
    from sentence_transformers import SentenceTransformer

    model_name = str(qb_cfg["sbert_model"])
    print(f"Loading {model_name} and encoding {len(raw_texts):,} raw patent texts ...")
    model = SentenceTransformer(model_name)
    trunc_share, med_tokens = share_truncated(model, raw_texts)
    print(f"Token stats: median={med_tokens:.1f}, truncated(>{model.max_seq_length})={trunc_share:.2%}")

    embeddings = model.encode(
        raw_texts,
        batch_size=int(qb_cfg.get("batch_size", 64)),
        show_progress_bar=True,
        normalize_embeddings=True,
    )
    embeddings = np.asarray(embeddings, dtype=np.float32)
    emb_path = out_dir / "sbert_embeddings.npy"
    np.save(emb_path, embeddings)

    desc_map: dict[str, str] = qb_cfg["technology_descriptions"]
    probe_names = list(desc_map.keys())
    probe_texts = [desc_map[k] for k in probe_names]
    probe_embs = np.asarray(model.encode(probe_texts, normalize_embeddings=True), dtype=np.float32)

    bm25 = BM25Okapi([tokenize(t) for t in raw_texts])
    bm25_scores_all = np.vstack([bm25.get_scores(tokenize(q)) for q in probe_texts])
    sbert_scores_all = probe_embs @ embeddings.T

    for idx, pname in enumerate(probe_names):
        pool_df[f"bm25_{pname}"] = bm25_scores_all[idx]
        pool_df[f"sbert_{pname}"] = sbert_scores_all[idx]

    pool_df["bm25_desc_max"] = bm25_scores_all.max(axis=0)
    pool_df["sbert_desc_max"] = sbert_scores_all.max(axis=0)

    focal_ids = load_focal_patents(args.focal_config)
    focal_mask = pool_df["docdb_family_id"].isin(focal_ids).to_numpy()
    focal_indices = np.flatnonzero(focal_mask).tolist()
    if focal_indices:
        print(f"Running Focal Patent Seed Probe with {len(focal_indices)} matched focal families ...")
        pool_df["sbert_focal_max"] = compute_focal_scores(embeddings, focal_indices)
        pool_df["query_b_score"] = np.maximum(pool_df["sbert_desc_max"], pool_df["sbert_focal_max"])
    else:
        print("No focal patents matched in pool yet (populate config/focal_patents.yaml after Run 02 for Probe 2).")
        pool_df["sbert_focal_max"] = np.nan
        pool_df["query_b_score"] = pool_df["sbert_desc_max"]

    k = min(int(qb_cfg.get("top_k", 250)), len(pool_df))
    bm25_top_idx = set(np.argsort(-pool_df["bm25_desc_max"].to_numpy())[:k].tolist())
    sbert_top_idx = set(np.argsort(-pool_df["query_b_score"].to_numpy())[:k].tolist())
    overlap_k = len(bm25_top_idx & sbert_top_idx) / max(k, 1)

    pool_df["in_bm25_topk"] = pool_df.index.isin(bm25_top_idx)
    pool_df["in_sbert_topk"] = pool_df.index.isin(sbert_top_idx)
    pool_df["in_query_a"] = pool_df["docdb_family_id"].isin(qa_family_ids)
    pool_df["is_semantic_residual"] = pool_df["in_sbert_topk"] & ~pool_df["in_query_a"]

    ranked_path = out_dir / "query_b_ranked.csv"
    residual_path = out_dir / "semantic_residual_for_review.csv"
    quantiles_path = out_dir / "score_distribution_quantiles.csv"
    overlap_path = out_dir / "bm25_vs_sbert_overlap.json"

    pool_df.sort_values(by="query_b_score", ascending=False).to_csv(ranked_path, index=False)
    residual_df = pool_df[pool_df["is_semantic_residual"]].sort_values(by="query_b_score", ascending=False)
    residual_df.to_csv(residual_path, index=False)

    score_cols = [f"sbert_{p}" for p in probe_names] + ["sbert_desc_max", "sbert_focal_max", "query_b_score"]
    quantiles_df = summarize_score_quantiles(pool_df, score_cols)
    quantiles_df.to_csv(quantiles_path, index=False)

    overlap_summary = {
        "k": k,
        "pool_size": len(pool_df),
        "bm25_sbert_overlap_count": len(bm25_top_idx & sbert_top_idx),
        "bm25_sbert_overlap_ratio": round(overlap_k, 4),
        "sbert_in_query_a_count": int((pool_df["in_sbert_topk"] & pool_df["in_query_a"]).sum()),
        "semantic_residual_count": len(residual_df),
        "focal_patents_matched": len(focal_indices),
        "sbert_truncation_share": round(trunc_share, 4),
        "median_token_length": round(med_tokens, 1),
    }
    with overlap_path.open("w", encoding="utf-8") as handle:
        json.dump(overlap_summary, handle, indent=2)

    artifacts = [
        str(pool_path.relative_to(PROJECT_ROOT)),
        str(emb_path.relative_to(PROJECT_ROOT)),
        str(ranked_path.relative_to(PROJECT_ROOT)),
        str(residual_path.relative_to(PROJECT_ROOT)),
        str(quantiles_path.relative_to(PROJECT_ROOT)),
        str(overlap_path.relative_to(PROJECT_ROOT)),
    ]

    if not args.skip_umap and len(pool_df) >= 10:
        fig_path = out_dir / "umap_retrieval.png"
        plot_umap_retrieval(
            embeddings,
            probe_embs,
            probe_names,
            pool_df["in_bm25_topk"].to_numpy(),
            pool_df["in_sbert_topk"].to_numpy(),
            qb_cfg.get("umap", {}),
            fig_path,
        )
        artifacts.append(str(fig_path.relative_to(PROJECT_ROOT)))

    residual_preview = (
        residual_df[["docdb_family_id", "earliest_filing_year", "query_b_score", "appln_title"]]
        if not residual_df.empty
        else pd.DataFrame()
    )

    write_run_manifest(
        out_dir,
        run_id=f"STEP0-RUN03-{args.env}",
        script="step0_sector_delimitation/scripts/run_03_query_b_semantic_residual.py",
        env=args.env,
        parameters={"sbert_model": model_name, "top_k": k, "focal_ids_configured": len(focal_ids)},
        metrics=overlap_summary,
        artifacts=artifacts,
        tables=[
            ("Cosine Score Quantiles (Empirical Baseline Floor Check)", quantiles_df, 10),
            ("Top 15 Semantic Residual Families (SBERT Top-k \\ Query A)", residual_preview, 15),
        ],
        decision_questions=[
            "Does the semantic residual contain genuine humanoid patents using attorney euphemisms?",
            "Should any newly discovered euphemisms be folded back into `lexical_anchors.humanoid_core` (re-running Run 02)?",
            "Is `top_k` well-calibrated relative to the cosine score quantiles (p90/p95/p99)?",
            "Approve launching Run 04 (`--mode sample`) to draw the 100-family manual audit sheet.",
        ],
        report_filename=f"run_03_{args.env.lower()}_report.md",
    )
    print(
        f"Feedback packet saved to {(out_dir / 'feedback_packet.md').relative_to(PROJECT_ROOT)}.\n"
        "Bring it back to review the Semantic Residual before launching Run 04 (`--mode sample`)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
