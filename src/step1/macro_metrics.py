"""Pure analytical & PATSTAT/EPAB functions for Step 1 (Macro Landscape & Dynamic Topic Modeling).

Grounded in Official Course Tutorials `T02` (`02_step1_general_description.ipynb`),
`T10` (`10_patent_attributes.ipynb`), `T20` (`20_ep_fulltext_epab.ipynb`), and
`T21` (`21_encoding_patent_text.ipynb`), plus Lecture 15 (Innovation Maturity Matrix & SRTA).
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Any, Iterable

import numpy as np
import pandas as pd

from src.common.tip_helpers import patstat_models, query_in_chunks, sa_primitives, strip_tags, text_in

# Exact 36-word PATENT_STOP_WORDS from Tutorial 21 (`21_encoding_patent_text.ipynb [cell 14]`)
PATENT_STOP_WORDS: set[str] = {
    "said", "wherein", "whereby", "thereof", "therein", "comprising", "comprises", "comprise",
    "including", "includes", "plurality", "least", "configured", "provided", "providing",
    "present", "invention", "disclosed", "disclosure", "embodiment", "embodiments",
    "method", "methods", "device", "devices", "apparatus", "system", "systems", "unit",
    "first", "second", "third", "one", "having", "based",
}

FALLBACK_CPC4_TITLES: dict[str, str] = {
    "B25J": "MANIPULATORS; CHAMBERS PROVIDED WITH MANIPULATION DEVICES",
    "B62D": "MOTOR VEHICLES; TRAILERS (legged & walking vehicles B62D 57/02-032)",
    "G05D": "SYSTEMS FOR CONTROLLING OR REGULATING NON-ELECTRIC VARIABLES (navigation/SLAM)",
    "G05B": "CONTROL OR REGULATING SYSTEMS IN GENERAL",
    "G06N": "COMPUTING ARRANGEMENTS BASED ON SPECIFIC COMPUTATIONAL MODELS (ML/AI)",
    "G06T": "IMAGE DATA PROCESSING OR GENERATION, IN GENERAL",
    "G06V": "IMAGE OR VIDEO RECOGNITION OR UNDERSTANDING",
    "A61H": "PHYSICAL THERAPY APPARATUS (walking aids / rehabilitation exoskeletons)",
    "A61F": "PROSTHESES; ORTHOPAEDIC OR NURSING APPLIANCES",
    "H02K": "DYNAMO-ELECTRIC MACHINES (motors & actuators)",
    "F16H": "GEARING (strain wave / planetary / cycloidal transmissions)",
    "G01L": "MEASURING FORCE, STRESS, TORQUE, WORK, MECHANICAL POWER, OR PRESSURE",
    "A63H": "TOYS, e.g. DOLLS, FIGURES",
}


@dataclass(frozen=True)
class ScopeSpec:
    """Wrapper mirroring `T02 [cell 18]` `Scope` (`name`, `level`, SQLAlchemy subquery `sq`)."""

    name: str
    level: str  # "family" or "application"
    sq: Any


# ---------------------------------------------------------------------------
# 1. Pure Mathematical & Tabular Step 1 Functions (Testable Offline)
# ---------------------------------------------------------------------------


def compute_growth_vs_baseline(
    annual_df: pd.DataFrame,
    *,
    year_min: int,
    last_complete_year: int,
    sector_name: str = "Humanoid robotics",
    baseline_name: str = "all patents",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute cumulative % growth since `year_min`, CAGR, and baseline share (T02 [cell 28-30]).

    Expects `annual_df` with columns `["scope", "level", "year", "n", "n_pct"]`.
    Strictly evaluates summary growth over `year <= last_complete_year` (`EPC Art. 93` rule).
    """
    df = annual_df.copy()
    df["is_complete"] = df["year"] <= last_complete_year

    enriched_frames: list[pd.DataFrame] = []
    summary_rows: list[dict[str, Any]] = []
    span = max(last_complete_year - year_min, 1)

    for level in ("family", "application"):
        sub = df[df["level"] == level].copy()
        if sub.empty:
            continue

        piv = sub.pivot_table(index="year", columns="scope", values="n", aggfunc="sum").fillna(0.0)
        for scope in (sector_name, baseline_name):
            if scope not in piv.columns:
                continue
            s = piv[scope]
            n0 = float(s.loc[year_min]) if year_min in s.index and s.loc[year_min] > 0 else float(s[s > 0].iloc[0]) if (s > 0).any() else np.nan
            n1 = float(s.loc[last_complete_year]) if last_complete_year in s.index else np.nan
            cum_growth = ((s / n0) - 1.0) * 100.0 if pd.notna(n0) and n0 > 0 else pd.Series(np.nan, index=s.index)

            cagr = ((n1 / n0) ** (1.0 / span) - 1.0) * 100.0 if (pd.notna(n0) and pd.notna(n1) and n0 > 0 and n1 > 0) else np.nan
            total_complete = float(s[s.index <= last_complete_year].sum())

            part = sub[sub["scope"] == scope].copy()
            part["cum_growth_pct"] = part["year"].map(cum_growth)
            if baseline_name in piv.columns:
                denom = piv[baseline_name].replace(0, np.nan)
                part["share_of_patstat_per_mille"] = part["year"].map((piv[scope] / denom) * 1000.0)
            else:
                part["share_of_patstat_per_mille"] = np.nan
            enriched_frames.append(part)

            pct_complete = float(
                sub[(sub["scope"] == scope) & (sub["year"] <= last_complete_year)]["n_pct"].sum()
            )
            summary_rows.append(
                {
                    "level": level,
                    "scope": scope,
                    "year_start": year_min,
                    "year_end_complete": last_complete_year,
                    "n_start": round(n0, 1) if pd.notna(n0) else np.nan,
                    "n_end_complete": round(n1, 1) if pd.notna(n1) else np.nan,
                    "total_complete_window": int(round(total_complete)),
                    "cum_growth_pct": round(float(((n1 / n0) - 1.0) * 100.0), 2) if (pd.notna(n0) and pd.notna(n1) and n0 > 0) else np.nan,
                    "cagr_pct": round(float(cagr), 2) if pd.notna(cagr) else np.nan,
                    "pct_route_share_pct": round(100.0 * pct_complete / total_complete, 2) if total_complete > 0 else np.nan,
                }
            )

    enriched = pd.concat(enriched_frames, ignore_index=True) if enriched_frames else df
    return enriched, pd.DataFrame(summary_rows)


def split_equally_dataframe(
    unit_cat_df: pd.DataFrame,
    *,
    unit_col: str = "unit_id",
    year_col: str = "year",
    cat_col: str = "category",
) -> pd.DataFrame:
    """Pandas reference implementation of `T02 [cell 20]` `_split_equally` ($w_u = 1/K_u$)."""
    if unit_cat_df.empty:
        return pd.DataFrame(columns=[cat_col, year_col, "n_frac"])
    pairs = unit_cat_df[[unit_col, year_col, cat_col]].dropna().drop_duplicates()
    k = pairs.groupby(unit_col)[cat_col].transform("count")
    pairs = pairs.assign(weight=1.0 / k)
    return (
        pairs.groupby([cat_col, year_col], as_index=False)["weight"]
        .sum()
        .rename(columns={"weight": "n_frac"})
    )


def rescale_wipo_weights_dataframe(
    unit_field_df: pd.DataFrame,
    *,
    unit_col: str = "unit_id",
    year_col: str = "year",
    field_col: str = "techn_field_nr",
    weight_col: str = "weight",
) -> pd.DataFrame:
    """Rescale `TLS230.weight` per unit so every family/application sums to 1.0 (`T02 [cell 20]`)."""
    if unit_field_df.empty:
        return pd.DataFrame(columns=[field_col, year_col, "n_frac"])
    grouped = (
        unit_field_df.groupby([unit_col, year_col, field_col], as_index=False)[weight_col]
        .sum()
        .rename(columns={weight_col: "w"})
    )
    w_tot = grouped.groupby(unit_col)["w"].transform("sum")
    grouped = grouped[w_tot > 0].copy()
    grouped["w_norm"] = grouped["w"] / grouped.groupby(unit_col)["w"].transform("sum")
    return (
        grouped.groupby([field_col, year_col], as_index=False)["w_norm"]
        .sum()
        .rename(columns={"w_norm": "n_frac"})
    )


def compute_rta_srta(
    sector_frac: pd.DataFrame,
    baseline_frac: pd.DataFrame,
    *,
    cat_col: str,
    last_complete_year: int,
) -> pd.DataFrame:
    """Compute Revealed Technological Advantage (RTA) and Symmetric RTA (`SRTA` in [-1, +1]).

    $$\\text{RTA}_j = \\frac{P_{\\text{sec}, j} / \\sum_k P_{\\text{sec}, k}}{P_{\\text{all}, j} / \\sum_k P_{\\text{all}, k}},
      \\qquad \\text{SRTA}_j = \\frac{\\text{RTA}_j - 1}{\\text{RTA}_j + 1}$$
    """
    sec = sector_frac[sector_frac["year"] <= last_complete_year].groupby(cat_col)["n_frac"].sum()
    base = baseline_frac[baseline_frac["year"] <= last_complete_year].groupby(cat_col)["n_frac"].sum()

    cats = sorted(set(sec.index) | set(base.index))
    sec_s = sec.reindex(cats).fillna(0.0)
    base_s = base.reindex(cats).fillna(0.0)

    sec_tot = float(sec_s.sum())
    base_tot = float(base_s.sum())
    sec_share = sec_s / sec_tot if sec_tot > 0 else pd.Series(0.0, index=cats)
    base_share = base_s / base_tot if base_tot > 0 else pd.Series(0.0, index=cats)

    rta = (sec_share / base_share.replace(0.0, np.nan)).fillna(0.0)
    srta = (rta - 1.0) / (rta + 1.0)

    out = pd.DataFrame(
        {
            cat_col: cats,
            "sector_n_frac": sec_s.values,
            "sector_share_pct": (100.0 * sec_share).round(3).values,
            "patstat_share_pct": (100.0 * base_share).round(4).values,
            "RTA": rta.round(4).values,
            "SRTA": srta.round(4).values,
        }
    )
    return out[out["sector_n_frac"] > 0].sort_values("sector_n_frac", ascending=False).reset_index(drop=True)


def compute_maturity_matrix(
    frac_df: pd.DataFrame,
    *,
    cat_col: str,
    year_min: int,
    last_complete_year: int,
    min_cumulative_weight: float = 5.0,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Compute the WIPO/IPOS Innovation Maturity Matrix (Lecture 15 / `TH-B`).

    Over an $n$-year complete window ($i = 1, \\dots, n$ from `year_min` to `last_complete_year`):
    $$R = \\frac{\\sum_{i=1}^n w_i \\cdot i}{n \\sum_{i=1}^n w_i} \\in \\left[\\frac{1}{n}, 1\\right],
      \\qquad \\text{Scale} = \\log_{10}\\!\\left(\\sum_{i=1}^n w_i\\right)$$
    """
    years = list(range(year_min, last_complete_year + 1))
    n = len(years)
    if n <= 0 or frac_df.empty:
        return pd.DataFrame(), {"sector_R": np.nan, "median_log10_scale": np.nan}

    sub = frac_df[frac_df["year"].between(year_min, last_complete_year)].copy()
    if sub.empty:
        return pd.DataFrame(), {"sector_R": np.nan, "median_log10_scale": np.nan}

    idx_map = {yr: idx + 1 for idx, yr in enumerate(years)}
    sub["t_idx"] = sub["year"].map(idx_map)

    sec_by_y = sub.groupby("t_idx")["n_frac"].sum()
    sec_tot = float(sec_by_y.sum())
    sector_r = float((sec_by_y * sec_by_y.index).sum() / (n * sec_tot)) if sec_tot > 0 else np.nan

    rows: list[dict[str, Any]] = []
    for cat, grp in sub.groupby(cat_col):
        tot_w = float(grp["n_frac"].sum())
        if tot_w < min_cumulative_weight:
            continue
        r_val = float((grp["n_frac"] * grp["t_idx"]).sum() / (n * tot_w))
        rows.append(
            {
                cat_col: cat,
                "cumulative_n_frac": round(tot_w, 3),
                "log10_volume": round(float(np.log10(tot_w)), 4),
                "relative_recency_R": round(r_val, 4),
                "recency_ratio_vs_sector": round(r_val / sector_r, 4) if sector_r > 0 else np.nan,
            }
        )

    mat = pd.DataFrame(rows)
    if mat.empty:
        return mat, {"sector_R": round(sector_r, 4), "median_log10_scale": np.nan}

    med_scale = float(mat["log10_volume"].median())

    def _quadrant(row: pd.Series) -> str:
        high_r = row["relative_recency_R"] >= sector_r
        high_s = row["log10_volume"] >= med_scale
        if high_s and high_r:
            return "1. Current Hot Topics"
        if (not high_s) and high_r:
            return "2. Emerging Interest"
        if high_s and (not high_r):
            return "3. Mature Sectors"
        return "4. Modest / Legacy"

    mat["quadrant"] = mat.apply(_quadrant, axis=1)
    mat = mat.sort_values("cumulative_n_frac", ascending=False).reset_index(drop=True)
    return mat, {"sector_R": round(sector_r, 4), "median_log10_scale": round(med_scale, 4)}


def tag_electrolux_pillars(
    family_cpc_df: pd.DataFrame,
    pillars_cfg: dict[str, dict[str, Any]],
) -> pd.DataFrame:
    """Assign Step 0 families to the 5 Electrolux Mechatronic Pillars (`H1` / `H2`) from CPC codes."""
    if family_cpc_df.empty:
        return pd.DataFrame(columns=["pillar_key", "label", "horizon", "families", "share_of_cohort_pct"])

    df = family_cpc_df.copy()
    df["cpc_clean"] = df["cpc_class_symbol"].astype(str).str.replace(" ", "", regex=False)
    total_fams = max(int(df["docdb_family_id"].nunique()), 1)

    rows: list[dict[str, Any]] = []
    for p_key, spec in pillars_cfg.items():
        prefixes = tuple(str(p).replace(" ", "") for p in spec.get("prefixes", []))
        matched_fams = df.loc[df["cpc_clean"].str.startswith(prefixes), "docdb_family_id"].nunique()
        rows.append(
            {
                "pillar_key": p_key,
                "label": spec.get("label", p_key),
                "horizon": spec.get("horizon", ""),
                "families": int(matched_fams),
                "share_of_cohort_pct": round(100.0 * int(matched_fams) / total_fams, 2),
            }
        )
    return pd.DataFrame(rows)


def borrow_person_countries_across_family(person_links_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, float]]:
    """Apply DOCDB family country borrowing (`T10 [cell 65]`, `T31 [cell 16]`) for missing `person_ctry_code`.

    Expects columns: `["docdb_family_id", "appln_id", "appln_auth", "year", "person_id", "role", "ctry"]`.
    When an application/family member has all missing country codes for a `role` (common on domestic `CN`/`JP`),
    borrows known `(person_id, ctry)` records from sibling applications in the same `docdb_family_id`
    (preferring `EP`, `WO`, `US` siblings with the most located persons).
    """
    if person_links_df.empty:
        return person_links_df.copy(), {"raw_located_family_share": 0.0, "borrowed_located_family_share": 0.0}

    df = person_links_df.copy()
    df["ctry_clean"] = df["ctry"].fillna("").astype(str).str.strip()
    df["has_ctry"] = df["ctry_clean"] != ""

    # Pre-borrowing family coverage by role
    stats: dict[str, float] = {}
    rescued_frames: list[pd.DataFrame] = []

    office_priority = {"EP": 3, "WO": 3, "US": 2, "KR": 1, "JP": 0, "CN": 0}
    df["office_prio"] = df["appln_auth"].map(office_priority).fillna(1)

    for role, grp in df.groupby("role"):
        total_fams = grp["docdb_family_id"].nunique()
        raw_loc_fams = grp.loc[grp["has_ctry"], "docdb_family_id"].nunique()

        # Select best sibling application per (docdb_family_id, role)
        app_scores = (
            grp.groupby(["docdb_family_id", "appln_id"], as_index=False)
            .agg(
                n_located=("has_ctry", "sum"),
                office_prio=("office_prio", "max"),
            )
            .sort_values(["docdb_family_id", "n_located", "office_prio"], ascending=[True, False, False])
            .drop_duplicates("docdb_family_id")
        )
        best_map = app_scores.set_index("docdb_family_id")["appln_id"]

        # Keep applications that already have known countries; otherwise substitute best sibling's persons
        app_has_any = grp.groupby("appln_id")["has_ctry"].transform("any")
        direct = grp[app_has_any & grp["has_ctry"]].copy()
        direct["borrowed_from_sibling"] = False

        missing_apps = grp.loc[~app_has_any, ["docdb_family_id", "appln_id", "year"]].drop_duplicates()
        missing_apps["donor_appln_id"] = missing_apps["docdb_family_id"].map(best_map)
        donor_persons = grp[grp["has_ctry"]][
            ["appln_id", "person_id", "role", "ctry_clean"]
        ].drop_duplicates().rename(columns={"appln_id": "donor_appln_id"})

        borrowed = missing_apps.merge(donor_persons, on="donor_appln_id", how="inner")
        borrowed["borrowed_from_sibling"] = True

        combined = pd.concat(
            [
                direct[["docdb_family_id", "appln_id", "year", "person_id", "role", "ctry_clean", "borrowed_from_sibling"]],
                borrowed[["docdb_family_id", "appln_id", "year", "person_id", "role", "ctry_clean", "borrowed_from_sibling"]],
            ],
            ignore_index=True,
        )
        rescued_frames.append(combined)

        post_loc_fams = combined["docdb_family_id"].nunique()
        stats[f"{role}_total_families"] = int(total_fams)
        stats[f"{role}_raw_located_share"] = round(raw_loc_fams / max(total_fams, 1), 4)
        stats[f"{role}_borrowed_located_share"] = round(post_loc_fams / max(total_fams, 1), 4)
        stats[f"{role}_rescued_appln_rows"] = int(borrowed["appln_id"].nunique())

    out = pd.concat(rescued_frames, ignore_index=True) if rescued_frames else pd.DataFrame()
    return out, stats


def compute_topic_evolution_shares(
    docs_df: pd.DataFrame,
    *,
    year_col: str = "year",
    topic_col: str = "topic",
    last_complete_year: int | None = None,
) -> pd.DataFrame:
    """Compute annual topic share matrix excluding outlier `Topic -1` (`T21 [cell 66]`)."""
    if docs_df.empty:
        return pd.DataFrame()
    in_topics = docs_df[docs_df[topic_col] != -1].copy()
    if last_complete_year is not None:
        in_topics = in_topics[in_topics[year_col] <= last_complete_year]
    if in_topics.empty:
        return pd.DataFrame()
    return pd.crosstab(in_topics[year_col], in_topics[topic_col], normalize="index")


# ---------------------------------------------------------------------------
# 2. Live PATSTAT & EPAB Extraction Helpers (Executed on EPO TIP)
# ---------------------------------------------------------------------------


def build_patstat_scopes(
    db: Any,
    sector_family_ids: Iterable[int],
    *,
    year_min: int,
    year_max: int,
    strict_pi: bool = True,
) -> dict[tuple[str, str], ScopeSpec]:
    """Construct `{sector, all patents} x {family, application}` SQLAlchemy scopes (`T02 [cell 18]`)."""
    and_, case, _, func, _, _, _ = sa_primitives()
    models = patstat_models()
    TLS201 = models["TLS201_APPLN"]

    fam_list = sorted({int(x) for x in sector_family_ids})
    is_pct = and_(TLS201.appln_auth == "WO", TLS201.appln_kind.like("W%"))

    base_conds = [TLS201.appln_id < 900_000_000]
    if strict_pi:
        base_conds.append(TLS201.ipr_type == "PI")

    def _make_family_sq(restrict_sector: bool):
        yr = func.min(TLS201.earliest_filing_year)
        q = db.query(
            TLS201.docdb_family_id.label("unit_id"),
            yr.label("year"),
            func.max(case((is_pct, 1), else_=0)).label("is_pct"),
            func.max(case((TLS201.granted == "Y", 1), else_=0)).label("is_granted"),
            func.max(TLS201.docdb_family_size).label("family_size"),
            func.max(TLS201.nb_citing_docdb_fam).label("nb_citing_docdb_fam"),
        ).filter(*base_conds, TLS201.earliest_filing_year < 9999)
        if restrict_sector:
            q = q.filter(TLS201.docdb_family_id.in_(fam_list))
        return q.group_by(TLS201.docdb_family_id).having(yr.between(year_min, year_max)).subquery()

    def _make_appln_sq(restrict_sector: bool):
        q = db.query(
            TLS201.appln_id.label("unit_id"),
            TLS201.appln_filing_year.label("year"),
            TLS201.appln_auth.label("appln_auth"),
            case((is_pct, 1), else_=0).label("is_pct"),
            case((TLS201.granted == "Y", 1), else_=0).label("is_granted"),
            TLS201.docdb_family_size.label("family_size"),
            TLS201.nb_citing_docdb_fam.label("nb_citing_docdb_fam"),
        ).filter(*base_conds, TLS201.appln_filing_year.between(year_min, year_max))
        if restrict_sector:
            q = q.filter(TLS201.docdb_family_id.in_(fam_list))
        return q.subquery()

    return {
        ("Humanoid robotics", "family"): ScopeSpec("Humanoid robotics", "family", _make_family_sq(True)),
        ("Humanoid robotics", "application"): ScopeSpec("Humanoid robotics", "application", _make_appln_sq(True)),
        ("all patents", "family"): ScopeSpec("all patents", "family", _make_family_sq(False)),
        ("all patents", "application"): ScopeSpec("all patents", "application", _make_appln_sq(False)),
    }


def fetch_scope_annual_and_profile(
    patstat: Any,
    db: Any,
    scopes: dict[tuple[str, str], ScopeSpec],
    *,
    last_complete_year: int,
    lagged_grant_window: tuple[int, int] = (2010, 2017),
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Run server-side annual counts, `scope_profile` (`T02 [cell 20]`), and `T10` citation skewness."""
    _, _, _, func, _, _, _ = sa_primitives()

    annual_frames: list[pd.DataFrame] = []
    profile_rows: list[dict[str, Any]] = []

    for (s_name, s_level), scope in scopes.items():
        sq = scope.sq
        q_ann = (
            db.query(
                sq.c.year,
                func.count().label("n"),
                func.sum(sq.c.is_pct).label("n_pct"),
                func.sum(sq.c.is_granted).label("n_granted"),
            )
            .group_by(sq.c.year)
            .order_by(sq.c.year)
        )
        df_ann = patstat.df(q_ann).assign(scope=s_name, level=s_level)
        annual_frames.append(df_ann)

        q_prof = db.query(
            func.count().label("n"),
            func.sum(sq.c.is_pct).label("n_pct"),
            func.sum(sq.c.is_granted).label("n_granted"),
            func.avg(sq.c.family_size).label("mean_family_size"),
        ).filter(sq.c.year <= last_complete_year)
        prof = patstat.df(q_prof).iloc[0]

        q_lag_grant = db.query(
            func.count().label("n_lag_window"),
            func.sum(sq.c.is_granted).label("n_granted_lag"),
        ).filter(sq.c.year.between(lagged_grant_window[0], lagged_grant_window[1]))
        lag_g = patstat.df(q_lag_grant).iloc[0]

        n_tot = int(prof["n"] or 0)
        n_lag = int(lag_g["n_lag_window"] or 0)
        profile_rows.append(
            {
                "scope": s_name,
                "level": s_level,
                "n_complete": n_tot,
                "pct_share_pct": round(100.0 * float(prof["n_pct"] or 0) / max(n_tot, 1), 2),
                "grant_rate_complete_pct": round(100.0 * float(prof["n_granted"] or 0) / max(n_tot, 1), 2),
                "grant_rate_mature_window_pct": round(100.0 * float(lag_g["n_granted_lag"] or 0) / max(n_lag, 1), 2),
                "mean_family_size": round(float(prof["mean_family_size"] or 0.0), 2),
            }
        )

    # Sector family-level forward citation skewness by priority year (`T10 [cell 28]`)
    sec_fam_sq = scopes[("Humanoid robotics", "family")].sq
    cit_df = patstat.df(db.query(sec_fam_sq.c.unit_id, sec_fam_sq.c.year, sec_fam_sq.c.nb_citing_docdb_fam))
    if not cit_df.empty:
        cit_summary = (
            cit_df.groupby("year")["nb_citing_docdb_fam"]
            .agg(
                families="count",
                mean_citations="mean",
                median_citations="median",
                share_cited_pct=lambda s: 100.0 * (s > 0).mean(),
                max_citations="max",
            )
            .reset_index()
            .round(2)
        )
    else:
        cit_summary = pd.DataFrame(columns=["year", "families", "mean_citations", "median_citations", "share_cited_pct", "max_citations"])

    return pd.concat(annual_frames, ignore_index=True), pd.DataFrame(profile_rows), cit_summary


def fetch_cpc_and_wipo_fractional(
    patstat: Any,
    db: Any,
    scopes: dict[tuple[str, str], ScopeSpec],
    *,
    strict_pi: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Fetch server-side fractional CPC4 and WIPO 35-field counts (`T02 [cell 20, 35]`)."""
    _, _, _, func, _, _, _ = sa_primitives()
    models = patstat_models()
    TLS201 = models["TLS201_APPLN"]
    TLS224 = models["TLS224_APPLN_CPC"]
    TLS230 = models["TLS230_APPLN_TECHN_FIELD"]
    TLS901 = models["TLS901_TECHN_FIELD_IPC"]

    def _join_applns(q, scope: ScopeSpec):
        key = TLS201.docdb_family_id if scope.level == "family" else TLS201.appln_id
        q = q.join(TLS201, key == scope.sq.c.unit_id).filter(TLS201.appln_id < 900_000_000)
        if strict_pi:
            q = q.filter(TLS201.ipr_type == "PI")
        return q

    cpc_frames: list[pd.DataFrame] = []
    wipo_frames: list[pd.DataFrame] = []

    # CPC4 for sector (family & application) + global PATSTAT family baseline for SRTA
    cpc_targets = [
        ("Humanoid robotics", "family"),
        ("Humanoid robotics", "application"),
        ("all patents", "family"),
    ]
    for key_pair in cpc_targets:
        if key_pair not in scopes:
            continue
        scope = scopes[key_pair]
        sq = scope.sq
        cpc4 = func.substr(func.replace(TLS224.cpc_class_symbol, " ", ""), 1, 4).label("cpc4")
        pairs = (
            _join_applns(db.query(sq.c.unit_id, sq.c.year, cpc4), scope)
            .join(TLS224, TLS224.appln_id == TLS201.appln_id)
            .distinct()
            .subquery()
        )
        k_sq = db.query(pairs.c.unit_id, func.count().label("k")).group_by(pairs.c.unit_id).subquery()
        q_cpc = (
            db.query(pairs.c.cpc4, pairs.c.year, func.sum(1.0 / k_sq.c.k).label("n_frac"))
            .join(k_sq, k_sq.c.unit_id == pairs.c.unit_id)
            .group_by(pairs.c.cpc4, pairs.c.year)
        )
        cpc_frames.append(patstat.df(q_cpc).assign(scope=scope.name, level=scope.level))

    # WIPO 35 technology fields (rescaled TLS230.weight per T02 [cell 20])
    for key_pair in cpc_targets:
        if key_pair not in scopes:
            continue
        scope = scopes[key_pair]
        sq = scope.sq
        uf = (
            _join_applns(
                db.query(
                    sq.c.unit_id,
                    sq.c.year,
                    TLS230.techn_field_nr,
                    func.sum(TLS230.weight).label("w"),
                ),
                scope,
            )
            .join(TLS230, TLS230.appln_id == TLS201.appln_id)
            .group_by(sq.c.unit_id, sq.c.year, TLS230.techn_field_nr)
            .subquery()
        )
        ut = db.query(uf.c.unit_id, func.sum(uf.c.w).label("w_total")).group_by(uf.c.unit_id).subquery()
        q_wipo = (
            db.query(
                uf.c.techn_field_nr,
                uf.c.year,
                func.sum(uf.c.w / ut.c.w_total).label("n_frac"),
            )
            .join(ut, ut.c.unit_id == uf.c.unit_id)
            .filter(ut.c.w_total > 0)
            .group_by(uf.c.techn_field_nr, uf.c.year)
        )
        wipo_frames.append(patstat.df(q_wipo).assign(scope=scope.name, level=scope.level))

    lookup_df = patstat.df(
        db.query(TLS901.techn_field_nr, TLS901.techn_field, TLS901.techn_sector).distinct()
    ).drop_duplicates("techn_field_nr")

    return (
        pd.concat(cpc_frames, ignore_index=True),
        pd.concat(wipo_frames, ignore_index=True),
        lookup_df,
    )


def lookup_cpc4_official_titles(codes: Iterable[str], cpc_zip_path: str | Path | None = None) -> dict[str, str]:
    """Populate CPC 4-character subclass definitions from official `CPCTitleList` zip (with clean fallback)."""
    titles = dict(FALLBACK_CPC4_TITLES)
    if cpc_zip_path and Path(cpc_zip_path).is_file():
        from scripts.cpc_tools import load_cpc_dictionary

        cpc_dict = load_cpc_dictionary(Path(cpc_zip_path))
        for code in codes:
            c = str(code).strip()
            if c in cpc_dict:
                titles[c] = cpc_dict[c][1]
    return {str(c): titles.get(str(c), "") for c in codes}


def fetch_sector_geography_data(
    patstat: Any,
    db: Any,
    sector_family_ids: list[int],
    *,
    year_min: int,
    year_max: int,
    strict_pi: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fetch office counts (`appln_auth`) and person-role links (`applt` & `invt`) for geography & borrowing."""
    _, _, distinct, func, _, _, _ = sa_primitives()
    models = patstat_models()
    TLS201 = models["TLS201_APPLN"]
    TLS206 = models["TLS206_PERSON"]
    TLS207 = models["TLS207_PERS_APPLN"]

    def _q_apps(chunk: list[int]):
        conds = [TLS201.appln_id < 900_000_000, TLS201.docdb_family_id.in_(chunk)]
        if strict_pi:
            conds.append(TLS201.ipr_type == "PI")
        return db.query(
            TLS201.appln_id,
            TLS201.docdb_family_id,
            TLS201.appln_auth,
            TLS201.appln_kind,
            TLS201.appln_filing_year,
            TLS201.earliest_filing_year,
        ).filter(*conds)

    apps_df = query_in_chunks(patstat, sector_family_ids, _q_apps, chunk_size=2500)
    if apps_df.empty:
        return pd.DataFrame(), pd.DataFrame()

    fam_yr = apps_df[apps_df["earliest_filing_year"] < 9999].groupby("docdb_family_id")["earliest_filing_year"].min()
    apps_df["family_year"] = apps_df["docdb_family_id"].map(fam_yr)
    apps_df = apps_df[apps_df["family_year"].between(year_min, year_max)].copy()

    appln_ids = apps_df["appln_id"].astype(int).unique().tolist()

    def _q_pers(chunk: list[int]):
        return (
            db.query(
                TLS207.appln_id,
                TLS207.person_id,
                TLS207.applt_seq_nr,
                TLS207.invt_seq_nr,
                func.trim(TLS206.person_ctry_code).label("ctry"),
                TLS206.nuts,
                TLS206.nuts_level,
            )
            .join(TLS206, TLS206.person_id == TLS207.person_id)
            .filter(TLS207.appln_id.in_(chunk))
        )

    pers_raw = query_in_chunks(patstat, appln_ids, _q_pers, chunk_size=2500)
    if pers_raw.empty:
        return apps_df, pd.DataFrame()

    merged = pers_raw.merge(
        apps_df[["appln_id", "docdb_family_id", "appln_auth", "appln_filing_year", "family_year"]],
        on="appln_id",
        how="inner",
    )

    applt_rows = merged[merged["applt_seq_nr"] > 0].copy().assign(role="applicant", year=lambda d: d["family_year"])
    invt_rows = merged[merged["invt_seq_nr"] > 0].copy().assign(role="inventor", year=lambda d: d["family_year"])
    links_df = pd.concat([applt_rows, invt_rows], ignore_index=True)
    return apps_df, links_df


def fetch_epab_cohort_corpus(
    epab: Any,
    patstat: Any,
    db: Any,
    sector_family_ids: list[int],
    *,
    batch_size: int = 5000,
    strict_pi: bool = True,
) -> pd.DataFrame:
    """Bridge frozen PATSTAT `docdb_family_id`s to EP applications and stream English EPAB full text (`T20`).

    Handles EPC Art. 14 asymmetry: `title` is trilingual (`en, de, fr`), `B1` has trilingual `claims`
    but NO `abstract`, whereas `A1`/`A2` carry `abstract` in procedural language (`EN`). Merges `A` + `B`
    publications per `application.number` so every EP invention gets best English title, abstract, and claims!
    """
    models = patstat_models()
    TLS201 = models["TLS201_APPLN"]
    TLS202 = models["TLS202_APPLN_TITLE"]
    TLS203 = models["TLS203_APPLN_ABSTR"]

    def _q_ep(chunk: list[int]):
        conds = [
            TLS201.appln_id < 900_000_000,
            TLS201.docdb_family_id.in_(chunk),
            TLS201.appln_auth == "EP",
        ]
        if strict_pi:
            conds.append(TLS201.ipr_type == "PI")
        return (
            db.query(
                TLS201.appln_id,
                TLS201.docdb_family_id,
                TLS201.appln_nr,
                TLS201.appln_nr_epodoc,
                TLS201.earliest_filing_year.label("year"),
                TLS202.appln_title.label("patstat_title"),
                TLS203.appln_abstract.label("patstat_abstract"),
            )
            .select_from(TLS201)
            .outerjoin(TLS202, TLS201.appln_id == TLS202.appln_id)
            .outerjoin(TLS203, TLS201.appln_id == TLS203.appln_id)
            .filter(*conds)
        )

    ep_apps = query_in_chunks(patstat, sector_family_ids, _q_ep, chunk_size=2500)
    if ep_apps.empty:
        return pd.DataFrame()

    # Query EPAB table directly via SQL on `epab.full_table_name` for matching EP application numbers (`T20 [cell 36]`)
    raw_nrs = ep_apps["appln_nr"].dropna().astype(str).str.strip().unique().tolist()
    table_name = epab.full_table_name

    epab_rows: list[dict[str, Any]] = []
    for start in range(0, len(raw_nrs), 400):
        chunk = raw_nrs[start : start + 400]
        # Match either exact `application.number` or prefix without check digit (`.X`)
        like_clauses = " OR ".join(
            f"application.number LIKE '{re.sub(r'[^0-9A-Za-z.]', '', nr)}%'" for nr in chunk if nr
        )
        if not like_clauses:
            continue
        sql = f"""
            SELECT
                epab_doc_id,
                publication.number AS pub_number,
                publication.kind AS pub_kind,
                publication.date AS pub_date,
                publication.language AS pub_lang,
                application.number AS app_number,
                title,
                abstract,
                claims
            FROM `{table_name}`
            WHERE {like_clauses}
        """
        df_batch = pd.DataFrame(epab.sql_query(sql))
        if not df_batch.empty:
            epab_rows.extend(df_batch.to_dict(orient="records"))

    # Consolidate `A1`/`A2` (abstract) and `B1` (trilingual claims) per base application number
    def _serialize_raw_claims(val: Any) -> str:
        if val is None:
            return ""
        if hasattr(val, "tolist") and not isinstance(val, (str, bytes)):
            val = val.tolist()
        if isinstance(val, (list, dict)):
            return json.dumps(val, ensure_ascii=False)
        return str(val)

    by_app: dict[str, dict[str, str]] = {}
    for rec in epab_rows:
        app_no = str(rec.get("app_number", "")).split(".")[0].strip()
        if not app_no:
            continue
        slot = by_app.setdefault(
            app_no,
            {"epab_title": "", "epab_abstract": "", "epab_claims": "", "epab_claims_raw": "", "pub_kinds": ""},
        )
        t_en = text_in(rec.get("title"), language="EN")
        a_en = text_in(rec.get("abstract"), language="EN")
        c_en = text_in(rec.get("claims"), language="EN")
        kind = str(rec.get("pub_kind", "")).strip()
        if t_en and not slot["epab_title"]:
            slot["epab_title"] = t_en
        if a_en and not slot["epab_abstract"]:
            slot["epab_abstract"] = a_en
        # Prefer granted B1 English claims if available, else A1/A2 claims
        if c_en and (kind.startswith("B") or not slot["epab_claims"]):
            slot["epab_claims"] = c_en
            slot["epab_claims_raw"] = _serialize_raw_claims(rec.get("claims"))
        slot["pub_kinds"] = ",".join(sorted(set(filter(None, slot["pub_kinds"].split(",") + [kind]))))

    ep_apps["app_base"] = ep_apps["appln_nr"].fillna("").astype(str).str.split(".").str[0].str.strip()
    epab_df = pd.DataFrame.from_dict(by_app, orient="index").reset_index().rename(columns={"index": "app_base"})
    if not epab_df.empty:
        merged = ep_apps.merge(epab_df, on="app_base", how="left")
    else:
        merged = ep_apps.assign(epab_title="", epab_abstract="", epab_claims="", epab_claims_raw=None, pub_kinds="")

    merged["title_en"] = merged["epab_title"].fillna("").where(
        merged["epab_title"].fillna("") != "", merged["patstat_title"].fillna("").map(strip_tags)
    )
    # Critical T20 rule: B1 has no abstract in EPAB -> fallback cleanly to A1 abstract or PATSTAT English abstract
    merged["abstract_en"] = merged["epab_abstract"].fillna("").where(
        merged["epab_abstract"].fillna("") != "", merged["patstat_abstract"].fillna("").map(strip_tags)
    )
    merged["text_for_sbert"] = (
        merged["title_en"].astype(str).str.strip() + ". " + merged["abstract_en"].astype(str).str.strip()
    ).str.strip(" .")

    return (
        merged[merged["text_for_sbert"].str.len() > 20]
        .sort_values(["docdb_family_id", "epab_claims"], ascending=[True, False])
        .drop_duplicates("docdb_family_id")
        .reset_index(drop=True)
    )


def fit_reproducible_bertopic(
    corpus_df: pd.DataFrame,
    *,
    text_col: str = "text_for_sbert",
    year_col: str = "year",
    model_name: str = "graziasveva93/sbert-adapt-ub",
    batch_size: int = 64,
    umap_n_neighbors: int = 15,
    umap_n_components: int = 5,
    umap_min_dist: float = 0.0,
    random_state: int = 42,
    min_cluster_size: int = 15,
    sector_stop_words: Iterable[str] = (),
    cached_embeddings_path: Path | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Run Tutorial 21 (`T21 [cell 62-66]`) reproducible `BERTopic` pipeline.

    Enforces:
    1. Raw natural text into `SentenceTransformer("graziasveva93/sbert-adapt-ub")` (`384`-dim, `normalize_embeddings=True`).
    2. `UMAP(..., random_state=42)` + `HDBSCAN(min_cluster_size=...)`.
    3. `CountVectorizer(stop_words=list(ENGLISH_STOP_WORDS | PATENT_STOP_WORDS | SECTOR_WORDS), ngram_range=(1, 2))`
       WITHOUT `min_df` (`c-TF-IDF` concatenates documents per topic!).
    """
    from bertopic import BERTopic
    from hdbscan import HDBSCAN
    from sentence_transformers import SentenceTransformer
    from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS
    from umap import UMAP

    docs = corpus_df[text_col].fillna("").astype(str).tolist()
    if len(docs) < max(min_cluster_size * 2, 10):
        min_cluster_size = max(3, len(docs) // 4)
        umap_n_neighbors = max(2, min(umap_n_neighbors, len(docs) - 2))
        umap_n_components = max(2, min(umap_n_components, len(docs) - 3))

    st_model = SentenceTransformer(model_name)
    max_seq = int(getattr(st_model, "max_seq_length", 512))
    tok_lens = np.array([len(st_model.tokenizer.encode(t, truncation=False)) for t in docs])
    trunc_share = float((tok_lens > max_seq).mean()) if len(tok_lens) else 0.0
    median_tokens = float(np.median(tok_lens)) if len(tok_lens) else 0.0

    if cached_embeddings_path is not None and cached_embeddings_path.exists():
        embeddings = np.load(cached_embeddings_path)
        if embeddings.shape[0] != len(docs):
            embeddings = st_model.encode(docs, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=True)
            np.save(cached_embeddings_path, embeddings)
    else:
        embeddings = st_model.encode(docs, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=True)
        if cached_embeddings_path is not None:
            np.save(cached_embeddings_path, embeddings)

    stop_union = list(
        set(ENGLISH_STOP_WORDS)
        | PATENT_STOP_WORDS
        | {str(w).strip().lower() for w in sector_stop_words if str(w).strip()}
    )

    # CRITICAL COURSE RULE (T21 [cell 62]): NEVER set `min_df` inside BERTopic's CountVectorizer!
    vectorizer = CountVectorizer(stop_words=stop_union, ngram_range=(1, 2))
    umap_model = UMAP(
        n_neighbors=umap_n_neighbors,
        n_components=umap_n_components,
        min_dist=umap_min_dist,
        metric="cosine",
        random_state=random_state,
    )
    hdbscan_model = HDBSCAN(
        min_cluster_size=min_cluster_size,
        metric="euclidean",
        cluster_selection_method="eom",
        prediction_data=True,
    )

    topic_model = BERTopic(
        embedding_model=st_model,
        umap_model=umap_model,
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer,
        calculate_probabilities=False,
        verbose=False,
    )
    topics, _ = topic_model.fit_transform(docs, embeddings=embeddings)

    assigned_df = corpus_df.copy()
    assigned_df["topic"] = topics
    topic_info = topic_model.get_topic_info()

    n_substantive = int((topic_info["Topic"] != -1).sum())
    outlier_share = float((np.asarray(topics) == -1).mean()) if len(topics) else 0.0
    diagnostics = {
        "n_documents_encoded": len(docs),
        "embedding_dim": int(embeddings.shape[1]) if embeddings.ndim == 2 else 384,
        "max_seq_length": max_seq,
        "median_tokens": round(median_tokens, 1),
        "truncation_share": round(trunc_share, 4),
        "n_substantive_topics": n_substantive,
        "outlier_topic_minus1_share": round(outlier_share, 4),
        "min_cluster_size_used": min_cluster_size,
    }
    return assigned_df, topic_info, diagnostics
