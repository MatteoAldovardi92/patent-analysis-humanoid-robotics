"""Step 0 — Run 03: Semantic Search & Semantic Residual (`graziasveva93/sbert-adapt-ub`).

Uses the manually labelled gold set (`core` = Focal Pool F, `no` = hard negatives) to:
1. Benchmark lexical `TF-IDF` vs. `Patent SBERT-adapt-ub` (leave-one-out max & top-k focal cosine
   similarity + 5-fold CV Logistic Regression ROC-AUC / Average Precision) and run a noise audit.
2. In live PATSTAT mode (`--env TEST|PROD`), pull the high-recall candidate pool OUTSIDE Query v1.2
   (`B62D57/032` UNION `B25J` with broad/rejected locomotion keywords), embed with `sbert-adapt-ub`,
   score against the `core` Focal Pool F, extract the Semantic Residual `S_semantic \\ S_v1.2`,
   check recovery of missed recall seeds, and export a blind 30-patent `semantic_residual_to_label.csv`.

Usage:
    # Offline benchmark on your labelled gold CSV/XLSX (works locally without TIP):
    python3 step0_sector_delimitation/scripts/run_03_semantic_search_residual.py --offline \
        --gold-csv step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo.csv

    # Full TIP PROD semantic residual extraction:
    python3 step0_sector_delimitation/scripts/run_03_semantic_search_residual.py --env PROD \
        --gold-csv step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_final.csv
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import StratifiedKFold, cross_val_predict

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.step0.config_loader import (
    DEFAULT_SECTOR_CONFIG,
    ensure_run_dir,
    get_active_keywords,
    get_class_prefixes,
    get_semantic_broad_keywords,
    load_sector_config,
    resolve_gold_label,
    write_run_manifest,
)
from src.step0.patstat_queries import (
    check_seed_recall,
    connect_patstat,
    fetch_candidate_pool_outside_v12,
    v12_sector_family_subquery,
)

PATENT_STOP_WORDS = {
    "said", "wherein", "whereby", "thereof", "therein", "comprising", "comprises",
    "comprise", "including", "includes", "plurality", "least", "configured",
    "provided", "providing", "present", "invention", "disclosed", "disclosure",
    "embodiment", "embodiments", "method", "methods", "device", "devices",
    "apparatus", "system", "systems", "unit", "first", "second", "third",
    "one", "having", "based", "arranged", "operable", "connected",
}


def load_gold_table(path: str | Path) -> pd.DataFrame:
    """Load labelled gold CSV/XLSX and resolve label ('core'/'borderline'/'no') and text."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Gold validation file not found: {p}")
    if p.suffix.lower() == ".xlsx":
        df = pd.read_excel(p, dtype=str).fillna("")
    else:
        df = pd.read_csv(p, dtype=str, keep_default_na=False)

    df = df[df["docdb_family_id"].astype(str).str.strip() != ""].copy()
    df["docdb_family_id"] = df["docdb_family_id"].astype(float).astype(int)
    df["label"] = df.apply(resolve_gold_label, axis=1)
    df["text"] = (
        df["title"].astype(str).str.strip() + ". " + df["abstract"].astype(str).str.strip()
    ).str.strip()
    return df[df["label"] != ""].reset_index(drop=True)


def focal_scores_loo(X, core_mask: np.ndarray, top_k: int = 3) -> tuple[np.ndarray, np.ndarray]:
    """Leave-one-out max and top-k mean cosine similarity to ``core`` focal patents."""
    sims = cosine_similarity(X)
    np.fill_diagonal(sims, -np.inf)
    sims_to_core = sims[:, core_mask]
    max_sim = sims_to_core.max(axis=1)
    k = min(top_k, sims_to_core.shape[1])
    topk_sim = np.sort(sims_to_core, axis=1)[:, -k:].mean(axis=1)
    return max_sim, topk_sim


def share_truncated(st_model: object, texts: list[str]) -> tuple[float, int]:
    """Return ``(share_exceeding_max_seq_length, max_token_count)`` (Lecture 17 audit)."""
    tokenizer = getattr(st_model, "tokenizer")
    max_len = int(getattr(st_model, "max_seq_length", 512))
    counts = [len(tokenizer.encode(t, truncation=False)) for t in texts]
    return sum(c > max_len for c in counts) / max(len(counts), 1), max(counts, default=0)


def filter_residual_exclusions(
    df: pd.DataFrame,
    exclude_terms: list[str],
    keep_override_terms: list[str] | None = None,
    text_col: str = "text",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split residual candidates into ``(kept_df, excluded_df)`` using negative lexical rules.

    A row is excluded iff its lowercase text matches any term in ``exclude_terms``
    AND does NOT match any term in ``keep_override_terms``.
    """
    if df.empty or not exclude_terms:
        return df.copy(), df.iloc[0:0].copy()

    texts = df[text_col].fillna("").astype(str)
    excl_pattern = "|".join(re.escape(t.strip()) for t in exclude_terms if t.strip())
    if not excl_pattern:
        return df.copy(), df.iloc[0:0].copy()

    excl_mask = texts.str.contains(excl_pattern, case=False, regex=True, na=False)
    override_terms = [t.strip() for t in (keep_override_terms or []) if t.strip()]
    if override_terms:
        keep_pattern = "|".join(re.escape(t) for t in override_terms)
        keep_mask = texts.str.contains(keep_pattern, case=False, regex=True, na=False)
        excl_mask = excl_mask & ~keep_mask

    kept_df = df.loc[~excl_mask].copy().reset_index(drop=True)
    excluded_df = df.loc[excl_mask].copy().reset_index(drop=True)
    return kept_df, excluded_df


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0 Run 03: Semantic Search & Semantic Residual.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment (ignored with --offline).")
    parser.add_argument("--offline", action="store_true", help="Benchmark on gold set only without connecting to PATSTAT.")
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument(
        "--gold-csv",
        default=str(PROJECT_ROOT / "step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo.csv"),
        help="Path to labelled gold CSV or XLSX (final_label, label_1, label_2).",
    )
    parser.add_argument("--model", default=None, help="Override sentence-transformers model name.")
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    sem_cfg = cfg["semantic_search"]
    model_name = args.model or str(sem_cfg["model_name"])
    batch_size = int(sem_cfg.get("batch_size", 64))
    top_k = int(sem_cfg.get("top_k_focal", 3))
    q_thresh = float(sem_cfg.get("threshold_core_quantile", 0.25))
    audit_n = int(sem_cfg.get("residual_audit_size", 30))
    seed = int(sem_cfg.get("random_seed", 42))

    env_label = "OFFLINE" if args.offline else args.env.upper()
    out_dir = ensure_run_dir("run_03_semantic_residual", env=env_label)

    # 1. Load gold set
    labelled_df = load_gold_table(args.gold_csv)
    core_mask = (labelled_df["label"] == "core").to_numpy()
    y_in = (labelled_df["label"] != "no").astype(int).to_numpy()
    if core_mask.sum() < 2 or len(np.unique(y_in)) < 2:
        raise ValueError("Gold set needs at least 2 'core' rows and both positive and 'no' labels.")
    print(f"Loaded {len(labelled_df)} labelled gold families: {labelled_df['label'].value_counts().to_dict()}")

    # 2. Encode TF-IDF vs Patent SBERT-adapt-ub
    tfidf_vec = TfidfVectorizer(
        stop_words=list(ENGLISH_STOP_WORDS | PATENT_STOP_WORDS),
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.7,
        sublinear_tf=True,
    )
    X_gold_tfidf = tfidf_vec.fit_transform(labelled_df["text"])

    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name)
    pct_cut, max_tok = share_truncated(model, labelled_df["text"].tolist())
    print(f"Loaded {model_name} | truncation={pct_cut:.1%} (max={max_tok} tokens)")

    X_gold_sbert = model.encode(
        labelled_df["text"].tolist(),
        batch_size=min(32, batch_size),
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    np.save(out_dir / "X_gold_sbert.npy", X_gold_sbert)

    # 3. Benchmark on gold set (LOO focal similarity + 5-fold CV LogReg)
    max_tfidf, topk_tfidf = focal_scores_loo(X_gold_tfidf, core_mask, top_k=top_k)
    max_sbert, topk_sbert = focal_scores_loo(X_gold_sbert, core_mask, top_k=top_k)

    n_splits = min(5, int(np.bincount(y_in).min()))
    cv = StratifiedKFold(n_splits=max(2, n_splits), shuffle=True, random_state=seed)
    clf = LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000)
    prob_sbert = cross_val_predict(clf, X_gold_sbert, y_in, cv=cv, method="predict_proba")[:, 1]

    bench_df = pd.DataFrame(
        [
            {"Method": "TF-IDF (max focal)", "ROC_AUC": round(roc_auc_score(y_in, max_tfidf), 4), "Avg_Precision": round(average_precision_score(y_in, max_tfidf), 4)},
            {"Method": f"TF-IDF (top-{top_k} focal)", "ROC_AUC": round(roc_auc_score(y_in, topk_tfidf), 4), "Avg_Precision": round(average_precision_score(y_in, topk_tfidf), 4)},
            {"Method": "Patent SBERT (max focal)", "ROC_AUC": round(roc_auc_score(y_in, max_sbert), 4), "Avg_Precision": round(average_precision_score(y_in, max_sbert), 4)},
            {"Method": f"Patent SBERT (top-{top_k} focal)", "ROC_AUC": round(roc_auc_score(y_in, topk_sbert), 4), "Avg_Precision": round(average_precision_score(y_in, topk_sbert), 4)},
            {"Method": "Patent SBERT + LogReg (CV)", "ROC_AUC": round(roc_auc_score(y_in, prob_sbert), 4), "Avg_Precision": round(average_precision_score(y_in, prob_sbert), 4)},
        ]
    )
    bench_path = out_dir / "gold_benchmark.csv"
    bench_df.to_csv(bench_path, index=False)

    labelled_df["sbert_max"] = max_sbert
    labelled_df["sbert_topk"] = topk_sbert
    labelled_df["sbert_prob"] = prob_sbert
    noise_audit = labelled_df.sort_values("sbert_topk")[["docdb_family_id", "label", "sbert_topk", "sbert_max", "title"]].head(15)

    theta = float(np.quantile(labelled_df.loc[core_mask, "sbert_topk"], q_thresh))
    artifacts = [str(bench_path.relative_to(PROJECT_ROOT))]
    tables = [
        ("Gold-Set Benchmark (TF-IDF vs Patent SBERT)", bench_df, 10),
        ("Lowest-Scoring Labelled Patents (Noise Audit)", noise_audit, 15),
    ]
    metrics: dict[str, object] = {
        "gold_labelled_rows": len(labelled_df),
        "gold_core_rows": int(core_mask.sum()),
        "gold_truncation_share": round(pct_cut, 4),
        "sbert_topk_roc_auc": float(bench_df.loc[3, "ROC_AUC"]),
        "sbert_logreg_roc_auc": float(bench_df.loc[4, "ROC_AUC"]),
        "calibrated_theta": round(theta, 4),
    }

    # 4. Live PATSTAT Semantic Residual extraction (when not --offline)
    if not args.offline:
        strict_pi = bool(cfg.get("strict_pi", True))
        prefixes = get_class_prefixes(cfg)
        keywords = get_active_keywords(cfg)
        broad_kws = get_semantic_broad_keywords(cfg)
        pool_cfg = sem_cfg["candidate_pool"]
        years = cfg["years"]

        patstat, db = connect_patstat(env=args.env.upper())
        v12_subq = v12_sector_family_subquery(db, prefixes, keywords, strict_pi=strict_pi)
        v12_fams = set(patstat.df(db.query(v12_subq.c.docdb_family_id))["docdb_family_id"].astype(int))

        cand_cache = out_dir / "candidate_pool_outside_v12.parquet"
        if cand_cache.exists():
            cand_df = pd.read_parquet(cand_cache)
            print(f"Loaded cached candidate pool: {len(cand_df):,} families from {cand_cache}")
        else:
            cand_df = fetch_candidate_pool_outside_v12(
                patstat,
                db,
                v12_fams,
                unconditional_prefixes=pool_cfg["unconditional_prefixes"],
                broad_b25j_prefix=str(pool_cfg["broad_b25j_prefix"]),
                broad_keywords=broad_kws,
                year_min=int(years["min"]),
                year_max=int(years["max"]),
                strict_pi=strict_pi,
            )
            cand_df.to_parquet(cand_cache, index=False)
            print(f"Fetched {len(cand_df):,} candidate families outside v1.2.")

        if not cand_df.empty:
            emb_cache = out_dir / "X_cand_sbert.npy"
            if emb_cache.exists():
                X_cand = np.load(emb_cache)
            else:
                X_cand = model.encode(
                    cand_df["text"].tolist(),
                    batch_size=batch_size,
                    normalize_embeddings=True,
                    show_progress_bar=True,
                )
                np.save(emb_cache, X_cand)

            X_focal = X_gold_sbert[core_mask]
            sims = cosine_similarity(X_cand, X_focal)
            cand_df["sbert_max"] = sims.max(axis=1)
            k = min(top_k, X_focal.shape[0])
            cand_df["sbert_topk"] = np.sort(sims, axis=1)[:, -k:].mean(axis=1)

            clf_full = LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000).fit(X_gold_sbert, y_in)
            cand_df["sbert_prob"] = clf_full.predict_proba(X_cand)[:, 1]

            ranked = cand_df.sort_values("sbert_topk", ascending=False).reset_index(drop=True)
            residual_raw_df = ranked[ranked["sbert_topk"] >= theta].copy()

            excl_cfg = sem_cfg.get("residual_exclusions", {}) or {}
            exclude_terms = [str(t) for t in excl_cfg.get("exclude_terms", [])]
            keep_override_terms = [str(t) for t in excl_cfg.get("keep_override_terms", [])]
            residual_df, excluded_df = filter_residual_exclusions(
                residual_raw_df,
                exclude_terms=exclude_terms,
                keep_override_terms=keep_override_terms,
                text_col="text",
            )
            print(
                f"Semantic residual >= {theta:.4f}: {len(residual_raw_df):,} raw "
                f"-> {len(excluded_df):,} excluded (quadruped/multi-leg filter) "
                f"-> {len(residual_df):,} kept."
            )

            res_path = out_dir / "semantic_residual_families.csv"
            residual_df.to_csv(res_path, index=False)
            artifacts.append(str(res_path.relative_to(PROJECT_ROOT)))

            if not excluded_df.empty:
                excl_path = out_dir / "semantic_residual_excluded.csv"
                excluded_df.to_csv(excl_path, index=False)
                artifacts.append(str(excl_path.relative_to(PROJECT_ROOT)))

            # Check whether v1.2 UNION semantic residual recovers missed seeds!
            hybrid_fams = v12_fams | set(residual_df["docdb_family_id"].astype(int))
            seed_hybrid_df, seed_hybrid_summary = check_seed_recall(db, cfg["seeds"], hybrid_fams)
            seed_h_path = out_dir / "hybrid_seed_recall_report.csv"
            seed_hybrid_df.to_csv(seed_h_path, index=False)
            artifacts.append(str(seed_h_path.relative_to(PROJECT_ROOT)))

            # Export blind audit sample from Semantic Residual
            take_n = min(audit_n, len(residual_df))
            audit_df = residual_df.sample(n=take_n, random_state=seed)[
                ["docdb_family_id", "priority_year", "title", "abstract", "sbert_topk", "sbert_max", "sbert_prob"]
            ].copy()
            for col in ("label_1", "label_2", "final_label", "notes"):
                audit_df[col] = ""
            audit_path = out_dir / "semantic_residual_to_label.csv"
            audit_df.to_csv(audit_path, index=False)
            artifacts.append(str(audit_path.relative_to(PROJECT_ROOT)))

            metrics.update(
                {
                    "v12_families": len(v12_fams),
                    "candidate_pool_outside_v12": len(cand_df),
                    "semantic_residual_raw_families": len(residual_raw_df),
                    "semantic_residual_excluded_families": len(excluded_df),
                    "semantic_residual_families": len(residual_df),
                    "residual_audit_sample_rows": len(audit_df),
                    "hybrid_seed_recall_strict_core": seed_hybrid_summary["strict_core"],
                    "hybrid_seed_recall_broad_all": seed_hybrid_summary["broad_all"],
                }
            )
            tables.append(("Top 20 Semantic Residual Discoveries (Post-Exclusion Filter)", residual_df[["docdb_family_id", "priority_year", "sbert_topk", "sbert_prob", "title"]], 20))
            if not excluded_df.empty:
                tables.append(("Sample Excluded Non-Humanoid Residual Rows (Top 10)", excluded_df[["docdb_family_id", "priority_year", "sbert_topk", "title"]], 10))
            tables.append(("Hybrid (v1.2 U Semantic Residual) Seed Recall", seed_hybrid_df, 20))

    write_run_manifest(
        out_dir,
        run_id=f"STEP0-RUN03-{env_label}",
        script="step0_sector_delimitation/scripts/run_03_semantic_search_residual.py",
        env=env_label,
        parameters={"model_name": model_name, "top_k_focal": top_k, "threshold_core_quantile": q_thresh, "gold_csv": str(args.gold_csv)},
        metrics=metrics,
        artifacts=artifacts,
        tables=tables,
        decision_questions=[
            "Confirm Patent SBERT outperforms TF-IDF on the labelled gold set (ROC-AUC / Avg Precision).",
            "Manually label `semantic_residual_to_label.csv` (30 families) using `core`/`borderline`/`no`.",
            "Run Run 04 (`run_04_residual_audit_and_freeze.py`) to compute the 95% Wilson CI and freeze the Step 0 cohort.",
        ],
        report_filename=f"run_03_{env_label.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
