"""Step 4 — Run 03: Family B — Supervised Predictive ML, Transfer Cohorts & Multimodal Text (`Lecture 29`).

Implements Lecture 29 Part V–VI's Supervised Prediction Framework for Humanoid Robotics:
1. **Strict Chronological Split (`Zero-Leakage`)**:
   - `Train` (`2000-2016`) $\\to$ `Held-Out Temporal Test` (`2017-2019`, complete 3-yr/5-yr citation horizon)
     $\\to$ `Predict` (`2020-2025` newest filings whose future citations are unobserved).
2. **Dual Training Cohort Benchmark (`Lecture 29` Nascent-Sector Humanoid Robotics Q&A)**:
   - **Within-Cohort (`Tabular` & `Multimodal Tabular + sbert-adapt-ub`)**: Trains strictly inside the
     frozen `3,801`-family Humanoid Robotics cohort.
   - **CPC Hierarchy Neighboring Transfer (`B25J` / `B62D57`)**: Borrows historically deeper adjacent
     robotics families (`2000-2016`) via deterministic BigQuery `FARM_FINGERPRINT` sampling and evaluates
     on the **exact same held-out Humanoid Robotics temporal test set (`2017-2019`)**!
3. **Rare-Target Ranking Metrics & Explainability**:
   - Benchmarks L2 Linear/SVM, Random Forest, and HistGradientBoosting against single-feature baselines
     using **PR-AUC (`Average Precision`)**, **Precision@$K$**, **Recall@$K$**, and **Base-Rate Lift**
     (*explicitly rejecting ROC-AUC on imbalanced breakthrough targets!*).
   - Extracts **Permutation PR-AUC Feature Attributions** so Electrolux never receives a black box.
4. **All 4 Firm-Level Aggregation Operators (`Lecture 29 Part V`)**:
   - Compares `mean`, `sum`, `top_decile_share`, and `max_top3` across `2020-2025` predictions.

Outputs (`step4_future_scoring/outputs/run_03_predictive_ml/<env>/`):
    - ml_temporal_benchmark_pr_auc_and_lift.csv
    - ml_feature_explainability_permutation.csv
    - recent_patents_predicted_breakthroughs.csv
    - company_predictive_future_scorecard.csv
    - firm_aggregation_operators_concordance.csv
    - fig_03_predictive_ml_lift_and_explainability.png
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_PIPELINE_CONFIG,
    POLITO_COLORS,
    STEP1_DIR,
    STEP4_DIR,
    ensure_step_run_dir,
    load_pipeline_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.common.tip_helpers import connect_patstat
from src.step3.valuation_metrics import (
    compute_bias_corrected_herfindahl_diversity,
    forward_citations_with_completeness,
    normalise_by_cohort,
)
from src.step4.future_scoring import (
    aggregate_patent_predictions_to_firms,
    run_temporal_predictive_ml_benchmark,
)

CORE_TABULAR_T0_FEATURES = [
    "early_family_size_t0",
    "is_pct",
    "n_inventors",
    "n_cpc4",
    "n_backward_pat_cites",
    "n_npl_cites",
    "originality",
    "no_xy_vulnerability",
]

_SAFE_PREFIX_RE = re.compile(r"^[A-HY][0-9]{2}[A-Z][0-9]*$")


def fetch_cpc_neighbor_transfer_cohort(
    patstat: Any,
    exclude_family_ids: set[int],
    *,
    cpc_prefixes: Sequence[str] = ("B25J", "B62D57"),
    train_window: tuple[int, int] = (2000, 2016),
    horizon_years: int = 3,
    last_citation_year: int = 2025,
    top_quantile: float = 0.80,
    max_families: int = 6000,
) -> pd.DataFrame:
    """Fetch adjacent robotics (`B25J`, `B62D57`) historical training cohort via fast set-based BigQuery SQL."""
    clean_pref = [p.strip().upper() for p in cpc_prefixes if _SAFE_PREFIX_RE.match(p.strip().upper())]
    if not clean_pref:
        return pd.DataFrame()

    or_starts = " OR ".join(f"STARTS_WITH(REPLACE(c.cpc_class_symbol, ' ', ''), '{p}')" for p in clean_pref)
    sql_base = f"""
    WITH cand_fams AS (
      SELECT
        t.docdb_family_id,
        MIN(t.earliest_filing_year) AS priority_year,
        MIN(IF(t.earliest_publn_year < 9999, t.earliest_publn_year, NULL)) AS first_publn_year
      FROM tls201_appln AS t
      JOIN tls224_appln_cpc AS c
        ON c.appln_id = t.appln_id
      WHERE t.appln_id < 900000000
        AND t.ipr_type = 'PI'
        AND t.earliest_filing_year BETWEEN {int(train_window[0])} AND {int(train_window[1])}
        AND ({or_starts})
      GROUP BY t.docdb_family_id
      HAVING first_publn_year IS NOT NULL
         AND first_publn_year + {int(horizon_years)} <= {int(last_citation_year)}
      ORDER BY MOD(ABS(FARM_FINGERPRINT(CAST(t.docdb_family_id AS STRING))), 1000000), t.docdb_family_id
      LIMIT {int(max_families) + 1500}
    ),
    fam_apps AS (
      SELECT
        cf.docdb_family_id,
        cf.priority_year,
        cf.first_publn_year,
        COUNT(DISTINCT IF(a.appln_filing_year <= cf.priority_year + 1, a.appln_id, NULL)) AS early_family_size_t0,
        MAX(IF(TRIM(a.appln_auth) = 'WO' AND STARTS_WITH(TRIM(a.appln_kind), 'W'), 1, 0)) AS is_pct,
        MAX(IF(TRIM(a.appln_auth) = 'EP', 1, 0)) AS has_ep_app
      FROM cand_fams AS cf
      JOIN tls201_appln AS a
        ON a.docdb_family_id = cf.docdb_family_id
      WHERE a.appln_id < 900000000
      GROUP BY cf.docdb_family_id, cf.priority_year, cf.first_publn_year
    ),
    fam_inv AS (
      SELECT
        a.docdb_family_id,
        COUNT(DISTINCT p.person_id) AS n_inventors
      FROM cand_fams AS cf
      JOIN tls201_appln AS a ON a.docdb_family_id = cf.docdb_family_id
      JOIN tls207_pers_appln AS p ON p.appln_id = a.appln_id
      WHERE a.appln_id < 900000000 AND p.invt_seq_nr > 0
      GROUP BY a.docdb_family_id
    ),
    fam_cpc AS (
      SELECT
        a.docdb_family_id,
        ANY_VALUE(SUBSTR(REPLACE(c.cpc_class_symbol, ' ', ''), 1, 4)) AS cpc4,
        COUNT(DISTINCT SUBSTR(REPLACE(c.cpc_class_symbol, ' ', ''), 1, 4)) AS n_cpc4
      FROM cand_fams AS cf
      JOIN tls201_appln AS a ON a.docdb_family_id = cf.docdb_family_id
      JOIN tls224_appln_cpc AS c ON c.appln_id = a.appln_id
      WHERE a.appln_id < 900000000
      GROUP BY a.docdb_family_id
    )
    SELECT
      fa.docdb_family_id,
      fa.priority_year,
      fa.first_publn_year,
      COALESCE(fc.cpc4, 'B25J') AS cpc4,
      GREATEST(fa.early_family_size_t0, 1) AS early_family_size_t0,
      fa.is_pct,
      fa.has_ep_app,
      COALESCE(fi.n_inventors, 1) AS n_inventors,
      COALESCE(fc.n_cpc4, 1) AS n_cpc4
    FROM fam_apps AS fa
    LEFT JOIN fam_inv AS fi ON fi.docdb_family_id = fa.docdb_family_id
    LEFT JOIN fam_cpc AS fc ON fc.docdb_family_id = fa.docdb_family_id
    """
    rows = patstat.sql_query(sql_base, use_legacy_sql=False)
    if not rows:
        return pd.DataFrame()
    tr_df = pd.DataFrame(rows)
    tr_df = tr_df[~tr_df["docdb_family_id"].astype(int).isin(exclude_family_ids)].head(max_families).reset_index(drop=True)
    if tr_df.empty:
        return tr_df

    fids_csv = ", ".join(str(int(x)) for x in tr_df["docdb_family_id"].tolist())

    # Backward citations, NPL, Search Report X/Y, and Originality in set-based SQL
    sql_back = f"""
    SELECT
      t.docdb_family_id,
      COUNT(DISTINCT IF(cit.cited_pat_publn_id > 0 AND cit.cited_pat_publn_id < 900000000, cit.cited_pat_publn_id, NULL)) AS n_backward_pat_cites,
      COUNT(DISTINCT IF(TRIM(CAST(cit.cited_npl_publn_id AS STRING)) NOT IN ('', '0'), cit.cited_npl_publn_id, NULL)) AS n_npl_cites,
      MAX(IF(REGEXP_CONTAINS( COALESCE(cat.citn_categ, ''), r'[XIY]' ), 1, 0)) AS has_xy_search
    FROM tls201_appln AS t
    JOIN tls211_pat_publn AS pub ON pub.appln_id = t.appln_id
    JOIN tls212_citation AS cit ON cit.pat_publn_id = pub.pat_publn_id
    LEFT JOIN tls215_citn_categ AS cat
      ON cat.pat_publn_id = cit.pat_publn_id
     AND cat.citn_replenished = cit.citn_replenished
     AND cat.citn_id = cit.citn_id
    WHERE t.appln_id < 900000000
      AND t.docdb_family_id IN ({fids_csv})
      AND COALESCE(TRIM(cit.citn_origin), '') NOT IN ('EXA', 'OPP', '3RD')
    GROUP BY t.docdb_family_id
    """
    back_rows = patstat.sql_query(sql_back, use_legacy_sql=False)
    back_df = pd.DataFrame(back_rows) if back_rows else pd.DataFrame(columns=["docdb_family_id", "n_backward_pat_cites", "n_npl_cites", "has_xy_search"])

    sql_orig = f"""
    SELECT DISTINCT
      t.docdb_family_id,
      cit.cited_pat_publn_id,
      SUBSTR(REPLACE(c2.cpc_class_symbol, ' ', ''), 1, 4) AS cpc4
    FROM tls201_appln AS t
    JOIN tls211_pat_publn AS pub ON pub.appln_id = t.appln_id
    JOIN tls212_citation AS cit ON cit.pat_publn_id = pub.pat_publn_id
    JOIN tls211_pat_publn AS cpub ON cpub.pat_publn_id = cit.cited_pat_publn_id
    JOIN tls224_appln_cpc AS c2 ON c2.appln_id = cpub.appln_id
    WHERE t.appln_id < 900000000
      AND cit.cited_pat_publn_id > 0 AND cit.cited_pat_publn_id < 900000000
      AND t.docdb_family_id IN ({fids_csv})
      AND COALESCE(TRIM(cit.citn_origin), '') NOT IN ('EXA', 'OPP', '3RD')
    """
    orig_rows = patstat.sql_query(sql_orig, use_legacy_sql=False)
    orig_s = (
        compute_bias_corrected_herfindahl_diversity(pd.DataFrame(orig_rows), id_col="docdb_family_id", class_col="cpc4")
        if orig_rows
        else pd.Series(dtype=float)
    )

    sql_fcit = f"""
    SELECT
      fc.cited_docdb_family_id AS cited_family,
      fc.docdb_family_id AS citing_family,
      MIN(IF(t2.earliest_publn_year < 9999, t2.earliest_publn_year, NULL)) AS citing_publn_year
    FROM tls228_docdb_fam_citn AS fc
    JOIN tls201_appln AS t2 ON t2.docdb_family_id = fc.docdb_family_id
    WHERE t2.appln_id < 900000000
      AND fc.cited_docdb_family_id IN ({fids_csv})
      AND fc.docdb_family_id != fc.cited_docdb_family_id
    GROUP BY fc.cited_docdb_family_id, fc.docdb_family_id
    """
    fcit_rows = patstat.sql_query(sql_fcit, use_legacy_sql=False)
    if fcit_rows:
        fcit_df = pd.DataFrame(fcit_rows).dropna(subset=["citing_publn_year"])
        fcit_df = fcit_df.merge(
            tr_df[["docdb_family_id", "first_publn_year"]].rename(columns={"docdb_family_id": "cited_family"}),
            on="cited_family",
            how="inner",
        )
        fcit_df["lag"] = fcit_df["citing_publn_year"] - fcit_df["first_publn_year"]
    else:
        fcit_df = pd.DataFrame()

    tr_df = tr_df.merge(back_df, on="docdb_family_id", how="left")
    tr_df["n_backward_pat_cites"] = tr_df["n_backward_pat_cites"].fillna(0).astype(int)
    tr_df["n_npl_cites"] = tr_df["n_npl_cites"].fillna(0).astype(int)
    ep_mask = tr_df["has_ep_app"] == 1
    tr_df["has_xy_search"] = np.where(ep_mask, tr_df["has_xy_search"].fillna(0.0), np.nan)
    tr_df["no_xy_vulnerability"] = np.where(ep_mask, 1.0 - tr_df["has_xy_search"], np.nan)
    tr_df["originality"] = tr_df["docdb_family_id"].map(orig_s).fillna(0.0)

    fwd_s = forward_citations_with_completeness(tr_df, fcit_df, w=horizon_years, last_year=last_citation_year)
    norm_s = normalise_by_cohort(fwd_s, tr_df, cohort_cols=("cpc4", "priority_year"))
    q_s = norm_s.groupby(tr_df["priority_year"]).transform(lambda s: s.quantile(top_quantile))
    tr_df["y_breakthrough"] = ((norm_s >= q_s) & (norm_s > 0)).astype(int)
    return tr_df.loc[norm_s.notna()].reset_index(drop=True)


def _pretty_ml_label(track: str, model: str) -> str:
    """Format compact, readable track + model labels without mid-word truncation."""
    t_map = {
        "within_cohort_multimodal_sbert": "Multimodal SBERT",
        "within_cohort_tabular": "Within Tabular",
        "cpc_neighbor_transfer_tabular": "CPC Transfer",
        "single_feature_baseline": "Baseline",
    }
    m_map = {
        "Random_Forest": "RF",
        "Hist_Gradient_Boosting": "HistGB",
        "L2_Linear_Logit_SVM": "L2 Logit",
        "baseline_n_inventors": "n_inventors",
        "baseline_n_npl_cites": "n_npl_cites",
        "baseline_early_family_size_t0": "early_fam_t0",
        "baseline_originality": "originality",
    }
    return f"{t_map.get(track, track)} · {m_map.get(model, model)}"


def plot_ml_benchmark_and_explainability(bench_df: pd.DataFrame, imp_df: pd.DataFrame, out_path: Path) -> str:
    """Plot Held-Out Temporal PR-AUC Benchmark (vs. Base Rate) & Permutation Feature Explainability."""
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.4))

    if not bench_df.empty:
        sub_b = bench_df.head(12).iloc[::-1]
        labels = [_pretty_ml_label(str(r["track"]), str(r["model"])) for _, r in sub_b.iterrows()]
        colors = [
            POLITO_COLORS["grey"] if r["track"] == "single_feature_baseline" else POLITO_COLORS["navy"]
            for _, r in sub_b.iterrows()
        ]
        axes[0].barh(labels, sub_b["pr_auc"], color=colors)
        base_r = float(sub_b["base_rate"].iloc[-1])
        axes[0].axvline(base_r, color=POLITO_COLORS["orange"], ls="--", lw=1.6, label=f"Random Base Rate = {base_r:.2f}")
        axes[0].set_ylim(-0.7, len(sub_b) + 0.45)
        axes[0].set_xlabel("Held-Out Temporal Test PR-AUC (Average Precision)")
        axes[0].set_title("Rare-Target Ranking Benchmark (Anti-ROC Protocol)", fontweight="bold")
        axes[0].legend(frameon=False, fontsize=8.2, loc="upper right")
        axes[0].grid(axis="x", alpha=0.25)

    if not imp_df.empty:
        sub_i = imp_df.head(12).iloc[::-1]
        axes[1].barh(sub_i["feature"], sub_i["permutation_pr_auc_drop"], xerr=sub_i["permutation_std"], color=POLITO_COLORS["teal"], capsize=2.5)
        axes[1].axvline(0.0, color=POLITO_COLORS["grey"], ls="--", lw=1.0)
        axes[1].set_xlabel("Mean PR-AUC Drop Under Feature Permutation (Test Set)")
        axes[1].set_title("Client Explainability: Top t0 Drivers of Predicted Breakthroughs", fontweight="bold")
        axes[1].grid(axis="x", alpha=0.25)

    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 4 Run 03: Supervised Predictive ML & Transfer Cohorts.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="TIP environment.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--from-cache", action="store_true", help="Skip live PATSTAT transfer query if cached or offline.")
    parser.add_argument("--skip-transfer", action="store_true", help="Run strictly offline without querying adjacent CPC transfer cohort.")
    args = parser.parse_args()

    env = args.env.upper()
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    s3, s4 = pipe_cfg["step3"], pipe_cfg["step4"]
    ml_cfg = s4["predictive_ml"]

    tr_win = tuple(int(x) for x in ml_cfg["train_window"])
    te_win = tuple(int(x) for x in ml_cfg["test_window"])
    pr_win = tuple(int(x) for x in ml_cfg["predict_window"])
    horizon_w = int(ml_cfg.get("target_citation_horizon_years", 3))
    top_q = float(ml_cfg.get("target_top_quantile", 0.80))
    cpc_prefs = [str(x) for x in ml_cfg.get("cpc_neighbor_prefixes", ["B25J", "B62D57"])]
    max_tr = 300 if env == "TEST" else int(ml_cfg.get("max_transfer_families", 6000))
    n_pca = int(ml_cfg.get("embedding_pca_components", 16))
    ks = [int(k) for k in ml_cfg.get("precision_at_k", [10, 25, 50])]
    seed = int(ml_cfg.get("random_state", 42))
    prim_op = str(ml_cfg.get("primary_firm_aggregation", "top_decile_share"))
    min_rec = 1 if env == "TEST" else int(s4.get("min_recent_families", 5))
    last_cit_yr = int(s3.get("last_citation_year", 2025))

    r1_dir = ensure_step_run_dir(STEP4_DIR, "run_01_ex_ante_features", env=env)
    ex_ante_path = r1_dir / "ex_ante_patent_features_t0.csv"
    targets_path = r1_dir / "historical_ex_post_targets.csv"
    owners_path = r1_dir / "company_owners_harmonized.csv"

    if not ex_ante_path.is_file() or not targets_path.is_file() or not owners_path.is_file():
        raise FileNotFoundError(
            f"Missing Step 4 Run 01 artifacts at {r1_dir}. Execute `make step4-run01 ENV={env}` first."
        )

    ex_ante_df = pd.read_csv(ex_ante_path)
    targets_df = pd.read_csv(targets_path)
    fam_firm_df = pd.read_csv(owners_path)

    out_dir = ensure_step_run_dir(STEP4_DIR, "run_03_predictive_ml", env=env)
    transfer_cache = out_dir / "raw_cpc_neighbor_transfer_train.csv"

    y_col = "y_breakthrough_3yr" if horizon_w <= 3 else "y_breakthrough_5yr"
    labeled = ex_ante_df.merge(targets_df[["docdb_family_id", y_col]], on="docdb_family_id", how="inner")
    labeled = labeled.dropna(subset=[y_col]).rename(columns={y_col: "y_breakthrough"})

    train_df = labeled[labeled["priority_year"].between(tr_win[0], tr_win[1])].reset_index(drop=True)
    test_df = labeled[labeled["priority_year"].between(te_win[0], te_win[1])].reset_index(drop=True)
    predict_df = ex_ante_df[ex_ante_df["priority_year"].between(pr_win[0], pr_win[1])].reset_index(drop=True)

    # Load cached `sbert-adapt-ub` embeddings from Step 1 Run 04 for Multimodal Track (if present)
    s1_dir = ensure_step_run_dir(STEP1_DIR, "run_04_epab_bertopic", env=env)
    s1_epab_csv = s1_dir / "epab_en_corpus.csv"
    s1_emb_npy = s1_dir / "X_epab_sbert.npy"
    emb_by_fam: dict[int, np.ndarray] | None = None
    if s1_epab_csv.is_file() and s1_emb_npy.is_file():
        ep_corp = pd.read_csv(s1_epab_csv)
        X_sbert = np.load(s1_emb_npy)
        if len(ep_corp) == len(X_sbert) and "docdb_family_id" in ep_corp.columns:
            emb_by_fam = {
                int(fid): X_sbert[idx]
                for idx, fid in enumerate(ep_corp["docdb_family_id"].astype(int).tolist())
            }

    # CPC Hierarchy Neighboring Transfer Cohort (`Lecture 29` Humanoid Robotics Q&A Remedy #2)
    transfer_df = pd.DataFrame()
    if transfer_cache.is_file() and (args.from_cache or args.skip_transfer):
        transfer_df = pd.read_csv(transfer_cache)
    elif not args.from_cache and not args.skip_transfer:
        try:
            print(f"[Step 4 Run 03] Querying adjacent robotics transfer cohort ({cpc_prefs}, {tr_win}) on PATSTAT ({env}) ...")
            patstat, _ = connect_patstat(env=env)
            transfer_df = fetch_cpc_neighbor_transfer_cohort(
                patstat,
                set(ex_ante_df["docdb_family_id"].astype(int).tolist()),
                cpc_prefixes=cpc_prefs,
                train_window=tr_win,
                horizon_years=horizon_w,
                last_citation_year=last_cit_yr,
                top_quantile=top_q,
                max_families=max_tr,
            )
            if not transfer_df.empty:
                transfer_df.to_csv(transfer_cache, index=False)
        except Exception as exc:
            print(f"[Step 4 Run 03] Proceeding without live transfer cohort ({exc}).")

    tab_cols = [c for c in CORE_TABULAR_T0_FEATURES if c in ex_ante_df.columns]
    bench_df, imp_df, pred_scored_df = run_temporal_predictive_ml_benchmark(
        train_df,
        test_df,
        predict_df,
        tab_cols,
        target_col="y_breakthrough",
        embeddings_by_family=emb_by_fam,
        transfer_train_df=transfer_df if not transfer_df.empty else None,
        n_pca_components=n_pca,
        ks=ks,
        random_state=seed,
    )

    firm_pred_df, op_corr_df = aggregate_patent_predictions_to_firms(
        pred_scored_df,
        fam_firm_df,
        min_recent_families=min_rec,
        primary_operator=prim_op,
    )

    bench_out = out_dir / "ml_temporal_benchmark_pr_auc_and_lift.csv"
    imp_out = out_dir / "ml_feature_explainability_permutation.csv"
    pat_pred_out = out_dir / "recent_patents_predicted_breakthroughs.csv"
    firm_pred_out = out_dir / "company_predictive_future_scorecard.csv"
    op_corr_out = out_dir / "firm_aggregation_operators_concordance.csv"

    bench_df.to_csv(bench_out, index=False)
    imp_df.to_csv(imp_out, index=False)
    pred_scored_df.sort_values("pred_breakthrough_prob", ascending=False).to_csv(pat_pred_out, index=False)
    firm_pred_df.to_csv(firm_pred_out, index=False)
    op_corr_df.to_csv(op_corr_out, index=False)

    fig3_rel = plot_ml_benchmark_and_explainability(
        bench_df, imp_df, out_dir / "fig_03_predictive_ml_lift_and_explainability.png"
    )

    best_row = bench_df[bench_df["track"] != "single_feature_baseline"].iloc[0] if not bench_df[bench_df["track"] != "single_feature_baseline"].empty else None
    best_pr_auc = float(best_row["pr_auc"]) if best_row is not None else None
    best_lift = float(best_row["pr_auc_lift_vs_random"]) if best_row is not None and "pr_auc_lift_vs_random" in best_row else None

    write_step_feedback_packet(
        STEP4_DIR,
        out_dir,
        run_id=f"STEP4-RUN03-{env}",
        script="step4_future_scoring/scripts/run_03_predictive_ml_and_multimodal.py",
        env=env,
        parameters={
            "train_window": list(tr_win),
            "test_window": list(te_win),
            "predict_window": list(pr_win),
            "target_horizon_years": horizon_w,
            "target_top_quantile": top_q,
            "primary_firm_aggregation": prim_op,
            "transfer_cohort_rows": len(transfer_df),
        },
        metrics={
            "train_humanoid_rows": len(train_df),
            "test_humanoid_rows": len(test_df),
            "predict_recent_rows": len(predict_df),
            "transfer_robotics_rows": len(transfer_df),
            "winning_ml_track": str(best_row["track"]) if best_row is not None else "none",
            "winning_ml_model": str(best_row["model"]) if best_row is not None else "none",
            "best_test_pr_auc": best_pr_auc,
            "best_pr_auc_lift_vs_random": best_lift,
            "firms_scored_family_b": len(firm_pred_df),
        },
        artifacts=[
            str(bench_out.relative_to(PROJECT_ROOT)),
            str(imp_out.relative_to(PROJECT_ROOT)),
            str(pat_pred_out.relative_to(PROJECT_ROOT)),
            str(firm_pred_out.relative_to(PROJECT_ROOT)),
            str(op_corr_out.relative_to(PROJECT_ROOT)),
            fig3_rel,
        ],
        tables=[
            ("Held-Out Temporal ML Benchmark: PR-AUC, Precision@K & Lift vs. Single-Feature Baselines", bench_df, 16),
            ("Explainability: Top t0 Features by Permutation PR-AUC Drop", imp_df.head(12), 12),
            ("Family B Company Predictive Future Scorecard (`Mean`, `Sum`, `Top-Decile`, `Max/Top-3`)", firm_pred_df.head(25), 25),
            ("Sensitivity Across the 4 Firm Aggregation Operators (`Spearman r_s`)", op_corr_df, 10),
        ],
        decision_questions=[
            "Verify whether CPC Hierarchy Neighboring or Multimodal SBERT improves held-out PR-AUC over within-cohort tabular baselines.",
            "Compare `score_sum` (scale incumbents) vs. `score_top_decile_share` and `score_max_top3` (focused H2 startups).",
            "Proceed to Step 4 Run 04 (`make step4-run04 ENV=PROD`) to synthesize Family A + Family B and build the 2D Magic Quadrant.",
        ],
        report_filename=f"run_03_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
