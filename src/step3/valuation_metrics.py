"""Pure analytical & PATSTAT/EPAB functions for Step 3 (Portfolio Valuation & Magic Quadrant).

Grounded in:
- Official Tutorial 4 (`40_present_value_score.ipynb` / `T40`): Clarivate 4D Present Value Score
  (`Volume`, `Influence`, `Success`, `Globalization`), Ratio-to-Mean vs. Reciprocal Rank Fusion (`RRF`),
  `TLS228` 5-year cohort-normalized citations, `TLS215` top-10% `X|I` blocking patents, `TLS231` `PGFP`/`VSFP`/`PG25`
  `NON-PAYMENT` validations, and Leave-One-Out (`LOO`) Spearman $r_s$ robustness auditing.
- Lecture 22 (`TH-B` / `IM_Theory_5_Patent_valuation.pdf`): 22 Patent Quality Indicators, Claim 1 word-length
  breadth (shorter = broader under All-Elements Rule), SMOG & Coleman-Liau readability, and PoliTo-Leonardo
  $(S_{\\text{Tech}}, S_{\\text{Legal}}, S_{\\text{Econ}})$ sub-score preservation.
- Lecture 29 (`29-2026-11-23-predicting-future-value.qmd`): Rule-based *ex ante* Future Score (*Completeness of Vision*
  $X$-axis: Recombination Novelty `NR`, OECD Bias-Corrected Originality, Closeness to Science, Hot Subfield Growth)
  tailored to nascent Humanoid Robotics, plus 2D Magic Quadrant construction.
"""

from __future__ import annotations

from itertools import combinations
import math
import re
from typing import Any, Iterable, Sequence

import numpy as np
import pandas as pd
from scipy import stats

from src.common.tip_helpers import parse_claims_structure

_VOWEL_GROUP_RE = re.compile(r"[aeiouy]+", flags=re.IGNORECASE)
_SENTENCE_SPLIT_RE = re.compile(r"[.!?;:]+")
_WORD_RE = re.compile(r"[A-Za-z]+")


# ---------------------------------------------------------------------------
# 1. Step 3 Run 01: Grant-Lag Calibration & Panel Noise Gate (`T40 [cell 7, 13]`)
# ---------------------------------------------------------------------------


def compute_grant_lag_and_completeness_curve(
    families_df: pd.DataFrame,
    ep_apps_df: pd.DataFrame,
    *,
    last_citation_year: int = 2025,
) -> tuple[pd.DataFrame, tuple[int, int]]:
    """Compute priority-year EP grant rates & 3/5/7-year citation window completeness (`T40 [cell 7, 28]`).

    Suggests an empirical scoring `WINDOW = (y_start, y_end)` ending right before EP grant rate drops
    below 75% of its mature plateau AND 5-year citation completeness drops below 80%.
    """
    if families_df.empty:
        return pd.DataFrame(), (2010, 2019)

    fams = families_df.copy()
    fams["first_publn_year_clean"] = fams["first_publn_year"].where(fams["first_publn_year"] < 9999, np.nan)

    ep_grant_by_yr = pd.Series(dtype=float)
    ep_count_by_yr = pd.Series(dtype=int)
    if not ep_apps_df.empty:
        ep_valid = ep_apps_df[ep_apps_df["priority_year"] < 9999]
        ep_grant_by_yr = ep_valid.groupby("priority_year")["granted"].apply(lambda s: (s == "Y").mean() * 100.0)
        ep_count_by_yr = ep_valid.groupby("priority_year")["appln_id"].nunique()

    rows = []
    for yr, grp in fams.groupby("priority_year"):
        if yr >= 9999:
            continue
        pub = grp["first_publn_year_clean"]
        rows.append(
            {
                "priority_year": int(yr),
                "docdb_families": len(grp),
                "ep_applications": int(ep_count_by_yr.get(yr, 0)),
                "ep_grant_rate_pct": round(float(ep_grant_by_yr.get(yr, np.nan)), 2) if yr in ep_grant_by_yr.index else np.nan,
                "fwd3_complete_pct": round(100.0 * float((pub + 3 <= last_citation_year).mean()), 1),
                "fwd5_complete_pct": round(100.0 * float((pub + 5 <= last_citation_year).mean()), 1),
                "fwd7_complete_pct": round(100.0 * float((pub + 7 <= last_citation_year).mean()), 1),
            }
        )
    curve_df = pd.DataFrame(rows).sort_values("priority_year").reset_index(drop=True)

    # Suggest empirical `y_end`: latest year >= 2015 with `fwd5_complete_pct >= 75%` (and before steep EP grant drop)
    mature = curve_df[(curve_df["priority_year"].between(2008, 2016)) & curve_df["ep_grant_rate_pct"].notna()]
    plateau = float(mature["ep_grant_rate_pct"].median()) if not mature.empty else 60.0
    eligible = curve_df[
        (curve_df["priority_year"] >= 2010)
        & (curve_df["fwd5_complete_pct"] >= 75.0)
        & (curve_df["ep_grant_rate_pct"].isna() | (curve_df["ep_grant_rate_pct"] >= 0.65 * plateau))
    ]
    y_end = int(eligible["priority_year"].max()) if not eligible.empty else max(last_citation_year - 6, 2018)
    y_start = max(int(curve_df["priority_year"].min()), min(2010, y_end - 8))
    return curve_df, (y_start, y_end)


def evaluate_panel_gates(
    fam_firm_all_df: pd.DataFrame,
    families_df: pd.DataFrame,
    *,
    present_window: tuple[int, int],
    future_window: tuple[int, int],
    candidate_gates: Sequence[int] = (5, 8, 10, 15, 20),
    chosen_min_families: int = 10,
    max_scored_firms: int = 25,
    min_recent_families: int = 5,
) -> tuple[pd.DataFrame, list[str], pd.DataFrame]:
    """Evaluate candidate `MIN_FAMILIES` gates (`T40 [cell 13]`) and isolate the Young Startup Watchlist."""
    yr_map = families_df.set_index("docdb_family_id")["priority_year"]
    ff = fam_firm_all_df.copy()
    ff["priority_year"] = ff["docdb_family_id"].map(yr_map)

    in_win = ff[ff["priority_year"].between(present_window[0], present_window[1])]
    total_win_fams = max(int(families_df["priority_year"].between(present_window[0], present_window[1]).sum()), 1)
    win_counts = in_win.groupby("firm")["docdb_family_id"].nunique().sort_values(ascending=False)

    gate_rows = []
    for g in candidate_gates:
        kept = win_counts[win_counts >= g]
        covered_fams = in_win.loc[in_win["firm"].isin(kept.index), "docdb_family_id"].nunique()
        gate_rows.append(
            {
                "min_families_gate": int(g),
                "firms_passing": int(len(kept)),
                "window_families_covered": int(covered_fams),
                "sector_window_coverage_pct": round(100.0 * covered_fams / total_win_fams, 2),
            }
        )
    gate_df = pd.DataFrame(gate_rows)

    top_firms = win_counts[win_counts >= chosen_min_families].head(max_scored_firms).index.tolist()

    # Young Startup / Emerging Challenger Watchlist: < chosen_min_families in Present Window, but >= min_recent_families in Future Window!
    in_fut = ff[ff["priority_year"].between(future_window[0], future_window[1])]
    fut_counts = in_fut.groupby("firm")["docdb_family_id"].nunique().sort_values(ascending=False)
    first_yr = ff.groupby("firm")["priority_year"].min()

    watch_firms = [f for f in fut_counts[fut_counts >= min_recent_families].index if f not in top_firms]
    watch_df = pd.DataFrame(
        [
            {
                "firm": f,
                "first_sector_year": int(first_yr.loc[f]),
                "families_present_window": int(win_counts.get(f, 0)),
                "families_future_window": int(fut_counts.loc[f]),
            }
            for f in watch_firms
        ]
    )
    return gate_df, top_firms, watch_df


# ---------------------------------------------------------------------------
# 2. Step 3 Run 02: Clarivate 4D Present Value Score & LOO Audit (`T40`)
# ---------------------------------------------------------------------------


def forward_citations_with_completeness(
    families_df: pd.DataFrame,
    fcit_df: pd.DataFrame,
    *,
    w: int = 5,
    last_year: int = 2025,
) -> pd.Series:
    """Count distinct citing families within `0 <= lag <= w` years, masking incomplete windows to `NaN` (`T40 [cell 24]`)."""
    fams = families_df.copy()
    pub_yr = fams["first_publn_year"].where(fams["first_publn_year"] < 9999, np.nan)
    if fcit_df.empty:
        counts = pd.Series(dtype=float)
    else:
        valid_fc = fcit_df[(fcit_df["citing_family"] != fcit_df["cited_family"]) & fcit_df["lag"].between(0, w)]
        counts = valid_fc.groupby("cited_family")["citing_family"].nunique()
    fwd = fams["docdb_family_id"].map(counts).fillna(0.0)
    complete = (pub_yr + w) <= last_year
    return fwd.where(complete, np.nan)


def normalise_by_cohort(
    values: pd.Series,
    families_df: pd.DataFrame,
    cohort_cols: Sequence[str] = ("cpc4", "priority_year"),
    min_cell_size: int = 5,
) -> pd.Series:
    """Divide each family's value by its cohort mean (`["cpc4", "priority_year"]` with year fallback, `T40 [cell 24]`)."""
    valid_cols = [c for c in cohort_cols if c in families_df.columns]
    if not valid_cols:
        mean_all = float(values.mean())
        return (values / mean_all if mean_all > 0 else values * 0.0).where(values.notna())

    grp_sizes = values.notna().groupby([families_df[c] for c in valid_cols]).transform("sum")
    mean_fine = values.groupby([families_df[c] for c in valid_cols]).transform("mean")

    if "priority_year" in families_df.columns and len(valid_cols) > 1:
        mean_yr = values.groupby(families_df["priority_year"]).transform("mean")
        denom = mean_fine.where(grp_sizes >= min_cell_size, mean_yr)
    else:
        denom = mean_fine

    normed = (values / denom.replace(0.0, np.nan)).fillna(0.0)
    return normed.where(values.notna(), np.nan)


def flag_xi_blocking_families(
    families_df: pd.DataFrame,
    xi_cit_df: pd.DataFrame,
    *,
    top_share: float = 0.10,
) -> pd.DataFrame:
    """Flag families in the top `top_share` (10%) of their priority-year cohort on `X|I` citations (`T40 [cell 32]`)."""
    out = families_df[["docdb_family_id", "priority_year"]].copy()
    if xi_cit_df.empty:
        out["xi_count"] = 0
        out["blocking"] = 0
        return out
    valid_xi = xi_cit_df[xi_cit_df["citing_family"] != xi_cit_df["cited_family"]]
    xi_counts = valid_xi.groupby("cited_family")["citing_family"].nunique()
    out["xi_count"] = out["docdb_family_id"].map(xi_counts).fillna(0).astype(int)
    thresh = out.groupby("priority_year")["xi_count"].transform(lambda s: s.quantile(1.0 - top_share))
    out["blocking"] = ((out["xi_count"] >= thresh) & (out["xi_count"] > 0)).astype(int)
    return out


def compute_national_family_metrics(
    members_df: pd.DataFrame,
    quadrilateral_offices: Sequence[str] = ("CN", "EP", "JP", "US"),
) -> pd.DataFrame:
    """Compute non-`WO`, non-`T` cross-office grant rate, national office count & quadrilateral flag (`T40 [cell 38, 42, 50]`)."""
    if members_df.empty:
        return pd.DataFrame(columns=["docdb_family_id", "family_success", "national_offices", "quadrilateral"])

    df = members_df.copy()
    df["auth_clean"] = df["appln_auth"].fillna("").astype(str).str.strip()
    df["kind_clean"] = df["appln_kind"].fillna("").astype(str).str.strip()

    # Mandatory Course Rule (`T40 [cell 38]`): strictly exclude PCT ('WO') and national EP translations ('T')!
    nat = df[(df["auth_clean"] != "WO") & (df["kind_clean"] != "T")].copy()
    if nat.empty:
        return pd.DataFrame(columns=["docdb_family_id", "family_success", "national_offices", "quadrilateral"])

    nat["is_granted"] = (nat["granted"].fillna("").astype(str).str.strip() == "Y").astype(float)
    quad_set = set(quadrilateral_offices)

    grouped = (
        nat.groupby("docdb_family_id", as_index=False)
        .agg(
            family_success=("is_granted", "mean"),
            national_offices=("auth_clean", "nunique"),
            quadrilateral=("auth_clean", lambda s: int(quad_set.issubset(set(s)))),
        )
    )
    return grouped


def parse_tls231_validated_ep_states(events_df: pd.DataFrame, ep_granted_apps_df: pd.DataFrame) -> pd.DataFrame:
    """Count validated EPC states per granted EP family (`PGFP`, `VSFP`, `PG25` `NON-PAYMENT` only! `T40 [cell 44-48]`)."""
    if ep_granted_apps_df.empty:
        return pd.DataFrame(columns=["docdb_family_id", "ep_states"])

    granted = ep_granted_apps_df[["appln_id", "docdb_family_id"]].drop_duplicates()
    if events_df.empty:
        return granted.groupby("docdb_family_id", as_index=False).size().assign(ep_states=0)[["docdb_family_id", "ep_states"]]

    ev = events_df.copy()
    ev["event_code"] = ev["event_code"].fillna("").astype(str).str.strip().str.upper()
    ev["lapse_upper"] = ev["lapse_text"].fillna("").astype(str).str.upper()

    # Critical T40 trap guard: PG25 counts ONLY if `NON-PAYMENT` (excludes ~75% FAILURE TO SUBMIT A TRANSLATION)
    lapsed_after_val = (ev["event_code"] == "PG25") & ev["lapse_upper"].str.contains("NON-PAYMENT", regex=False)
    val = ev[ev["event_code"].isin(["PGFP", "VSFP"]) | lapsed_after_val].copy()

    val["country"] = np.where(val["event_code"] == "PG25", val["lapse_country"], val["fee_country"])
    val["country"] = val["country"].fillna("").astype(str).str.strip()
    val = val[(val["country"] != "") & (val["country"] != "EP")].drop_duplicates(["appln_id", "country"])

    per_app = val.groupby("appln_id")["country"].nunique()
    granted["states"] = granted["appln_id"].map(per_app).fillna(0).astype(int)
    return granted.groupby("docdb_family_id", as_index=False)["states"].max().rename(columns={"states": "ep_states"})


def combine_scores(
    table: pd.DataFrame,
    weights: dict[str, float],
    *,
    method: str = "rrf",
    rrf_c: int | None = None,
) -> pd.Series:
    """Aggregate multi-criteria indicators via Ratio-to-Mean (`mean`) or Reciprocal Rank Fusion (`rrf`, `T40 [cell 63]`)."""
    if table.empty:
        return pd.Series(dtype=float)
    w = pd.Series(weights, dtype=float)
    w = w[w > 0]
    w = w / w.sum()
    t = table[w.index].copy().astype(float)
    t = t.fillna(t.mean()).fillna(0.0)

    if method == "mean":
        denom = t.mean().replace(0.0, 1.0)
        return (100.0 * (t.divide(denom) * w).sum(axis=1)).round(2)
    if method == "rrf":
        c = int(rrf_c) if rrf_c is not None else len(t)
        pos = t.rank(ascending=False, method="min")  # 1 = best on each indicator
        return (100.0 * (w * (c + 1.0) / (c + pos)).sum(axis=1)).round(2)
    raise ValueError(f"Aggregation method must be 'mean' or 'rrf', got {method!r}")


def run_present_score_sensitivity_suite(
    firms_4d: pd.DataFrame,
    extras_df: pd.DataFrame,
    base_weights: dict[str, float],
    *,
    method: str = "rrf",
) -> pd.DataFrame:
    """Run full Weight Perturbation, Leave-One-Out (`LOO`), and Refinement-Swap Spearman $r_s$ suite (`T40 [cell 69-74]`)."""
    if len(firms_4d) < 2:
        return pd.DataFrame()

    joined = firms_4d.join(extras_df, how="left")
    baseline_scores = combine_scores(joined, base_weights, method=method)

    schemes: list[tuple[str, dict[str, float]]] = [
        ("baseline_impact_first", dict(base_weights)),
        ("equal_weights", {"volume": 0.25, "influence": 0.25, "success": 0.25, "globalization": 0.25}),
        ("size_first", {"volume": 0.40, "globalization": 0.25, "influence": 0.20, "success": 0.15}),
        ("LOO_without_volume", {k: v for k, v in base_weights.items() if k != "volume"}),
        ("LOO_without_influence", {k: v for k, v in base_weights.items() if k != "influence"}),
        ("LOO_without_success", {k: v for k, v in base_weights.items() if k != "success"}),
        ("LOO_without_globalization", {k: v for k, v in base_weights.items() if k != "globalization"}),
    ]
    if "quadrilateral_share" in joined.columns:
        w_quad = {("quadrilateral_share" if k == "globalization" else k): v for k, v in base_weights.items()}
        schemes.append(("refinement_quadrilateral_instead_of_offices", w_quad))
    if "blocking_share" in joined.columns:
        schemes.append(
            (
                "refinement_plus_blocking_patents",
                {"influence": 0.30, "blocking_share": 0.15, "globalization": 0.25, "success": 0.15, "volume": 0.15},
            )
        )

    rows = []
    base_ranks = baseline_scores.rank(ascending=False, method="min")
    for name, w_map in schemes:
        sc = combine_scores(joined, w_map, method=method)
        rk = sc.rank(ascending=False, method="min")
        rho, pval = stats.spearmanr(baseline_scores, sc, nan_policy="omit")
        top1_firm = str(sc.idxmax())
        max_shift = int((rk - base_ranks).abs().max())
        rows.append(
            {
                "variant": name,
                "aggregation_method": method,
                "spearman_r_vs_baseline": round(float(rho), 4) if pd.notna(rho) else np.nan,
                "p_value": round(float(pval), 4) if pd.notna(pval) else np.nan,
                "rank_1_firm": top1_firm,
                "max_rank_shift_positions": max_shift,
            }
        )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 3. Step 3 Run 03: 22 Quality Indicators, Claim 1 Breadth & Future Score
# ---------------------------------------------------------------------------


def _count_syllables(word: str) -> int:
    w = word.lower().strip()
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = _VOWEL_GROUP_RE.findall(w)
    return max(1, len(groups))


def compute_legal_claim_indicators(raw_claims: Any, language: str = "EN") -> dict[str, float | int | None]:
    """Compute Independent Claim 1 Word Length (shorter = broader), Total Claims, SMOG & CLI (Lecture 22).

    - **SMOG**: $1.0430 \\sqrt{N_{\\text{poly}} \\cdot (30 / N_{\\text{sent}})} + 3.1291$
    - **Coleman-Liau Index (`CLI`)**: $0.0588 L - 0.296 S - 15.8$
    """
    parsed = parse_claims_structure(raw_claims, language=language)
    full_txt = parsed["full_claims_text"]
    c1_words = parsed["claim_1_words"]
    n_claims = parsed["n_claims"]

    if not full_txt or not c1_words:
        return {
            "n_claims": n_claims,
            "claim_1_words": c1_words,
            "claim_1_breadth_inv": np.nan,
            "smog_index": np.nan,
            "coleman_liau_index": np.nan,
        }

    words = _WORD_RE.findall(full_txt)
    n_words = max(len(words), 1)
    sents = [s.strip() for s in _SENTENCE_SPLIT_RE.split(full_txt) if s.strip()]
    n_sents = max(len(sents), 1)
    n_letters = sum(len(w) for w in words)
    n_poly = sum(1 for w in words if _count_syllables(w) >= 3)

    smog = 1.0430 * math.sqrt(n_poly * (30.0 / n_sents)) + 3.1291
    l_per_100 = (n_letters / n_words) * 100.0
    s_per_100 = (n_sents / n_words) * 100.0
    cli = 0.0588 * l_per_100 - 0.296 * s_per_100 - 15.8

    return {
        "n_claims": int(n_claims),
        "claim_1_words": int(c1_words),
        "claim_1_breadth_inv": round(100.0 / max(int(c1_words), 15), 4),  # Shorter Claim 1 => higher breadth!
        "smog_index": round(float(smog), 3),
        "coleman_liau_index": round(float(cli), 3),
    }


def compute_bias_corrected_herfindahl_diversity(
    id_class_df: pd.DataFrame,
    *,
    id_col: str = "docdb_family_id",
    class_col: str = "cpc4",
) -> pd.Series:
    """OECD / Hall-Jaffe-Trajtenberg bias-corrected Originality or Generality (`Lecture 22 & 29`):

    $$D_i^{\\text{corr}} = \\frac{N_i}{N_i - 1}\\left(1 - \\sum_j s_{ij}^2\\right)$$
    """
    if id_class_df.empty:
        return pd.Series(dtype=float)

    clean = id_class_df[[id_col, class_col]].dropna()
    if clean.empty:
        return pd.Series(dtype=float)

    counts = clean.groupby([id_col, class_col]).size().rename("n_ij").reset_index()
    totals = counts.groupby(id_col)["n_ij"].transform("sum")
    counts["s_sq"] = (counts["n_ij"] / totals) ** 2

    agg = counts.groupby(id_col).agg(N=("n_ij", "sum"), sum_s_sq=("s_sq", "sum"))
    raw = 1.0 - agg["sum_s_sq"]
    corr = np.where(agg["N"] > 1, (agg["N"] / (agg["N"] - 1.0)) * raw, 0.0)
    return pd.Series(np.clip(corr, 0.0, 1.0), index=agg.index).round(4)


def extract_family_cpc_main_group_pairs(fam_cpc_df: pd.DataFrame) -> pd.DataFrame:
    """Generate unordered pairs `(cpc_a, cpc_b)` of distinct CPC main groups per family (`Lecture 29`)."""
    if fam_cpc_df.empty:
        return pd.DataFrame(columns=["docdb_family_id", "priority_year", "cpc_a", "cpc_b"])

    df = fam_cpc_df.copy()
    df["mg"] = df["cpc_class_symbol"].astype(str).str.replace(" ", "", regex=False).str.split("/").str[0]
    pair_rows: list[dict[str, Any]] = []

    for (fid, yr), grp in df.groupby(["docdb_family_id", "priority_year"]):
        mgs = sorted(set(m for m in grp["mg"] if m))
        if len(mgs) < 2:
            continue
        for a, b in combinations(mgs, 2):
            pair_rows.append({"docdb_family_id": int(fid), "priority_year": int(yr), "cpc_a": a, "cpc_b": b})
    return pd.DataFrame(pair_rows)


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


def compute_polito_leonardo_subscores(patent_df: pd.DataFrame) -> pd.DataFrame:
    """Compute PoliTo-Leonardo $(S_{\\text{Tech}}, S_{\\text{Legal}}, S_{\\text{Econ}})$ `[0, 100]` profiles (`Lecture 22`)."""
    df = patent_df.copy()

    def _pct_rank_cols(cols: list[str]) -> pd.Series:
        avail = [c for c in cols if c in df.columns and df[c].notna().any()]
        if not avail:
            return pd.Series(50.0, index=df.index)
        pcts = pd.DataFrame({c: df[c].rank(pct=True) * 100.0 for c in avail})
        return pcts.mean(axis=1).fillna(50.0).round(2)

    df["S_Tech"] = _pct_rank_cols(["n_inventors", "n_cpc4", "originality", "novel_recomb", "n_npl_cites", "fwd5_norm"])
    df["S_Legal"] = _pct_rank_cols(["is_granted", "claim_1_breadth_inv", "n_claims", "no_xy_vulnerability"])
    df["S_Econ"] = _pct_rank_cols(["docdb_family_size", "is_pct", "n_co_applicants"])
    df["PoliTo_Composite"] = ((df["S_Tech"] + df["S_Legal"] + df["S_Econ"]) / 3.0).round(2)
    return df


def compute_company_future_scorecard(
    patent_ex_ante_df: pd.DataFrame,
    fam_firm_all_df: pd.DataFrame,
    *,
    future_window: tuple[int, int],
    prior_window: tuple[int, int],
    hot_subfields: Sequence[str],
    future_weights: dict[str, float],
    min_recent_families: int = 5,
    method: str = "rrf",
) -> pd.DataFrame:
    """Build Lecture 29's *ex ante* Rule-Based Company Future Scorecard (*Completeness of Vision*, $X$-axis).

    Strictly uses ONLY *ex ante* observables available at filing/publication (`Zero-Leakage Rule`!).
    """
    merged = fam_firm_all_df.merge(patent_ex_ante_df, on="docdb_family_id", how="inner")
    rec = merged[merged["priority_year"].between(future_window[0], future_window[1])].copy()
    pri = merged[merged["priority_year"].between(prior_window[0], prior_window[1])].copy()

    if rec.empty:
        return pd.DataFrame()

    # Cohort top-10% originality flag inside recent window (`Lecture 29`)
    orig_q90 = rec.groupby("priority_year")["originality"].transform(lambda s: s.quantile(0.90))
    rec["very_original"] = ((rec["originality"] >= orig_q90) & (rec["originality"] > 0)).astype(float)
    rec["close_to_science"] = (rec["n_npl_cites"].fillna(0) > 0).astype(float)

    # Hot subfield growth (`Families_{recent, hot} / max(Families_{prior, hot}, 1)`)
    hot_set = set(hot_subfields)
    if hot_set and "cpc4" in rec.columns:
        rec_hot = rec[rec["cpc4"].isin(hot_set)].groupby("firm")["docdb_family_id"].nunique()
        pri_hot = pri[pri["cpc4"].isin(hot_set)].groupby("firm")["docdb_family_id"].nunique()
    else:
        rec_hot = rec.groupby("firm")["docdb_family_id"].nunique()
        pri_hot = pri.groupby("firm")["docdb_family_id"].nunique()

    firm_rec_n = rec.groupby("firm")["docdb_family_id"].nunique()
    eligible_firms = firm_rec_n[firm_rec_n >= min_recent_families].index.tolist()
    if not eligible_firms:
        eligible_firms = firm_rec_n.head(15).index.tolist()

    agg = (
        rec[rec["firm"].isin(eligible_firms)]
        .groupby("firm")
        .agg(
            recent_families=("docdb_family_id", "nunique"),
            novelty_share=("novel_recomb", "mean"),
            originality_top10_share=("very_original", "mean"),
            science_share=("close_to_science", "mean"),
            claim1_breadth_mean=("claim_1_breadth_inv", "mean"),
            xy_search_share=("has_xy_search", "mean"),
            S_Tech_mean=("S_Tech", "mean"),
            S_Legal_mean=("S_Legal", "mean"),
            S_Econ_mean=("S_Econ", "mean"),
        )
    )

    # Ratio-to-Mean normalization (`Lecture 29`: Ratio = share(f) / avg_share; inverted for negative X/Y!)
    def _ratio_to_mean(s: pd.Series) -> pd.Series:
        s_fill = s.fillna(s.mean() if s.notna().any() else 0.0)
        m = float(s_fill.mean())
        return (s_fill / m) if m > 0 else pd.Series(1.0, index=s.index)

    scorecard = pd.DataFrame(index=agg.index)
    scorecard["recent_families"] = agg["recent_families"].astype(int)
    scorecard["novelty_recomb"] = _ratio_to_mean(agg["novelty_share"]).round(3)
    scorecard["originality_top10"] = _ratio_to_mean(agg["originality_top10_share"]).round(3)
    scorecard["science_closeness"] = _ratio_to_mean(agg["science_share"]).round(3)

    r_h = rec_hot.reindex(agg.index).fillna(0.0)
    p_h = pri_hot.reindex(agg.index).fillna(0.0)
    # Smoothed growth ratio `(recent + 1) / (prior + 1)` so 0-prior startups do not divide by zero!
    scorecard["hot_subfield_growth"] = ((r_h + 1.0) / (p_h + 1.0)).round(3)

    breadth_ratio = _ratio_to_mean(agg["claim1_breadth_mean"])
    xy_s = agg["xy_search_share"].fillna(agg["xy_search_share"].mean() if agg["xy_search_share"].notna().any() else 0.0)
    xy_mean = float(xy_s.mean())
    few_xy_inv = (xy_mean / xy_s.clip(lower=0.05)) if xy_mean > 0 else pd.Series(1.0, index=agg.index)
    scorecard["claim1_breadth_and_legal"] = (0.5 * breadth_ratio + 0.5 * _ratio_to_mean(few_xy_inv)).round(3)

    scorecard["S_Tech_mean"] = agg["S_Tech_mean"].round(2)
    scorecard["S_Legal_mean"] = agg["S_Legal_mean"].round(2)
    scorecard["S_Econ_mean"] = agg["S_Econ_mean"].round(2)

    scorecard["future_score_mean"] = combine_scores(scorecard, future_weights, method="mean")
    scorecard["future_score_rrf"] = combine_scores(scorecard, future_weights, method="rrf")
    scorecard["future_score_primary"] = (
        scorecard["future_score_rrf"] if method == "rrf" else scorecard["future_score_mean"]
    )
    return scorecard.sort_values("future_score_primary", ascending=False).reset_index()


# ---------------------------------------------------------------------------
# 4. Step 3 Run 04: 2D Magic Quadrant Construction (`Lecture 29`)
# ---------------------------------------------------------------------------


def build_magic_quadrant_table(
    present_df: pd.DataFrame,
    future_df: pd.DataFrame,
    *,
    present_col: str = "present_score_primary",
    future_col: str = "future_score_primary",
    threshold_mode: str = "median",
) -> tuple[pd.DataFrame, dict[str, float | None]]:
    """Combine Future Score ($X$-axis: Vision) & Present Score ($Y$-axis: Execution) into the Magic Quadrant.

    Also retains high-vision young startups lacking mature `present_window` portfolios as
    `Emerging Visionaries (Startup Watchlist)`!
    """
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
        tau_x = float(future_df[future_col].median()) if not future_df.empty else 70.0
        tau_y = float(present_df[present_col].median()) if not present_df.empty else 70.0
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
