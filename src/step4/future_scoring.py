"""Pure econometric, rule-based & supervised predictive ML functions for Step 4 (Future Scoring & Magic Quadrant).

Grounded in Official Course Lecture 29 (`29-2026-11-23-predicting-future-value.qmd` &
`IM_Theory_6_Predicting_future_value.pdf`):
1. **Strict Zero-Leakage Feature Hygiene**: Every column in $\\mathbf{X}_{t_0}$ must exist and be final at
   $t_0$ (filing/publication); post-filing extensions, grants, renewals, and forward citations are strictly banned.
2. **Set-Based Global PATSTAT Recombination Novelty (`NR`)**: Single-pass BigQuery `DOCDB`-family pair query
   preventing both reference-set bias and $O(|P|)$ serial round-trip stalls.
3. **Family A — Econometric & Rule-Based Approaches**:
   - Mature-cohort OLS (HC1 robust SEs) & Binomial Logit (IRLS, Odds Ratios, McFadden Pseudo-$R^2$) testing
     which *ex ante* $t_0$ signals statistically anticipate future citations/breakthroughs.
   - Tailored Rule-Based Company Future Scorecard (`Ratio-to-Mean` & `RRF`, inverted `X/Y` search report
     vulnerability, hot subfield acceleration, and econometrically derived weights).
4. **Family B — Supervised Predictive ML & Multimodal Text**:
   - Strict chronological split (`Train -> Temporal Test -> Predict`) benchmarking within-cohort training
     against **CPC Hierarchy Neighboring** transfer (`B25J` / `B62D57`, Lecture 29 Humanoid Robotics Q&A).
   - Evaluates L2 Linear/SVM, Random Forest, and HistGradientBoosting on **PR-AUC**, **Precision@$K$**,
     **Recall@$K$**, and **Base-Rate Lift** (never ROC-AUC on rare breakthrough targets!), with `StandardScaler`
     multimodal fusion (`sbert-adapt-ub`), permutation explainability, and all 4 firm aggregation operators
     (`Mean`, `Sum`, `Top-Decile Share`, `Max/Top-3`).
5. **Cross-Family Synthesis & Gartner 2D Magic Quadrant** ($X$: *Completeness of Vision*, $Y$: *Ability to Execute*).
"""

from __future__ import annotations

from itertools import combinations
import re
from typing import Any, Sequence

import numpy as np
import pandas as pd
from scipy import special, stats
from sklearn.decomposition import PCA
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.preprocessing import StandardScaler

from src.step3.valuation_metrics import combine_scores

_SAFE_MG_RE = re.compile(r"^[A-HY][0-9]{2}[A-Z][0-9]+$")

# Strict Zero-Leakage Contract (`Lecture 29 Part V`): columns forbidden inside X_{t_0}!
FORBIDDEN_EX_POST_COLUMNS: frozenset[str] = frozenset(
    {
        "is_granted",
        "granted",
        "grant_lag",
        "grant_lag_years",
        "family_success",
        "fwd3",
        "fwd5",
        "fwd7",
        "fwd3_norm",
        "fwd5_norm",
        "fwd7_norm",
        "generality",
        "blocking",
        "xi_count",
        "ep_states",
        "max_renewal_year",
        "national_offices",
        "quadrilateral",
        "top1pct_breakthrough",
        "y_hit",
        "y_breakthrough",
    }
)


# ---------------------------------------------------------------------------
# 1. Zero-Leakage Guard, Set-Based Global Recombination (`NR`) & Text Novelty
# ---------------------------------------------------------------------------


def assert_zero_leakage(df: pd.DataFrame, feature_cols: Sequence[str]) -> None:
    """Raise `ValueError` if any *ex post* or future-leaking column appears in `feature_cols` (`Lecture 29`)."""
    leaked = [c for c in feature_cols if c in FORBIDDEN_EX_POST_COLUMNS or c.startswith(("fwd", "y_"))]
    if leaked:
        raise ValueError(
            f"Zero-Leakage Violation (`Lecture 29`): ex-post columns {leaked} cannot be used as t0 features!"
        )
    missing = [c for c in feature_cols if c not in df.columns]
    if missing:
        raise KeyError(f"Missing requested t0 feature columns in DataFrame: {missing}")


def extract_family_cpc_main_group_pairs(fam_cpc_df: pd.DataFrame) -> pd.DataFrame:
    """Generate unordered pairs `(cpc_a, cpc_b)` of distinct CPC main groups per DOCDB family (`Lecture 29`)."""
    if fam_cpc_df.empty:
        return pd.DataFrame(columns=["docdb_family_id", "priority_year", "cpc_a", "cpc_b"])

    df = fam_cpc_df.copy()
    df["mg"] = (
        df["cpc_class_symbol"]
        .astype(str)
        .str.replace(" ", "", regex=False)
        .str.split("/")
        .str[0]
        .str.upper()
    )
    df = df[df["mg"].str.match(_SAFE_MG_RE, na=False)]
    pair_rows: list[dict[str, Any]] = []

    for (fid, yr), grp in df.groupby(["docdb_family_id", "priority_year"]):
        mgs = sorted(set(grp["mg"].tolist()))
        if len(mgs) < 2:
            continue
        for a, b in combinations(mgs, 2):
            pair_rows.append({"docdb_family_id": int(fid), "priority_year": int(yr), "cpc_a": a, "cpc_b": b})
    return pd.DataFrame(pair_rows)


def query_global_cpc_pair_first_years_setbased(
    patstat: Any,
    observed_main_groups: Sequence[str],
    *,
    year_max: int = 2025,
) -> pd.DataFrame:
    """Compute global PATSTAT first priority year for all observed CPC main-group pairs in ONE set-based SQL pass.

    Eliminates the $O(|P|)$ serial BigQuery self-join stall while strictly preserving Lecture 29's
    global PATSTAT reference-set rule (`DOCDB` family level, `appln_id < 900_000_000`).
    """
    clean_mgs = sorted({m.strip().upper() for m in observed_main_groups if _SAFE_MG_RE.match(str(m).strip().upper())})
    if len(clean_mgs) < 2:
        return pd.DataFrame(columns=["cpc_a", "cpc_b", "global_first_year"])

    quoted_in = ", ".join(f"'{m}'" for m in clean_mgs)
    sql = f"""
    WITH fam_mg AS (
      SELECT DISTINCT
        t.docdb_family_id,
        SPLIT(REPLACE(c.cpc_class_symbol, ' ', ''), '/')[SAFE_OFFSET(0)] AS mg
      FROM tls224_appln_cpc AS c
      JOIN tls201_appln AS t
        ON t.appln_id = c.appln_id
      WHERE t.appln_id < 900000000
        AND t.earliest_filing_year BETWEEN 1900 AND {int(year_max)}
        AND SPLIT(REPLACE(c.cpc_class_symbol, ' ', ''), '/')[SAFE_OFFSET(0)] IN ({quoted_in})
    ),
    fam_yr AS (
      SELECT
        docdb_family_id,
        MIN(earliest_filing_year) AS priority_year
      FROM tls201_appln
      WHERE appln_id < 900000000
        AND earliest_filing_year BETWEEN 1900 AND {int(year_max)}
        AND docdb_family_id IN (SELECT DISTINCT docdb_family_id FROM fam_mg)
      GROUP BY docdb_family_id
    )
    SELECT
      a.mg AS cpc_a,
      b.mg AS cpc_b,
      MIN(y.priority_year) AS global_first_year
    FROM fam_mg AS a
    JOIN fam_mg AS b
      ON a.docdb_family_id = b.docdb_family_id
     AND a.mg < b.mg
    JOIN fam_yr AS y
      ON y.docdb_family_id = a.docdb_family_id
    GROUP BY a.mg, b.mg
    """
    rows = patstat.sql_query(sql, use_legacy_sql=False)
    if not rows:
        return pd.DataFrame(columns=["cpc_a", "cpc_b", "global_first_year"])
    out = pd.DataFrame(rows)
    out["global_first_year"] = pd.to_numeric(out["global_first_year"], errors="coerce")
    return out[["cpc_a", "cpc_b", "global_first_year"]]


def flag_novel_recombinations(
    family_pairs_df: pd.DataFrame,
    global_first_year_df: pd.DataFrame,
    *,
    burn_in_year: int = 2005,
) -> pd.Series:
    """Flag families introducing a CPC main-group pair in its **global PATSTAT first year** (`NR`, Lecture 29)."""
    if family_pairs_df.empty or global_first_year_df.empty:
        return pd.Series(dtype=int)

    merged = family_pairs_df.merge(global_first_year_df, on=["cpc_a", "cpc_b"], how="left")
    merged["is_novel_pair"] = (
        merged["global_first_year"].notna()
        & (merged["priority_year"] >= burn_in_year)
        & (merged["priority_year"] <= merged["global_first_year"])
    ).astype(int)
    return merged.groupby("docdb_family_id")["is_novel_pair"].max()


def compute_pre_t0_semantic_novelty(
    families_df: pd.DataFrame,
    emb_family_ids: Sequence[int],
    embeddings: np.ndarray,
    *,
    top_k_neighbors: int = 5,
) -> pd.Series:
    """Compute Kelly et al. (2021) / Lecture 29 *ex ante* semantic novelty strictly against pre-$t_0$ prior art.

    Enforces $L_2$ unit normalization ($\\|\\hat{\\mathbf{u}}_i\\|_2 = 1$) and evaluates $1 - \\overline{\\cos}_{\\text{top-}k}$
    only over families with `priority_year < t_0` (strict Temporal Causality Guard!).
    """
    if families_df.empty or len(emb_family_ids) == 0 or embeddings.size == 0:
        return pd.Series(dtype=float)

    X = np.asarray(embeddings, dtype=np.float64)
    norms = np.linalg.norm(X, axis=1, keepdims=True)
    X_unit = np.divide(X, np.where(norms > 1e-12, norms, 1.0))

    yr_map = families_df.set_index("docdb_family_id")["priority_year"].to_dict()
    fids = np.asarray(emb_family_ids, dtype=int)
    years = np.array([int(yr_map.get(int(fid), 9999)) for fid in fids])

    nov_scores: dict[int, float] = {}
    unique_years = sorted(y for y in set(years) if y < 9999)
    for yr in unique_years:
        cur_mask = years == yr
        prior_mask = years < yr
        if not np.any(prior_mask):
            for fid in fids[cur_mask]:
                nov_scores[int(fid)] = np.nan
            continue
        sim_mat = X_unit[cur_mask] @ X_unit[prior_mask].T
        k = min(top_k_neighbors, sim_mat.shape[1])
        part = np.partition(sim_mat, -k, axis=1)[:, -k:]
        mean_top_sim = part.mean(axis=1)
        for fid, sim_val in zip(fids[cur_mask], mean_top_sim):
            nov_scores[int(fid)] = round(float(1.0 - np.clip(sim_val, -1.0, 1.0)), 4)

    return pd.Series(nov_scores, dtype=float)


# ---------------------------------------------------------------------------
# 2. Family A: Econometric Models & Tailored Rule-Based Future Scorecard
# ---------------------------------------------------------------------------


def fit_econometric_ex_ante_models(
    mature_df: pd.DataFrame,
    feature_cols: Sequence[str],
    *,
    citation_col: str = "fwd5_norm",
    top_quantile: float = 0.80,
) -> tuple[pd.DataFrame, dict[str, Any], dict[str, float]]:
    """Estimate mature-cohort OLS (HC1 robust SEs) & Binomial Logit (IRLS) of future impact on $t_0$ features.

    1. **Model 1 (OLS + HC1 Robust SEs)**: Dependent variable $y_i = \\log(1 + \\text{fwd5\\_norm}_i)$,
       including priority-year cohort demeaning (fixed effects) and standardized $t_0$ predictors.
    2. **Model 2 (Binomial Logit via IRLS)**: Dependent variable $y_i^{\\text{hit}} = \\mathbb{I}(\\text{fwd5\\_norm}_i \\ge q_{\\tau, t})$,
       reporting $\\hat{\\beta}$, robust SE, $z$-stat, $p$-value, Odds Ratio $e^{\\hat{\\beta}}$, and McFadden Pseudo-$R^2$.
    3. Derives empirical econometric weights $w_k^{\\text{econ}} \\propto \\max(t_k^{\\text{OLS}}, 0) + \\max(z_k^{\\text{Logit}}, 0)$.
    """
    assert_zero_leakage(mature_df, feature_cols)
    sub = mature_df.dropna(subset=[citation_col]).copy()
    if len(sub) < max(len(feature_cols) + 5, 12):
        empty_weights = {c: round(1.0 / len(feature_cols), 4) for c in feature_cols}
        return pd.DataFrame(), {"status": "insufficient_mature_rows", "n_obs": int(len(sub))}, empty_weights

    # Standardize t0 features (z-score) so coefficients represent 1-SD marginal effects
    X_raw = sub[list(feature_cols)].apply(pd.to_numeric, errors="coerce")
    X_filled = X_raw.fillna(X_raw.median()).fillna(0.0)
    means = X_filled.mean(axis=0)
    stds = X_filled.std(axis=0, ddof=0).replace(0.0, 1.0)
    Z = ((X_filled - means) / stds).to_numpy(dtype=np.float64)
    n, p = Z.shape

    # Priority-year within-transformation (Fixed Effects) for continuous log(1 + fwd5_norm)
    y_cont = np.log1p(np.clip(sub[citation_col].to_numpy(dtype=np.float64), 0.0, None))
    if "priority_year" in sub.columns:
        yr_s = sub["priority_year"]
        y_fe = y_cont - pd.Series(y_cont, index=sub.index).groupby(yr_s).transform("mean").to_numpy()
        Z_fe = np.column_stack(
            [pd.Series(Z[:, j], index=sub.index).groupby(yr_s).transform(lambda s: s - s.mean()).to_numpy() for j in range(p)]
        )
    else:
        y_fe = y_cont - y_cont.mean()
        Z_fe = Z - Z.mean(axis=0, keepdims=True)

    # OLS with small ridge floor (1e-8) only if collinear, plus White HC1 robust covariance
    xtx = Z_fe.T @ Z_fe + 1e-8 * np.eye(p)
    xtx_inv = np.linalg.pinv(xtx)
    beta_ols = xtx_inv @ (Z_fe.T @ y_fe)
    resid = y_fe - Z_fe @ beta_ols
    dof = max(n - p - 1, 1)
    hc1_scale = n / float(dof)
    meat = (Z_fe * (resid[:, None] ** 2)).T @ Z_fe
    cov_hc1 = hc1_scale * (xtx_inv @ meat @ xtx_inv)
    se_ols = np.sqrt(np.clip(np.diag(cov_hc1), 1e-12, None))
    t_ols = beta_ols / se_ols
    p_ols = 2.0 * stats.t.sf(np.abs(t_ols), df=dof)
    tss = float(np.sum((y_fe - y_fe.mean()) ** 2))
    r2_within = float(1.0 - np.sum(resid ** 2) / tss) if tss > 0 else 0.0

    # Binary breakthrough target (top quantile within priority_year cohort)
    if "priority_year" in sub.columns:
        q_thr = sub.groupby("priority_year")[citation_col].transform(lambda s: s.quantile(top_quantile))
    else:
        q_thr = pd.Series(float(sub[citation_col].quantile(top_quantile)), index=sub.index)
    y_bin = ((sub[citation_col] >= q_thr) & (sub[citation_col] > 0)).astype(np.float64).to_numpy()

    # Penalized IRLS (Newton-Raphson with tiny L2=1e-4 for separation stability) for Binomial Logit
    X_design = np.column_stack([np.ones(n), Z])
    beta_log = np.zeros(p + 1, dtype=np.float64)
    reg_diag = np.diag([0.0] + [1e-4] * p)
    for _ in range(35):
        eta = np.clip(X_design @ beta_log, -20.0, 20.0)
        mu = special.expit(eta)
        w_irls = np.clip(mu * (1.0 - mu), 1e-6, None)
        grad = X_design.T @ (y_bin - mu) - reg_diag @ beta_log
        hess = (X_design * w_irls[:, None]).T @ X_design + reg_diag
        step = np.linalg.pinv(hess) @ grad
        beta_log = beta_log + step
        if float(np.max(np.abs(step))) < 1e-6:
            break

    eta_hat = np.clip(X_design @ beta_log, -20.0, 20.0)
    mu_hat = np.clip(special.expit(eta_hat), 1e-9, 1.0 - 1e-9)
    w_hat = np.clip(mu_hat * (1.0 - mu_hat), 1e-6, None)
    cov_log = np.linalg.pinv((X_design * w_hat[:, None]).T @ X_design + reg_diag)
    se_log = np.sqrt(np.clip(np.diag(cov_log), 1e-12, None))[1:]
    b_log = beta_log[1:]
    z_log = b_log / se_log
    p_log = 2.0 * stats.norm.sf(np.abs(z_log))
    ame_factor = float(np.mean(w_hat))
    ame_log = b_log * ame_factor

    ll_full = float(np.sum(y_bin * np.log(mu_hat) + (1.0 - y_bin) * np.log(1.0 - mu_hat)))
    p_bar = float(np.clip(np.mean(y_bin), 1e-6, 1.0 - 1e-6))
    ll_null = float(n * (p_bar * np.log(p_bar) + (1.0 - p_bar) * np.log(1.0 - p_bar)))
    pseudo_r2 = float(1.0 - ll_full / ll_null) if ll_null < 0 else 0.0

    rows = []
    raw_emp_w: dict[str, float] = {}
    for idx, col in enumerate(feature_cols):
        pos_signal = max(float(t_ols[idx]), 0.0) + max(float(z_log[idx]), 0.0)
        raw_emp_w[col] = pos_signal
        rows.append(
            {
                "ex_ante_feature": col,
                "ols_beta_1sd": round(float(beta_ols[idx]), 4),
                "ols_hc1_se": round(float(se_ols[idx]), 4),
                "ols_t_stat": round(float(t_ols[idx]), 3),
                "ols_p_value": round(float(p_ols[idx]), 4),
                "logit_beta_1sd": round(float(b_log[idx]), 4),
                "logit_se": round(float(se_log[idx]), 4),
                "logit_z_stat": round(float(z_log[idx]), 3),
                "logit_p_value": round(float(p_log[idx]), 4),
                "logit_odds_ratio": round(float(np.exp(np.clip(b_log[idx], -5.0, 5.0))), 4),
                "logit_avg_marginal_effect": round(float(ame_log[idx]), 4),
            }
        )

    tot_sig = sum(raw_emp_w.values())
    if tot_sig > 1e-6:
        emp_weights = {k: round(v / tot_sig, 4) for k, v in raw_emp_w.items()}
    else:
        emp_weights = {k: round(1.0 / len(feature_cols), 4) for k in feature_cols}

    coef_df = pd.DataFrame(rows)
    fit_stats = {
        "n_mature_families": int(n),
        "ols_within_r2": round(r2_within, 4),
        "logit_breakthrough_base_rate": round(p_bar, 4),
        "logit_mcfadden_pseudo_r2": round(pseudo_r2, 4),
    }
    return coef_df, fit_stats, emp_weights


def compute_company_future_scorecard(
    patent_ex_ante_df: pd.DataFrame,
    fam_firm_all_df: pd.DataFrame,
    *,
    future_window: tuple[int, int],
    prior_window: tuple[int, int],
    hot_subfields: Sequence[str],
    future_weights: dict[str, float],
    econometric_feature_weights: dict[str, float] | None = None,
    min_recent_families: int = 8,
    method: str = "rrf",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build Lecture 29's *ex ante* Econometric & Rule-Based Company Future Scorecard + Startup Watchlist.

    Strictly uses ONLY $t_0$ *ex ante* observables (`Zero-Leakage Rule`!).
    Returns `(company_scorecard_df, startup_boutique_df)`.
    """
    ex_ante_check = [
        c
        for c in ("novel_recomb", "originality", "n_npl_cites", "claim_1_breadth_inv", "has_xy_search", "semantic_novelty_t0")
        if c in patent_ex_ante_df.columns
    ]
    assert_zero_leakage(patent_ex_ante_df, ex_ante_check)

    merged = fam_firm_all_df.merge(patent_ex_ante_df, on="docdb_family_id", how="inner")
    rec = merged[merged["priority_year"].between(future_window[0], future_window[1])].copy()
    pri = merged[merged["priority_year"].between(prior_window[0], prior_window[1])].copy()

    if rec.empty:
        return pd.DataFrame(), pd.DataFrame()

    orig_q90 = rec.groupby("priority_year")["originality"].transform(lambda s: s.quantile(0.90))
    rec["very_original"] = ((rec["originality"] >= orig_q90) & (rec["originality"] > 0)).astype(float)
    rec["close_to_science"] = (rec["n_npl_cites"].fillna(0) > 0).astype(float)
    if "semantic_novelty_t0" not in rec.columns:
        rec["semantic_novelty_t0"] = np.nan

    hot_set = set(hot_subfields)
    if hot_set and "cpc4" in rec.columns:
        rec_hot = rec[rec["cpc4"].isin(hot_set)].groupby("firm")["docdb_family_id"].nunique()
        pri_hot = pri[pri["cpc4"].isin(hot_set)].groupby("firm")["docdb_family_id"].nunique()
    else:
        rec_hot = rec.groupby("firm")["docdb_family_id"].nunique()
        pri_hot = pri.groupby("firm")["docdb_family_id"].nunique()

    def _build_panel(firm_subset: list[str]) -> pd.DataFrame:
        if not firm_subset:
            return pd.DataFrame()
        agg = (
            rec[rec["firm"].isin(firm_subset)]
            .groupby("firm")
            .agg(
                recent_families=("docdb_family_id", "nunique"),
                novelty_share=("novel_recomb", "mean"),
                originality_top10_share=("very_original", "mean"),
                science_share=("close_to_science", "mean"),
                semantic_novelty_mean=("semantic_novelty_t0", "mean"),
                claim1_breadth_mean=("claim_1_breadth_inv", "mean"),
                xy_search_share=("has_xy_search", "mean"),
            )
        )

        def _ratio_to_mean(s: pd.Series) -> pd.Series:
            s_fill = s.fillna(s.mean() if s.notna().any() else 0.0)
            m = float(s_fill.mean())
            return (s_fill / m) if m > 0 else pd.Series(1.0, index=s.index)

        sc = pd.DataFrame(index=agg.index)
        sc["recent_families"] = agg["recent_families"].astype(int)
        sc["novelty_recomb"] = _ratio_to_mean(agg["novelty_share"]).round(3)
        sc["originality_top10"] = _ratio_to_mean(agg["originality_top10_share"]).round(3)
        sc["science_closeness"] = _ratio_to_mean(agg["science_share"]).round(3)
        sc["semantic_novelty_ratio"] = _ratio_to_mean(agg["semantic_novelty_mean"]).round(3)

        r_h = rec_hot.reindex(agg.index).fillna(0.0)
        p_h = pri_hot.reindex(agg.index).fillna(0.0)
        sc["hot_subfield_growth"] = ((r_h + 1.0) / (p_h + 1.0)).round(3)

        breadth_ratio = _ratio_to_mean(agg["claim1_breadth_mean"])
        # Keep non-EP NaNs intact until after inversion so missing EP search reports stay exact 1.0 neutral
        xy_obs = agg["xy_search_share"]
        xy_mean = float(xy_obs.mean()) if xy_obs.notna().any() else 0.0
        few_xy_inv = (xy_mean / xy_obs.clip(lower=0.05)) if xy_mean > 0 else pd.Series(1.0, index=agg.index)
        sc["claim1_breadth_and_legal"] = (0.5 * breadth_ratio + 0.5 * _ratio_to_mean(few_xy_inv)).round(3)

        sc["future_rule_mean"] = combine_scores(sc, future_weights, method="mean")
        sc["future_rule_rrf"] = combine_scores(sc, future_weights, method="rrf")

        if econometric_feature_weights:
            # Map patent-level econometric feature weights onto company scorecard dimensions
            econ_dim_w = {
                "novelty_recomb": econometric_feature_weights.get("novel_recomb", 0.20)
                + econometric_feature_weights.get("semantic_novelty_t0", 0.05),
                "originality_top10": econometric_feature_weights.get("originality", 0.20),
                "science_closeness": econometric_feature_weights.get("n_npl_cites", 0.15),
                "hot_subfield_growth": future_weights.get("hot_subfield_growth", 0.25),
                "claim1_breadth_and_legal": econometric_feature_weights.get("claim_1_breadth_inv", 0.10)
                + econometric_feature_weights.get("no_xy_vulnerability", 0.10),
            }
            sc["future_econometric_rrf"] = combine_scores(sc, econ_dim_w, method=method)
        else:
            sc["future_econometric_rrf"] = sc["future_rule_rrf"] if method == "rrf" else sc["future_rule_mean"]

        sc["future_score_econometric_primary"] = (
            sc["future_rule_rrf"] if method == "rrf" else sc["future_rule_mean"]
        )
        return sc.sort_values("future_score_econometric_primary", ascending=False).reset_index()

    firm_rec_n = rec.groupby("firm")["docdb_family_id"].nunique()
    eligible_firms = firm_rec_n[firm_rec_n >= min_recent_families].index.tolist()
    if not eligible_firms:
        eligible_firms = firm_rec_n.head(15).index.tolist()

    boutique_firms = firm_rec_n[(firm_rec_n >= 2) & (~firm_rec_n.index.isin(eligible_firms))].index.tolist()
    return _build_panel(eligible_firms), _build_panel(boutique_firms)


# ---------------------------------------------------------------------------
# 3. Family B: Supervised Predictive ML, Transfer Cohorts & Multimodal Text
# ---------------------------------------------------------------------------


def evaluate_rare_target_ranking_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    *,
    ks: Sequence[int] = (10, 25, 50),
) -> dict[str, float]:
    """Compute PR-AUC (`Average Precision`), Precision@$K$, Recall@$K$, and Base-Rate Lift (`Lecture 29`).

    Explicitly avoids ROC-AUC, which rewards predicting abundant zeros when breakthroughs are rare!
    """
    y_t = np.asarray(y_true, dtype=int)
    y_p = np.asarray(y_prob, dtype=float)
    n = len(y_t)
    n_pos = int(y_t.sum())
    base_rate = float(n_pos / max(n, 1))

    if n == 0 or n_pos == 0 or n_pos == n:
        out: dict[str, float] = {"n_eval": float(n), "base_rate": round(base_rate, 4), "pr_auc": round(base_rate, 4)}
        for k in ks:
            out[f"precision_at_{k}"] = 0.0
            out[f"recall_at_{k}"] = 0.0
            out[f"lift_at_{k}"] = 0.0
        return out

    pr_auc = float(average_precision_score(y_t, y_p))
    order = np.argsort(-y_p, kind="mergesort")
    y_sorted = y_t[order]

    out = {
        "n_eval": float(n),
        "base_rate": round(base_rate, 4),
        "pr_auc": round(pr_auc, 4),
        "pr_auc_lift_vs_random": round(pr_auc / max(base_rate, 1e-6), 3),
    }
    for k in ks:
        k_eff = min(int(k), n)
        hits = int(y_sorted[:k_eff].sum())
        prec_k = hits / float(max(k_eff, 1))
        rec_k = hits / float(max(n_pos, 1))
        out[f"precision_at_{k}"] = round(prec_k, 4)
        out[f"recall_at_{k}"] = round(rec_k, 4)
        out[f"lift_at_{k}"] = round(prec_k / max(base_rate, 1e-6), 3)
    return out


def build_multimodal_feature_matrix(
    df: pd.DataFrame,
    tabular_cols: Sequence[str],
    *,
    embeddings_by_family: dict[int, np.ndarray] | None = None,
    n_pca_components: int = 16,
    fit_state: dict[str, Any] | None = None,
    random_state: int = 42,
) -> tuple[np.ndarray, list[str], dict[str, Any]]:
    """Build standardized $t_0$ tabular or multimodal (`tabular + sbert-adapt-ub`) matrix (`Lecture 29 Part VI`).

    Fits median imputation, `StandardScaler`, and `PCA` strictly on the training split (`fit_state=None`),
    then applies those frozen parameters to held-out temporal test and recent prediction splits!
    """
    assert_zero_leakage(df, tabular_cols)
    X_tab = df[list(tabular_cols)].apply(pd.to_numeric, errors="coerce")

    if fit_state is None:
        medians = X_tab.median().fillna(0.0)
        tab_scaler = StandardScaler()
        X_tab_scaled = tab_scaler.fit_transform(X_tab.fillna(medians))
        state: dict[str, Any] = {
            "medians": medians,
            "tab_scaler": tab_scaler,
            "use_embeddings": embeddings_by_family is not None and len(embeddings_by_family) > 0,
        }
        feat_names = list(tabular_cols)
        if state["use_embeddings"]:
            assert embeddings_by_family is not None
            dim = len(next(iter(embeddings_by_family.values())))
            raw_emb = np.vstack(
                [embeddings_by_family.get(int(fid), np.zeros(dim, dtype=np.float32)) for fid in df["docdb_family_id"]]
            )
            k_pca = max(1, min(int(n_pca_components), raw_emb.shape[0] - 1, raw_emb.shape[1]))
            pca = PCA(n_components=k_pca, random_state=random_state)
            emb_proj = pca.fit_transform(raw_emb)
            emb_scaler = StandardScaler()
            emb_scaled = emb_scaler.fit_transform(emb_proj)
            state.update({"emb_dim": dim, "pca": pca, "emb_scaler": emb_scaler, "k_pca": k_pca})
            feat_names.extend([f"sbert_pca_{i+1}" for i in range(k_pca)])
            X_full = np.hstack([X_tab_scaled, emb_scaled])
        else:
            X_full = X_tab_scaled
        state["feature_names"] = feat_names
        return X_full, feat_names, state

    X_tab_scaled = fit_state["tab_scaler"].transform(X_tab.fillna(fit_state["medians"]))
    if fit_state.get("use_embeddings"):
        dim = int(fit_state["emb_dim"])
        emb_map = embeddings_by_family or {}
        raw_emb = np.vstack([emb_map.get(int(fid), np.zeros(dim, dtype=np.float32)) for fid in df["docdb_family_id"]])
        emb_proj = fit_state["pca"].transform(raw_emb)
        emb_scaled = fit_state["emb_scaler"].transform(emb_proj)
        X_full = np.hstack([X_tab_scaled, emb_scaled])
    else:
        X_full = X_tab_scaled
    return X_full, list(fit_state["feature_names"]), fit_state


def run_temporal_predictive_ml_benchmark(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    predict_df: pd.DataFrame,
    tabular_cols: Sequence[str],
    *,
    target_col: str = "y_breakthrough",
    embeddings_by_family: dict[int, np.ndarray] | None = None,
    transfer_train_df: pd.DataFrame | None = None,
    n_pca_components: int = 16,
    ks: Sequence[int] = (10, 25, 50),
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Benchmark temporal ML classifiers & transfer cohorts (`Lecture 29 Part V-VI`) and score newest filings.

    Compares:
    1. Single-feature *ex ante* baselines (`originality`, `early_family_size_t0`, `n_inventors`).
    2. Within-cohort chronological split (`tabular` & `multimodal` with `sbert-adapt-ub`).
    3. **CPC Hierarchy Neighboring Transfer** (`Humanoid U Broader B25J/B62D57` historical training cohort
       evaluated on the exact same held-out Humanoid temporal test split!).

    Returns `(benchmark_metrics_df, feature_importance_df, predict_scored_df)`.
    """
    assert_zero_leakage(train_df, tabular_cols)
    assert_zero_leakage(test_df, tabular_cols)
    assert_zero_leakage(predict_df, tabular_cols)

    y_train = train_df[target_col].astype(int).to_numpy()
    y_test = test_df[target_col].astype(int).to_numpy()

    bench_rows: list[dict[str, Any]] = []

    # 1. Mandatory Single-Feature Baselines on Held-Out Test Set (`Lecture 29`)
    for base_col in ("originality", "early_family_size_t0", "n_inventors", "n_npl_cites"):
        if base_col in test_df.columns:
            scores = pd.to_numeric(test_df[base_col], errors="coerce").fillna(0.0).to_numpy()
            m = evaluate_rare_target_ranking_metrics(y_test, scores, ks=ks)
            bench_rows.append({"track": "single_feature_baseline", "model": f"baseline_{base_col}", **m})

    def _make_classifiers() -> list[tuple[str, Any]]:
        return [
            (
                "L2_Linear_Logit_SVM",
                LogisticRegression(C=0.5, class_weight="balanced", max_iter=500, random_state=random_state),
            ),
            (
                "Random_Forest",
                RandomForestClassifier(
                    n_estimators=200,
                    max_depth=6,
                    min_samples_leaf=4,
                    class_weight="balanced_subsample",
                    random_state=random_state,
                    n_jobs=2,
                ),
            ),
            (
                "Hist_Gradient_Boosting",
                HistGradientBoostingClassifier(
                    max_iter=120,
                    max_depth=4,
                    learning_rate=0.06,
                    min_samples_leaf=8,
                    random_state=random_state,
                ),
            ),
        ]

    regimes: list[tuple[str, pd.DataFrame, dict[int, np.ndarray] | None]] = [
        ("within_cohort_tabular", train_df, None),
    ]
    if embeddings_by_family:
        regimes.append(("within_cohort_multimodal_sbert", train_df, embeddings_by_family))
    if transfer_train_df is not None and not transfer_train_df.empty:
        combined_tr = pd.concat([train_df, transfer_train_df], ignore_index=True).drop_duplicates("docdb_family_id")
        regimes.append(("cpc_neighbor_transfer_tabular", combined_tr, None))

    best_score = -1.0
    best_bundle: dict[str, Any] | None = None

    for track_name, tr_data, emb_map in regimes:
        y_tr = tr_data[target_col].astype(int).to_numpy()
        if len(np.unique(y_tr)) < 2:
            continue
        X_tr, feat_names, state = build_multimodal_feature_matrix(
            tr_data,
            tabular_cols,
            embeddings_by_family=emb_map,
            n_pca_components=n_pca_components,
            fit_state=None,
            random_state=random_state,
        )
        X_te, _, _ = build_multimodal_feature_matrix(
            test_df, tabular_cols, embeddings_by_family=emb_map, fit_state=state
        )

        for clf_name, clf in _make_classifiers():
            clf.fit(X_tr, y_tr)
            prob_te = clf.predict_proba(X_te)[:, 1]
            m = evaluate_rare_target_ranking_metrics(y_test, prob_te, ks=ks)
            bench_rows.append({"track": track_name, "model": clf_name, **m})

            rank_key = float(m["pr_auc"]) + 0.01 * float(m.get(f"lift_at_{ks[0]}", 0.0))
            if rank_key > best_score:
                best_score = rank_key
                best_bundle = {
                    "track": track_name,
                    "model_name": clf_name,
                    "clf": clf,
                    "state": state,
                    "emb_map": emb_map,
                    "X_te": X_te,
                    "feat_names": feat_names,
                }

    bench_df = pd.DataFrame(bench_rows).sort_values("pr_auc", ascending=False).reset_index(drop=True)

    # Score newest filings (`predict_df`) & compute Explainable Feature Attributions (`Lecture 29`)
    pred_out = predict_df[["docdb_family_id", "priority_year"]].copy()
    if "cpc4" in predict_df.columns:
        pred_out["cpc4"] = predict_df["cpc4"]

    if best_bundle is None:
        pred_out["pred_breakthrough_prob"] = 0.5
        pred_out["selected_ml_track"] = "fallback_uniform"
        pred_out["selected_ml_model"] = "none"
        return bench_df, pd.DataFrame(), pred_out

    X_pred, _, _ = build_multimodal_feature_matrix(
        predict_df,
        tabular_cols,
        embeddings_by_family=best_bundle["emb_map"],
        fit_state=best_bundle["state"],
    )
    win_clf = best_bundle["clf"]
    pred_out["pred_breakthrough_prob"] = np.round(win_clf.predict_proba(X_pred)[:, 1], 5)
    pred_out["selected_ml_track"] = best_bundle["track"]
    pred_out["selected_ml_model"] = best_bundle["model_name"]

    # Permutation PR-AUC Attribution on Held-Out Test Set (Model-Agnostic Explainability!)
    feat_names = best_bundle["feat_names"]
    if len(np.unique(y_test)) >= 2 and len(test_df) >= 10:
        perm = permutation_importance(
            win_clf,
            best_bundle["X_te"],
            y_test,
            scoring="average_precision",
            n_repeats=8,
            random_state=random_state,
        )
        imp_vals = perm.importances_mean
        imp_std = perm.importances_std
    else:
        imp_vals = np.zeros(len(feat_names))
        imp_std = np.zeros(len(feat_names))

    linear_w = (
        win_clf.coef_.ravel()
        if hasattr(win_clf, "coef_")
        else getattr(win_clf, "feature_importances_", np.zeros(len(feat_names)))
    )
    imp_df = (
        pd.DataFrame(
            {
                "feature": feat_names,
                "permutation_pr_auc_drop": np.round(imp_vals, 5),
                "permutation_std": np.round(imp_std, 5),
                "native_weight_or_gain": np.round(linear_w, 5),
            }
        )
        .sort_values("permutation_pr_auc_drop", ascending=False)
        .reset_index(drop=True)
    )
    return bench_df, imp_df, pred_out


def aggregate_patent_predictions_to_firms(
    predict_scored_df: pd.DataFrame,
    fam_firm_all_df: pd.DataFrame,
    *,
    min_recent_families: int = 8,
    primary_operator: str = "top_decile_share",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aggregate patent breakthrough probabilities $\\hat{p}_i$ to firms across all 4 Lecture 29 operators:

    - `mean`: Average portfolio quality (favors focused startups)
    - `sum`: Total aggregate breakthrough volume (favors scale incumbents)
    - `top_decile_share`: Share of firm's recent patents in the cohort top 10% of $\\hat{p}_i$
    - `max_top3`: Mean of firm's top-3 predicted patents (blockbuster potential)
    """
    if predict_scored_df.empty or fam_firm_all_df.empty:
        return pd.DataFrame(), pd.DataFrame()

    df = predict_scored_df.copy()
    q90 = float(df["pred_breakthrough_prob"].quantile(0.90))
    df["is_pred_top10pct"] = ((df["pred_breakthrough_prob"] >= q90) & (df["pred_breakthrough_prob"] > 0)).astype(float)

    merged = fam_firm_all_df.merge(df, on="docdb_family_id", how="inner")
    if merged.empty:
        return pd.DataFrame(), pd.DataFrame()

    firm_n = merged.groupby("firm")["docdb_family_id"].nunique()
    keep = firm_n[firm_n >= min_recent_families].index.tolist()
    if not keep:
        keep = firm_n.head(15).index.tolist()

    sub = merged[merged["firm"].isin(keep)]
    agg = (
        sub.groupby("firm")
        .agg(
            recent_families=("docdb_family_id", "nunique"),
            pred_mean=("pred_breakthrough_prob", "mean"),
            pred_sum=("pred_breakthrough_prob", "sum"),
            pred_top_decile_share=("is_pred_top10pct", "mean"),
            pred_max_top3=(
                "pred_breakthrough_prob",
                lambda s: float(np.sort(s.to_numpy())[-3:].mean()),
            ),
        )
        .round(4)
    )

    op_col_map = {
        "mean": "pred_mean",
        "sum": "pred_sum",
        "top_decile_share": "pred_top_decile_share",
        "max_top3": "pred_max_top3",
    }
    chosen_col = op_col_map.get(primary_operator, "pred_top_decile_share")

    # Convert each operator into a comparable [0, 100] RRF-scaled score (`100 = rank 1`)
    c = len(agg)
    for op_name, col in op_col_map.items():
        pos = agg[col].rank(ascending=False, method="average")
        agg[f"score_{op_name}"] = (100.0 * (c + 1.0) / (c + pos)).round(2)

    agg["future_score_predictive_primary"] = agg[f"score_{primary_operator if primary_operator in op_col_map else 'top_decile_share'}"]

    # Operator sensitivity concordance matrix
    op_cols = [f"score_{k}" for k in op_col_map]
    corr_rows = []
    for a, b in combinations(op_cols, 2):
        rho, pval = stats.spearmanr(agg[a], agg[b]) if len(agg) >= 3 else (np.nan, np.nan)
        corr_rows.append(
            {
                "operator_a": a.replace("score_", ""),
                "operator_b": b.replace("score_", ""),
                "spearman_r": round(float(rho), 4) if pd.notna(rho) else np.nan,
                "p_value": round(float(pval), 4) if pd.notna(pval) else np.nan,
            }
        )
    return agg.sort_values("future_score_predictive_primary", ascending=False).reset_index(), pd.DataFrame(corr_rows)


# ---------------------------------------------------------------------------
# 4. Cross-Family Concordance & Gartner 2D Magic Quadrant (`Step 4 Run 04`)
# ---------------------------------------------------------------------------


def synthesize_econometric_and_predictive_future(
    econ_df: pd.DataFrame,
    pred_df: pd.DataFrame,
    *,
    blend_weights: dict[str, float] | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Combine Family A (Econometric / Rule-Based) and Family B (Predictive ML) Future Scores & audit concordance."""
    bw = blend_weights or {"econometric_rule_based": 0.50, "predictive_ml": 0.50}
    w_e = float(bw.get("econometric_rule_based", 0.50))
    w_p = float(bw.get("predictive_ml", 0.50))
    w_tot = max(w_e + w_p, 1e-6)
    w_e, w_p = w_e / w_tot, w_p / w_tot

    if econ_df.empty and pred_df.empty:
        return pd.DataFrame(), {"concordance_spearman_r": None}

    if pred_df.empty:
        out = econ_df.copy()
        out["future_score_predictive_primary"] = np.nan
        out["future_score_primary"] = out["future_score_econometric_primary"]
        return out, {"concordance_spearman_r": None, "firms_compared": 0}

    pred_keep = [
        c
        for c in ("firm", "pred_mean", "pred_sum", "pred_top_decile_share", "pred_max_top3", "future_score_predictive_primary")
        if c in pred_df.columns
    ]
    merged = pd.merge(econ_df, pred_df[pred_keep], on="firm", how="outer")

    # Normalize both onto percentile [0, 100] scale before blending when both exist, preserving single-axis fallback
    e_col = "future_score_econometric_primary"
    p_col = "future_score_predictive_primary"
    both = merged[e_col].notna() & merged[p_col].notna()
    if int(both.sum()) >= 3:
        rho, pval = stats.spearmanr(merged.loc[both, e_col], merged.loc[both, p_col])
    else:
        rho, pval = np.nan, np.nan

    merged["future_score_primary"] = np.where(
        both,
        (w_e * merged[e_col] + w_p * merged[p_col]).round(2),
        merged[e_col].fillna(merged[p_col]).round(2),
    )
    merged["rank_econometric"] = merged[e_col].rank(ascending=False, method="min")
    merged["rank_predictive"] = merged[p_col].rank(ascending=False, method="min")
    merged["paradigm_rank_gap"] = (merged["rank_econometric"] - merged["rank_predictive"]).abs()

    stats_out = {
        "firms_compared": int(both.sum()),
        "concordance_spearman_r": round(float(rho), 4) if pd.notna(rho) else None,
        "concordance_p_value": round(float(pval), 4) if pd.notna(pval) else None,
        "blend_weight_econometric": round(w_e, 3),
        "blend_weight_predictive": round(w_p, 3),
    }
    return merged.sort_values("future_score_primary", ascending=False).reset_index(drop=True), stats_out


def build_magic_quadrant_table(
    present_df: pd.DataFrame,
    future_df: pd.DataFrame,
    *,
    present_col: str = "present_score_primary",
    future_col: str = "future_score_primary",
    threshold_mode: str = "median",
) -> tuple[pd.DataFrame, dict[str, float | None]]:
    """Combine Future Score ($X$-axis: Vision) & Present Score ($Y$-axis: Execution) into the Magic Quadrant."""
    merged = pd.merge(present_df, future_df, on="firm", how="outer")
    both = merged.dropna(subset=[present_col, future_col]).copy()

    if not both.empty:
        tau_x = float(both[future_col].median()) if threshold_mode == "median" else 70.0
        tau_y = float(both[present_col].median()) if threshold_mode == "median" else 70.0
        if len(both) >= 3:
            r_p, _ = stats.pearsonr(both[future_col], both[present_col])
            r_s, p_s = stats.spearmanr(both[future_col], both[present_col])
        else:
            r_p, r_s, p_s = np.nan, np.nan, np.nan
    else:
        tau_x = float(future_df[future_col].median()) if not future_df.empty and future_col in future_df.columns else 70.0
        tau_y = float(present_df[present_col].median()) if not present_df.empty and present_col in present_df.columns else 70.0
        r_p, r_s, p_s = np.nan, np.nan, np.nan

    def _assign_quadrant(row: pd.Series) -> str:
        x = row.get(future_col)
        y = row.get(present_col)
        if pd.notna(x) and pd.notna(y):
            if x >= tau_x and y >= tau_y:
                return "Leaders"
            if x >= tau_x and y < tau_y:
                return "Visionaries"
            if x < tau_x and y >= tau_y:
                return "Challengers"
            return "Niche Players"
        if pd.notna(x) and pd.isna(y):
            return "Emerging Visionaries (Startup Watchlist)" if x >= tau_x else "Early Entrants (Watchlist)"
        return "Challengers (Legacy Only)"

    merged["quadrant"] = merged.apply(_assign_quadrant, axis=1)
    stats_out = {
        "scored_on_both_axes": int(len(both)),
        "tau_future_x": round(tau_x, 2),
        "tau_present_y": round(tau_y, 2),
        "vision_execution_pearson_r": round(float(r_p), 4) if pd.notna(r_p) else None,
        "vision_execution_spearman_r": round(float(r_s), 4) if pd.notna(r_s) else None,
        "vision_execution_spearman_p": round(float(p_s), 4) if pd.notna(p_s) else None,
    }
    return merged.sort_values([present_col, future_col], ascending=[False, False]).reset_index(drop=True), stats_out
