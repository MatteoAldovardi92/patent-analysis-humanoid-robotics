"""Pure analytical & PATSTAT/GeoPandas functions for Step 2 (Competitive Landscape, Citations & Spillovers).

Grounded in Official Course Tutorials `T11` (`11_competitive_landscape.ipynb`),
`T30` (`30_patent_citations.ipynb`), and `T31` (`31_knowledge_spillovers.ipynb`).
"""

from __future__ import annotations

from math import comb
from pathlib import Path
import re
from typing import Any, Iterable, Sequence

import numpy as np
import pandas as pd
from scipy import stats

from src.common.tip_helpers import patstat_models, query_in_chunks, sa_primitives

# Exact 33 legal-form tokens from Tutorial 11 (`11_competitive_landscape.ipynb [cell 7]`)
LEGAL_FORMS: set[str] = {
    "INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED",
    "LLC", "LP", "PLC", "GMBH", "AG", "KG", "MBH", "SE", "SA", "SAS", "SPA", "SRL",
    "BV", "NV", "AB", "AS", "ASA", "OY", "OYJ", "KK", "KABUSHIKI", "KAISHA", "LTDA",
    "PTY", "THE", "AKTIENGESELLSCHAFT", "GESELLSCHAFT",
}

_DOTTED_LEGAL_RE = re.compile(
    r"\b(?:S\s*\.\s*P\s*\.\s*A\.?|S\s*\.\s*R\s*\.\s*L\.?|N\s*\.\s*V\.?|B\s*\.\s*V\.?|"
    r"G\s*\.\s*M\s*\.\s*B\s*\.\s*H\.?|K\s*\.\s*K\.?|S\s*\.\s*A\s*\.\s*S\.?|S\s*\.\s*A\.?|"
    r"P\s*\.\s*L\s*\.\s*C\.?|L\s*\.\s*L\s*\.\s*C\.?|CO\.\s*,\s*LTD\.?)\b",
    flags=re.IGNORECASE,
)

# Deterministic CJK legal-form & missing `psn_sector` inference patterns (V2 hygiene upgrade)
_CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")
_CJK_LEGAL_SUFFIX_RE = re.compile(
    r"(?:集团股份有限公司|股份有限公司|有限责任公司|集团有限公司|有限公司|株式会社|有限会社|合同会社|주식회사|유한회사)+"
)
_CORP_LEGAL_FORM_RE = re.compile(
    r"\b(?:INC|INCORPORATED|CORP|CORPORATION|LTD|LIMITED|LLC|LP|PLC|GMBH|AG|KG|MBH|SE|"
    r"SAS|SPA|SRL|BV|NV|AB|OY|OYJ|KK|KABUSHIKI|KAISHA|LTDA|PTY|AKTIENGESELLSCHAFT|GESELLSCHAFT|COMPANY)\b|"
    r"\bCO\.?\s*$",
    flags=re.IGNORECASE,
)
_UNIV_NAME_RE = re.compile(r"\b(?:UNIVERSITY|UNIV|POLYTECHNIC|COLLEGE)\b|大学|学院", flags=re.IGNORECASE)
_GOV_LAB_NAME_RE = re.compile(
    r"\b(?:ACADEMY OF SCIENCES|NATIONAL LAB|LABORATORY|LAB)\b|科学院|实验室",
    flags=re.IGNORECASE,
)

# Robotics-specific CPC subgroup prefixes preserved intact before 2-digit fallback (`T11 [cell 52]`)
ROBOTICS_SUBFIELD_PREFIXES: tuple[str, ...] = (
    "B62D57/032",
    "B62D57/028",
    "B62D57/024",
    "B25J9/0003",
    "B25J9/0006",
    "B25J9/0087",
    "B25J9/16",
    "B25J11/008",
    "B25J13/08",
    "B25J15/0009",
    "B25J15/08",
    "B25J15/10",
    "B25J17/02",
    "B25J19/02",
    "B25J19/06",
    "G05D1/24",
    "G05D1/02",
    "A61H3/00",
)


# ---------------------------------------------------------------------------
# 1. Entity Disambiguation & `PATSTAT_500_label_datav4.csv` Benchmarking (`T11`)
# ---------------------------------------------------------------------------


def clean_with_dictionary(name: Any) -> str:
    """Legal-form dictionary cleaner from `T11 [cell 7]` with CJK legal-suffix preservation."""
    raw = str(name or "").strip().upper()
    if _CJK_RE.search(raw):
        cleaned_cjk = _CJK_LEGAL_SUFFIX_RE.sub(" ", raw)
        cleaned_cjk = re.sub(r"[^\w ]", " ", cleaned_cjk).replace("_", " ")
        words = cleaned_cjk.split()
    else:
        words = re.sub(r"[^A-Z0-9 ]", " ", raw).split()
    while words and words[-1] in LEGAL_FORMS:
        words.pop()
    while words and words[0] in LEGAL_FORMS:
        words.pop(0)
    return " ".join(words)


def clean_with_cleanco(name: Any) -> str:
    """`cleanco.basename` + legal-form dictionary (`T11 [cell 9]`, with safe regex fallback)."""
    raw = str(name or "")
    try:
        from cleanco import basename

        stripped = basename(raw)
    except ImportError:
        stripped = _DOTTED_LEGAL_RE.sub(" ", raw)
    stripped = _DOTTED_LEGAL_RE.sub(" ", stripped)
    return clean_with_dictionary(stripped)


def apply_groups_regex(name: str, groups_map: dict[str, str] | None = None) -> str:
    """Apply verified parent-subsidiary regex rules (`GROUPS` in `T30`/`T40`)."""
    if not groups_map:
        return name
    for canonical, pattern in groups_map.items():
        if re.search(pattern, name, flags=re.IGNORECASE):
            return canonical
    return name


def harmonize_name(
    name: Any,
    *,
    method: str = "cleanco",
    groups_map: dict[str, str] | None = None,
) -> str:
    """Clean one `psn_name` string and apply optional verified `GROUPS` consolidation."""
    raw = str(name or "").strip()
    if method == "dictionary":
        cleaned = clean_with_dictionary(raw)
    elif method == "cleanco":
        cleaned = clean_with_cleanco(raw)
    elif method == "raw":
        cleaned = raw.upper()
    else:
        raise ValueError(f"Unsupported name_cleaning_method: {method!r}")
    base = cleaned or raw.upper()
    return apply_groups_regex(base, groups_map=groups_map)


def applicant_type(psn_sector: Any) -> str:
    """Map PATSTAT `psn_sector` to readable institutional categories (`T11 [cell 10]`)."""
    sec = str(psn_sector or "").strip().upper()
    if "COMPANY" in sec:
        return "firm"
    if "UNIVERSITY" in sec:
        return "university"
    if "GOV" in sec or "NON-PROFIT" in sec:
        return "government / non-profit"
    if "HOSPITAL" in sec:
        return "hospital"
    if "INDIVIDUAL" in sec:
        return "individual"
    return "unknown"


def infer_unknown_applicant_type(
    raw_psn_name: Any,
    consolidated_applicant: str,
    *,
    groups_map: dict[str, str] | None = None,
) -> str:
    """Deterministically infer institutional type when PATSTAT `psn_sector` is blank/unknown.

    Priority:
      1. Verified corporate group in `config/groups_map.yaml` -> `firm`
      2. Explicit university keyword -> `university`
      3. Explicit corporate legal suffix (Latin or CJK) -> `firm`
      4. Explicit public lab / academy keyword -> `government / non-profit`
      5. Otherwise remain `unknown`
    """
    if groups_map and consolidated_applicant in groups_map:
        return "firm"
    raw = str(raw_psn_name or "").strip()
    if not raw:
        return "unknown"
    if _UNIV_NAME_RE.search(raw):
        return "university"
    if _CORP_LEGAL_FORM_RE.search(raw) or _DOTTED_LEGAL_RE.search(raw) or _CJK_LEGAL_SUFFIX_RE.search(raw):
        return "firm"
    if _GOV_LAB_NAME_RE.search(raw):
        return "government / non-profit"
    return "unknown"


def filter_corporate_owners(
    owners_df: pd.DataFrame,
    *,
    method: str = "cleanco",
    groups_map: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Filter corporate (`firm`) family owners using PATSTAT `psn_sector` + deterministic `unknown` rescue.

    Ensures 100% firm-universe consistency across Step 2, Step 3 (`Runs 01-03`), and Step 4 (`Run 01`)
    so newly formed startups with blank PATSTAT `psn_sector` (e.g., `FIGURE AI`, `LIMX DYNAMICS`)
    are retained alongside `COMPANY` records while universities and public labs remain excluded.
    Returns deduplicated `(docdb_family_id, firm)` rows.
    """
    if owners_df.empty:
        return pd.DataFrame(columns=["docdb_family_id", "firm"])
    df = owners_df[["docdb_family_id", "psn_name", "psn_sector"]].copy()
    unique_psn = df["psn_name"].dropna().unique()
    name_map = {n: harmonize_name(n, method=method, groups_map=groups_map) for n in unique_psn}
    df["firm"] = df["psn_name"].map(name_map).fillna("UNKNOWN")
    df["type"] = df["psn_sector"].map(applicant_type)
    unk_mask = df["type"] == "unknown"
    if unk_mask.any():
        df.loc[unk_mask, "type"] = [
            infer_unknown_applicant_type(psn, app, groups_map=groups_map)
            for psn, app in zip(df.loc[unk_mask, "psn_name"], df.loc[unk_mask, "firm"])
        ]
    type_prio = {"firm": 5, "university": 4, "government / non-profit": 3, "hospital": 2, "individual": 1, "unknown": 0}
    df["_tprio"] = df["type"].map(type_prio).fillna(0)
    best_type = df.sort_values("_tprio", ascending=False).drop_duplicates("firm").set_index("firm")["type"]
    df["type"] = df["firm"].map(best_type)
    return df.loc[df["type"] == "firm", ["docdb_family_id", "firm"]].drop_duplicates().reset_index(drop=True)


def prepare_applicants(
    raw_df: pd.DataFrame,
    *,
    method: str = "cleanco",
    groups_map: dict[str, str] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Consolidate `psn_name`, assign modal country, and deduplicate `(unit_id, applicant)` (`T11 [cell 11]`).

    Returns `(clean_links_df, merged_variants_audit_df)`.
    """
    if raw_df.empty:
        empty = pd.DataFrame(columns=["unit_id", "year", "applicant", "type", "ctry", "psn_id"])
        return empty, pd.DataFrame(columns=["applicant", "psn_name", "families"])

    df = raw_df.copy()
    unique_psn = df["psn_name"].dropna().unique()
    name_map = {n: harmonize_name(n, method=method, groups_map=groups_map) for n in unique_psn}
    df["applicant"] = df["psn_name"].map(name_map).fillna("UNKNOWN")
    df["type"] = df["psn_sector"].map(applicant_type)
    unk_mask = df["type"] == "unknown"
    if unk_mask.any():
        df.loc[unk_mask, "type"] = [
            infer_unknown_applicant_type(psn, app, groups_map=groups_map)
            for psn, app in zip(df.loc[unk_mask, "psn_name"], df.loc[unk_mask, "applicant"])
        ]
    df["ctry"] = df["ctry"].fillna("").astype(str).str.strip().replace("", np.nan)

    # Audit every applicant group merging >= 2 distinct `psn_name` strings (`T40 [cell 11]` check)
    var_counts = (
        df.groupby(["applicant", "psn_name"], as_index=False)["unit_id"]
        .nunique()
        .rename(columns={"unit_id": "families"})
    )
    multi = var_counts.groupby("applicant")["psn_name"].transform("nunique") > 1
    merged_audit = var_counts[multi].sort_values(["applicant", "families"], ascending=[True, False]).reset_index(drop=True)

    # Modal non-empty country per consolidated applicant
    known = df.dropna(subset=["ctry"]).drop_duplicates(["unit_id", "applicant", "ctry"])
    if not known.empty:
        main_ctry = known.groupby("applicant")["ctry"].agg(lambda c: c.value_counts().index[0])
        df["ctry"] = df["applicant"].map(main_ctry)

    # Modal institutional type (preferring 'firm'/'university' over 'unknown')
    type_prio = {"firm": 5, "university": 4, "government / non-profit": 3, "hospital": 2, "individual": 1, "unknown": 0}
    df["_tprio"] = df["type"].map(type_prio).fillna(0)
    best_type = df.sort_values("_tprio", ascending=False).drop_duplicates("applicant").set_index("applicant")["type"]
    df["type"] = df["applicant"].map(best_type)

    cols = ["unit_id", "year", "applicant", "type", "ctry"]
    if "psn_id" in df.columns:
        cols.append("psn_id")
    dedup = df[cols].drop_duplicates(["unit_id", "applicant"]).reset_index(drop=True)
    return dedup, merged_audit


def pairs_inside(group_sizes: Iterable[int]) -> int:
    """Count unordered pairs $\\sum_k \\binom{n_k}{2}$ (`T11 [cell 15]`)."""
    return sum(comb(int(n), 2) for n in group_sizes)


def precision_recall_f1(gold_groups: Sequence[Any], predicted_groups: Sequence[Any]) -> dict[str, float | int]:
    """Pairwise Precision, Recall, $F_1$, and V-measure against `PATSTAT_500_label_datav4.csv` (`T11 [cell 15]`)."""
    import warnings
    from sklearn.metrics import homogeneity_completeness_v_measure

    df = pd.DataFrame({"gold": list(gold_groups), "pred": list(predicted_groups)})
    tp = pairs_inside(df.groupby(["gold", "pred"]).size())
    tp_fp = pairs_inside(df.groupby("pred").size())
    tp_fn = pairs_inside(df.groupby("gold").size())
    precision = tp / tp_fp if tp_fp else 1.0
    recall = tp / tp_fn if tp_fn else 1.0
    f1 = 2.0 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        _, _, v_meas = homogeneity_completeness_v_measure(df["gold"], df["pred"])
    return {
        "true_groups": int(df["gold"].nunique()),
        "groups_found": int(df["pred"].nunique()),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "F1": round(float(f1), 4),
        "v_measure": round(float(v_meas), 4),
    }


def benchmark_gold_standard_500(
    gold_csv_path: str | Path,
    groups_map: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Benchmark `raw`, `dictionary`, `cleanco`, and `cleanco + groups_map` on `PATSTAT_500_label_datav4.csv`."""
    p = Path(gold_csv_path)
    if not p.exists():
        return pd.DataFrame()
    gold = pd.read_csv(p)
    gold_col = "Group" if "Group" in gold.columns else "gold_group"
    name_col = "comp" if "comp" in gold.columns else "name"

    rows = []
    for label, meth, gmap in [
        ("Raw PATSTAT string (upper)", "raw", None),
        ("Method A: Legal-form dictionary (`T11`)", "dictionary", None),
        ("Method B: `cleanco` + dictionary (`T11`)", "cleanco", None),
        ("Method B + Verified `groups_map.yaml`", "cleanco", groups_map or {}),
    ]:
        preds = [harmonize_name(n, method=meth, groups_map=gmap) for n in gold[name_col]]
        res = precision_recall_f1(gold[gold_col].tolist(), preds)
        rows.append({"method": label, **res})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 2. Six Concentration Measures, Rolling Windows & Entry/Exit (`T11`)
# ---------------------------------------------------------------------------


def concentration_ratio(patents_per_firm: Sequence[float | int], k: int) -> float:
    """$k$-firm concentration ratio $CR_k$ in `[0, 100]%` (`T11 [cell 17]`)."""
    arr = np.sort(np.asarray(patents_per_firm, dtype=float))[::-1]
    tot = float(arr.sum())
    return float(100.0 * arr[:k].sum() / tot) if tot > 0 else np.nan


def herfindahl(patents_per_firm: Sequence[float | int]) -> float:
    """Unscaled Herfindahl index $HH = \\sum s_i^2 \\in [1/N, 1]$ (`T11 [cell 17]`)."""
    arr = np.asarray(patents_per_firm, dtype=float)
    tot = float(arr.sum())
    if tot <= 0:
        return np.nan
    shares = arr / tot
    return float(np.sum(shares**2))


def coefficient_of_variation(patents_per_firm: Sequence[float | int]) -> float:
    """Sample $CV = \\sigma_{ddof=1} / \\mu$ (`T11 [cell 17]`)."""
    x = np.asarray(patents_per_firm, dtype=float)
    if len(x) <= 1 or x.mean() == 0:
        return np.nan
    return float(x.std(ddof=1) / x.mean())


def lorenz_curve(patents_per_firm: Sequence[float | int]) -> tuple[np.ndarray, np.ndarray]:
    """Coordinates `(share_of_firms, share_of_patents)` of the Lorenz curve (`T11 [cell 17]`)."""
    x = np.sort(np.asarray(patents_per_firm, dtype=float))
    if len(x) == 0 or x.sum() == 0:
        return np.array([0.0, 1.0]), np.array([0.0, 1.0])
    u = np.arange(0, len(x) + 1, dtype=float) / len(x)
    v = np.concatenate([[0.0], np.cumsum(x) / x.sum()])
    return u, v


def gini(patents_per_firm: Sequence[float | int]) -> float:
    """Gini inequality coefficient $\\in [0, 1 - 1/N]$ (`T11 [cell 17]`)."""
    u, v = lorenz_curve(patents_per_firm)
    widths = np.diff(u)
    heights = (v[1:] + v[:-1]) / 2.0
    area = float(np.sum(widths * heights))
    return float((0.5 - area) / 0.5)


def lotka(patents_per_firm: Sequence[float | int]) -> tuple[float, float]:
    """Lotka OLS exponent $L$ (`log f(n) = c + L log n`) and p-value (`T11 [cell 17]`)."""
    f = pd.Series(patents_per_firm).value_counts().sort_index()
    f = f[f.index > 0]
    if len(f) < 3:
        return np.nan, np.nan
    fit = stats.linregress(np.log(f.index.astype(float)), np.log(f.values.astype(float)))
    return float(fit.slope), float(fit.pvalue)


def six_measures(patents_per_firm: Sequence[float | int]) -> dict[str, float | int]:
    """Compute all 6 Liston-Heyes & Pilkington (2004) inventive concentration measures (`T11 [cell 17]`)."""
    arr = np.asarray(patents_per_firm, dtype=float)
    arr = arr[arr > 0]
    n_firms = int(len(arr))
    if n_firms == 0:
        return {
            "firms": 0,
            "patents_sum_over_firms": 0,
            "CV": np.nan,
            "CR4_pct": np.nan,
            "CR8_pct": np.nan,
            "HH": np.nan,
            "numbers_equivalent_1_HH": np.nan,
            "Lotka_L": np.nan,
            "Lotka_pvalue": np.nan,
            "Gini": np.nan,
        }
    hh = herfindahl(arr)
    l_slope, l_pval = lotka(arr)
    return {
        "firms": n_firms,
        "patents_sum_over_firms": int(round(float(arr.sum()))),
        "CV": round(coefficient_of_variation(arr), 4) if n_firms > 1 else np.nan,
        "CR4_pct": round(concentration_ratio(arr, 4), 3),
        "CR8_pct": round(concentration_ratio(arr, 8), 3),
        "HH": round(hh, 5),
        "numbers_equivalent_1_HH": round(1.0 / hh, 3) if hh > 0 else np.nan,
        "Lotka_L": round(l_slope, 4) if pd.notna(l_slope) else np.nan,
        "Lotka_pvalue": round(l_pval, 4) if pd.notna(l_pval) else np.nan,
        "Gini": round(gini(arr), 4),
    }


def compute_rolling_concentration(
    links_df: pd.DataFrame,
    *,
    year_min: int,
    last_complete_year: int,
    window: int = 3,
    firms_only: bool = True,
) -> pd.DataFrame:
    """Compute `WINDOW`-year rolling concentration series (`T11 [cell 44]`)."""
    df = links_df[links_df["year"].between(year_min, last_complete_year)].copy()
    if firms_only and "type" in df.columns:
        df = df[df["type"] == "firm"]
    rows: list[dict[str, Any]] = []
    for y_start in range(year_min, last_complete_year - window + 2):
        y_end = y_start + window - 1
        sub = df[df["year"].between(y_start, y_end)]
        counts = sub.groupby("applicant")["unit_id"].nunique().values
        m = six_measures(counts)
        rows.append(
            {
                "window_start": y_start,
                "window_end": y_end,
                "window_mid": round((y_start + y_end) / 2.0, 1),
                "distinct_families": int(sub["unit_id"].nunique()),
                **m,
            }
        )
    return pd.DataFrame(rows)


def compute_country_kendall_and_2d(
    links_df: pd.DataFrame,
    *,
    last_complete_year: int,
    min_firms: int = 5,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute country-level 6 concentration measures, 2D rank coordinates, and Kendall's $\\tau_b$ (`T11 [cell 27-37]`)."""
    sub = links_df[(links_df["year"] <= last_complete_year) & (links_df["type"] == "firm")].dropna(subset=["ctry"])
    ctry_rows: list[dict[str, Any]] = []
    for ctry, grp in sub.groupby("ctry"):
        counts = grp.groupby("applicant")["unit_id"].nunique().values
        if len(counts) < min_firms:
            continue
        ctry_rows.append({"ctry": ctry, "distinct_families": int(grp["unit_id"].nunique()), **six_measures(counts)})

    ctry_df = pd.DataFrame(ctry_rows)
    if len(ctry_df) < 2:
        return ctry_df, pd.DataFrame()

    scores = ctry_df.set_index("ctry")[["CV", "CR4_pct", "CR8_pct", "HH", "Lotka_L", "Gini"]].copy()
    scores["Lotka_L"] = -scores["Lotka_L"].abs()  # Closer to 0 => larger -|L| => more concentrated (`T11 [cell 33]`)
    ranks = scores.rank(ascending=False, method="average")

    ctry_df["effective_size_x"] = (
        ranks[["CR4_pct", "CR8_pct", "HH", "Lotka_L"]].mean(axis=1).reindex(ctry_df["ctry"]).values
    )
    ctry_df["homogeneity_y"] = ranks[["CV", "Gini"]].mean(axis=1).reindex(ctry_df["ctry"]).values

    cols = list(scores.columns)
    tau_mat = pd.DataFrame(index=cols, columns=cols, dtype=float)
    for c1 in cols:
        for c2 in cols:
            tau, _ = stats.kendalltau(scores[c1], scores[c2], nan_policy="omit")
            tau_mat.loc[c1, c2] = round(float(tau), 3) if pd.notna(tau) else np.nan

    return ctry_df.sort_values("distinct_families", ascending=False).reset_index(drop=True), tau_mat.reset_index().rename(columns={"index": "metric"})


def compute_entry_exit_and_top_players(
    links_df: pd.DataFrame,
    first_ever_df: pd.DataFrame | None,
    *,
    year_min: int,
    last_complete_year: int,
    split_year: int = 2016,
    disappearance_mask_years: int = 3,
    top_n: int = 20,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build Top Incumbents/Entrants table and yearly Entry/Exit dynamics (`T11 [cell 45-50]`).

    Distinguishes *de alio* diversifying incumbents (`first_patent_ever << first_sector_year`)
    from *de novo* robotics startups (`first_patent_ever >= first_sector_year - 1`).
    """
    comp = links_df[links_df["year"].between(year_min, last_complete_year)].copy()
    if comp.empty:
        return pd.DataFrame(), pd.DataFrame()

    first_sec = comp.groupby("applicant")["year"].min()
    last_sec = comp.groupby("applicant")["year"].max()

    if first_ever_df is not None and not first_ever_df.empty and "psn_id" in comp.columns:
        psn_first = first_ever_df.set_index("psn_id")["first_patent_year"]
        comp["first_ever_psn"] = comp["psn_id"].map(psn_first)
        first_ever = comp.groupby("applicant")["first_ever_psn"].min().fillna(first_sec)
    else:
        first_ever = first_sec.copy()

    # Top-N applicants summary (`T11 [cell 46]`)
    tot_fams = comp.groupby("applicant")["unit_id"].nunique()
    rec_fams = comp[comp["year"] >= split_year].groupby("applicant")["unit_id"].nunique()
    meta = comp.drop_duplicates("applicant").set_index("applicant")[["type", "ctry"]]

    top_idx = tot_fams.sort_values(ascending=False).head(top_n).index
    top_rows = []
    for app in top_idx:
        fy_sec = int(first_sec.loc[app])
        fy_ever = int(first_ever.loc[app]) if pd.notna(first_ever.loc[app]) else fy_sec
        status = "incumbent" if fy_sec < split_year else "entrant"
        origin_mode = "de_novo_startup" if (fy_sec - fy_ever) <= 1 else "de_alio_diversifier"
        top_rows.append(
            {
                "applicant": app,
                "type": meta.loc[app, "type"],
                "ctry": meta.loc[app, "ctry"] if pd.notna(meta.loc[app, "ctry"]) else "",
                "families_complete": int(tot_fams.loc[app]),
                f"families_since_{split_year}": int(rec_fams.get(app, 0)),
                "first_year_in_sector": fy_sec,
                "first_patent_ever": fy_ever,
                "status": status,
                "entrant_archetype": origin_mode,
            }
        )
    top_df = pd.DataFrame(top_rows)

    # Yearly entry/exit series (`T11 [cell 48]`)
    comp["is_new_sector_app"] = comp["applicant"].map(first_sec) == comp["year"]
    comp["is_new_ever_app"] = comp["applicant"].map(first_ever) == comp["year"]
    comp["is_leaving_app"] = comp["applicant"].map(last_sec) == comp["year"]

    ee_rows = []
    for yr in range(year_min, last_complete_year + 1):
        y_df = comp[comp["year"] == yr]
        active = y_df["applicant"].nunique()
        new_sec = y_df.loc[y_df["is_new_sector_app"], "applicant"].nunique()
        new_pat = y_df.loc[y_df["is_new_ever_app"], "applicant"].nunique()
        leaving = y_df.loc[y_df["is_leaving_app"], "applicant"].nunique()

        n_fams_y = y_df["unit_id"].nunique()
        ent_fams_y = y_df.loc[y_df["is_new_sector_app"], "unit_id"].nunique()
        ent_share = round(100.0 * ent_fams_y / n_fams_y, 2) if n_fams_y > 0 else np.nan

        # Mask right-censored disappearance rate for recent years (`T11 [cell 48]`)
        disap_rate = (
            round(100.0 * leaving / active, 2)
            if (active > 0 and yr <= last_complete_year - disappearance_mask_years)
            else np.nan
        )
        ee_rows.append(
            {
                "year": yr,
                "active_applicants": int(active),
                "new_to_the_sector": int(new_sec),
                "new_to_patenting_de_novo": int(new_pat),
                "new_de_alio_diversifiers": int(max(new_sec - new_pat, 0)),
                "leaving": int(leaving),
                "rate_of_disappearance_pct": disap_rate,
                "entrants_share_of_families_pct": ent_share,
            }
        )
    return top_df, pd.DataFrame(ee_rows)


def robotics_subfield_code(cpc_symbol: str) -> str:
    """Map stripped CPC symbol to robotics-meaningful subgroup or 2-digit after-slash default (`T11 [cell 52]`)."""
    clean = str(cpc_symbol).replace(" ", "").strip()
    for pref in ROBOTICS_SUBFIELD_PREFIXES:
        if clean.startswith(pref):
            return pref
    if "/" in clean:
        mg, sub = clean.split("/", 1)
        return f"{mg}/{sub[:2]}"
    return clean[:4]


def compute_two_period_subfield_growth(
    family_cpc_df: pd.DataFrame,
    *,
    last_complete_year: int,
) -> pd.DataFrame:
    """Compare 5-year `PAST` vs. `RECENT` family counts across CPC subfields (`T11 [cell 52-54]`)."""
    if family_cpc_df.empty:
        return pd.DataFrame()
    recent = (last_complete_year - 4, last_complete_year)
    past = (recent[0] - 5, recent[0] - 1)

    df = family_cpc_df.copy()
    df["subfield"] = df["cpc_class_symbol"].map(robotics_subfield_code)
    df = df.drop_duplicates(["docdb_family_id", "subfield"])

    f_past = df[df["year"].between(past[0], past[1])].groupby("subfield")["docdb_family_id"].nunique()
    f_rec = df[df["year"].between(recent[0], recent[1])].groupby("subfield")["docdb_family_id"].nunique()

    subs = sorted(set(f_past.index) | set(f_rec.index))
    out = pd.DataFrame(
        {
            "subfield": subs,
            f"families_{past[0]}_{past[1]}": [int(f_past.get(s, 0)) for s in subs],
            f"families_{recent[0]}_{recent[1]}": [int(f_rec.get(s, 0)) for s in subs],
        }
    )
    col_p = f"families_{past[0]}_{past[1]}"
    col_r = f"families_{recent[0]}_{recent[1]}"
    out["growth_pct"] = np.where(
        out[col_p] > 0,
        ((out[col_r] / out[col_p]) - 1.0) * 100.0,
        np.nan,
    ).round(2)
    valid_med = out.loc[out[col_p] > 0, col_r].median() if (out[col_p] > 0).any() else 0.0
    out["above_median_size"] = out[col_r] >= valid_med
    return out.sort_values(col_r, ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 3. Citations (`TLS212`, `TLS215`), Tchibo Anomaly & `TLS214` NPL (`T30`)
# ---------------------------------------------------------------------------


def deduplicate_tls215_categories(categ_df: pd.DataFrame) -> pd.DataFrame:
    """Deduplicate `TLS215_CITN_CATEG` claim-group rows per 3-part key (`T30 [cell 34]`)."""
    keys = ["pat_publn_id", "citn_replenished", "citn_id"]
    if categ_df.empty:
        return pd.DataFrame(columns=[*keys, "letters"])
    df = categ_df.copy()
    df["letters"] = df["citn_categ"].fillna("").astype(str).str.strip().apply(list)
    exploded = df.explode("letters")
    exploded = exploded[exploded["letters"].notna() & (exploded["letters"].str.strip() != "")]
    if exploded.empty:
        return pd.DataFrame(columns=[*keys, "letters"])
    return (
        exploded.groupby(keys, as_index=False)["letters"]
        .agg(lambda s: "".join(sorted(set(s))))
    )


def build_inter_firm_citation_balance(
    ep_apps_df: pd.DataFrame,
    back_cites_df: pd.DataFrame,
    *,
    top_n: int = 15,
    origins: Sequence[str] = ("APP",),
    tchibo_min_in: int = 3,
    tchibo_max_out_ratio: float = 0.25,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Build `APP` inter-firm citation flows, balance table, and **Tchibo Anomaly** screen (`T30 [cell 26-32]`).

    Returns `(balance_top_df, inter_firm_edges_df, tchibo_specialists_all_firms_df)`.
    """
    if ep_apps_df.empty or back_cites_df.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    sector_ids = set(ep_apps_df["appln_id"].astype(int))
    firm_of = ep_apps_df.drop_duplicates("appln_id").set_index("appln_id")["firm"]
    filings_all = ep_apps_df.groupby("firm")["appln_id"].nunique().sort_values(ascending=False)
    top_firms = filings_all.head(top_n).index.tolist()

    inside = back_cites_df[
        back_cites_df["citn_origin"].astype(str).str.strip().isin(origins)
        & back_cites_df["cited_appln_id"].isin(sector_ids)
        & (back_cites_df["citing_appln_id"] != back_cites_df["cited_appln_id"])
    ][["citing_appln_id", "cited_appln_id"]].drop_duplicates()

    f_all = inside.assign(
        citing=inside["citing_appln_id"].map(firm_of),
        cited=inside["cited_appln_id"].map(firm_of),
    ).dropna(subset=["citing", "cited"])

    # Screen ALL firms in sector for the "Tchibo Anomaly" (`in_degree_others >= min` & `out/in <= max`)
    ext_all = f_all[f_all["citing"] != f_all["cited"]]
    self_all = f_all[f_all["citing"] == f_all["cited"]].groupby("citing").size()
    cites_others_all = ext_all.groupby("citing").size()
    cited_by_others_all = ext_all.groupby("cited").size()

    all_balance = pd.DataFrame(
        {
            "ep_applications": filings_all,
            "cites_the_others": cites_others_all,
            "is_cited_by_the_others": cited_by_others_all,
            "self_citations": self_all,
        }
    ).fillna(0).astype(int)

    def _role(row: pd.Series) -> str:
        c_in = int(row["is_cited_by_the_others"])
        c_out = int(row["cites_the_others"])
        c_self = int(row["self_citations"])
        if c_in >= tchibo_min_in and (c_out / max(c_in, 1)) <= tchibo_max_out_ratio:
            return "Upstream Knowledge Source (Tchibo Anomaly)"
        if c_in >= tchibo_min_in and (c_out >= tchibo_min_in or c_self >= tchibo_min_in):
            return "Core Architectural Hub"
        if c_out >= tchibo_min_in and c_in < tchibo_min_in:
            return "Fast Follower / Integrator"
        return "Peripheral / Independent"

    all_balance["structural_role"] = all_balance.apply(_role, axis=1)
    all_balance = all_balance.reset_index().rename(columns={"index": "firm"})

    tchibo_df = (
        all_balance[all_balance["structural_role"] == "Upstream Knowledge Source (Tchibo Anomaly)"]
        .sort_values("is_cited_by_the_others", ascending=False)
        .reset_index(drop=True)
    )

    # Top-N subgraph (`T30 [cell 30-31]`)
    f_top = f_all[f_all["citing"].isin(top_firms) & f_all["cited"].isin(top_firms)]
    flows_top = (
        f_top[f_top["citing"] != f_top["cited"]]
        .groupby(["citing", "cited"], as_index=False)
        .size()
        .rename(columns={"size": "citations"})
        .sort_values("citations", ascending=False)
    )
    balance_top = all_balance[all_balance["firm"].isin(top_firms)].copy().reset_index(drop=True)
    return balance_top, flows_top, tchibo_df


def extract_npl_years_and_lags(npl_df: pd.DataFrame, ep_apps_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Three-stage NPL publication year extraction & cohort science lag $\\Delta t_{\\text{science}}$ (`T30 [cell 45-46]`)."""
    if npl_df.empty:
        return pd.DataFrame(), pd.DataFrame()

    df = npl_df[~npl_df["npl_publn_id"].astype(str).str.strip().isin(["", "0"])].copy()
    if df.empty:
        return df, pd.DataFrame()

    yr_field = pd.to_numeric(df["npl_publn_date"].fillna("").astype(str).str.strip().str[:4], errors="coerce")
    yr_field = yr_field.where(yr_field.between(1900, 2030))
    bib = df["npl_biblio"].fillna("").astype(str)
    yr_iso = pd.to_numeric(bib.str.extract(r"\((19\d{2}|20\d{2})-\d{2}-\d{2}\)")[0], errors="coerce")
    yr_any = pd.to_numeric(bib.str.extract(r"\b(19\d{2}|20[0-2]\d)\b")[0], errors="coerce")
    df["npl_year"] = yr_field.fillna(yr_iso).fillna(yr_any)

    app_yr = ep_apps_df.drop_duplicates("appln_id").set_index("appln_id")["appln_filing_year"]
    df["appln_filing_year"] = df["citing_appln_id"].map(app_yr)
    df["age_years"] = df["appln_filing_year"] - df["npl_year"]

    # Annual NPL reliance & median science age (`T30 [cell 46]`)
    apps_per_yr = ep_apps_df.groupby("appln_filing_year")["appln_id"].nunique()
    citing_npl_per_yr = df.groupby("appln_filing_year")["citing_appln_id"].nunique()
    pos_age = df[df["age_years"].notna() & (df["age_years"] >= 0)]
    med_age_yr = pos_age.groupby("appln_filing_year")["age_years"].median()

    summary = pd.DataFrame(
        {
            "ep_applications": apps_per_yr,
            "apps_citing_npl": citing_npl_per_yr,
            "median_science_lag_years": med_age_yr,
        }
    ).fillna({"apps_citing_npl": 0})
    summary["share_citing_npl_pct"] = (
        100.0 * summary["apps_citing_npl"] / summary["ep_applications"].replace(0, np.nan)
    ).round(2)
    summary["median_science_lag_years"] = summary["median_science_lag_years"].round(2)
    return df, summary.reset_index().rename(columns={"index": "appln_filing_year"})


# ---------------------------------------------------------------------------
# 4. JTH (1993) Spatial Econometrics & `EPSG:3035` Distance Decay (`T31`)
# ---------------------------------------------------------------------------


def resolve_inventors_with_docdb_borrowing(
    app_fam_df: pd.DataFrame,
    fam_inventors_df: pd.DataFrame,
    valid_nuts2_ids: set[str],
    valid_nuts3_ids: set[str],
) -> tuple[pd.DataFrame, dict[str, int | float]]:
    """Implement `inventors_of()` (`T31 [cell 16]`) with string-length NUTS parsing & `NUTS 2021` validation.

    Avoids the `nuts_level == 4` OECD REGPAT trap by slicing `nuts.str.strip()` directly!
    """
    if app_fam_df.empty or fam_inventors_df.empty:
        return pd.DataFrame(), {"borrowed_applications": 0, "dropped_legacy_nuts_rows": 0}

    inv = app_fam_df[["appln_id", "docdb_family_id", "appln_auth"]].drop_duplicates().merge(
        fam_inventors_df, on="docdb_family_id", how="inner"
    )
    if inv.empty:
        return inv, {"borrowed_applications": 0, "dropped_legacy_nuts_rows": 0}

    inv["ctry"] = inv["person_ctry_code"].fillna("").astype(str).str.strip().replace("", np.nan)
    code = inv["nuts"].fillna("").astype(str).str.strip()

    raw_5char = code.str.len() == 5
    dropped_legacy = int((raw_5char & (~code.isin(valid_nuts3_ids))).sum()) if valid_nuts3_ids else 0

    inv["nuts2"] = code.str[:4].where(code.str.len() >= 4)
    if valid_nuts2_ids:
        inv["nuts2"] = inv["nuts2"].where(inv["nuts2"].isin(valid_nuts2_ids))
    inv["nuts3"] = code.where(code.str.len() == 5)
    if valid_nuts3_ids:
        inv["nuts3"] = inv["nuts3"].where(inv["nuts3"].isin(valid_nuts3_ids))

    inv["itself"] = inv["member_id"] == inv["appln_id"]
    best = (
        inv.assign(located=inv["nuts2"].notna())
        .groupby(["appln_id", "member_id"], as_index=False)
        .agg(located=("located", "sum"), itself=("itself", "max"))
        .sort_values(["appln_id", "located", "itself"], ascending=[True, False, False])
        .drop_duplicates("appln_id")
    )
    chosen = inv.merge(best[["appln_id", "member_id"]], on=["appln_id", "member_id"], how="inner")
    borrowed_apps = int(chosen.loc[~chosen["itself"], "appln_id"].nunique())
    regpat_rows = int((chosen["nuts_level"] == 4).sum()) if "nuts_level" in chosen.columns else 0

    return chosen, {
        "borrowed_applications": borrowed_apps,
        "dropped_legacy_nuts_rows": dropped_legacy,
        "regpat_nuts_level4_rows_retained": regpat_rows,
    }


def locate_modal_inventor_regions(
    inv_df: pd.DataFrame,
    levels: Sequence[str] = ("ctry", "nuts2", "nuts3"),
) -> pd.DataFrame:
    """Assign one modal region per `appln_id` with deterministic `min(invt_seq_nr)` tie-breaker (`T31 [cell 20]`)."""
    if inv_df.empty:
        return pd.DataFrame(columns=list(levels))

    series_map: dict[str, pd.Series] = {}
    for lvl in levels:
        sub = inv_df.dropna(subset=[lvl])
        if sub.empty:
            series_map[lvl] = pd.Series(dtype=object)
            continue
        counts = (
            sub.groupby(["appln_id", lvl], as_index=False)
            .agg(n=("person_id", "size"), first=("invt_seq_nr", "min"))
            .sort_values(["appln_id", "n", "first"], ascending=[True, False, True])
            .drop_duplicates("appln_id")
            .set_index("appln_id")[lvl]
        )
        series_map[lvl] = counts
    return pd.DataFrame(series_map)


def run_jth_localisation_suite(
    cites_df: pd.DataFrame,
    ep_loc_df: pd.DataFrame,
    *,
    levels: Sequence[str] = ("ctry", "nuts2", "nuts3"),
    exclude_same_firm: bool = False,
) -> pd.DataFrame:
    """Jaffe-Trajtenberg-Henderson (1993) same-year cohort localisation test (`T31 [cell 48, 57]`).

    Compares `applicant` vs. `examiner` co-location against the exact same-year cohort `by chance` share.
    """
    df = cites_df.copy()
    if exclude_same_firm and {"firm_citing", "firm_cited"} <= set(df.columns):
        df = df[
            df["firm_citing"].isna()
            | df["firm_cited"].isna()
            | (df["firm_citing"] != df["firm_cited"])
        ]

    rows: list[dict[str, Any]] = []
    for lvl in levels:
        same_yr_shares = (
            ep_loc_df.dropna(subset=[lvl])
            .groupby("appln_filing_year")[lvl]
            .value_counts(normalize=True)
        )

        def _loc_subset(sub_c: pd.DataFrame) -> tuple[int, float, float]:
            d = sub_c.dropna(subset=[f"{lvl}_citing", f"{lvl}_cited"])
            if d.empty:
                return 0, np.nan, np.nan
            same = (d[f"{lvl}_citing"] == d[f"{lvl}_cited"]).mean()
            key = pd.MultiIndex.from_arrays([d["citing_year"], d[f"{lvl}_cited"]])
            chance = same_yr_shares.reindex(key).fillna(0.0).mean()
            return int(len(d)), float(same), float(chance)

        n_app, obs_app, ch_app = _loc_subset(df[df["origin"] == "applicant"])
        n_exa, obs_exa, ch_exa = _loc_subset(df[df["origin"] == "examiner"])

        rows.append(
            {
                "level": lvl,
                "exclude_same_firm": exclude_same_firm,
                "applicant_obs_pct": round(100.0 * obs_app, 2) if pd.notna(obs_app) else np.nan,
                "applicant_chance_pct": round(100.0 * ch_app, 2) if pd.notna(ch_app) else np.nan,
                "applicant_lift_ratio": round(obs_app / ch_app, 2) if (pd.notna(obs_app) and pd.notna(ch_app) and ch_app > 0) else np.nan,
                "examiner_obs_pct": round(100.0 * obs_exa, 2) if pd.notna(obs_exa) else np.nan,
                "examiner_chance_pct": round(100.0 * ch_exa, 2) if pd.notna(ch_exa) else np.nan,
                "applicant_citations_used": n_app,
                "examiner_citations_used": n_exa,
            }
        )
    return pd.DataFrame(rows)


def compute_epsg3035_distance_decay(
    cites_df: pd.DataFrame,
    ep_loc_df: pd.DataFrame,
    xy_nuts3: pd.DataFrame,
    *,
    bands: Sequence[float] = (-1, 1, 100, 300, 600, 10000),
    band_labels: Sequence[str] = ("same NUTS 3", "< 100 km", "100-300 km", "300-600 km", "> 600 km"),
    exclude_same_firm: bool = False,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Compute Euclidean distance decay in km across 5 bands in `EPSG:3035` (`T31 [cell 53-55]`)."""
    df = cites_df[cites_df["origin"] == "applicant"].copy()
    if exclude_same_firm and {"firm_citing", "firm_cited"} <= set(df.columns):
        df = df[df["firm_citing"].isna() | df["firm_cited"].isna() | (df["firm_citing"] != df["firm_cited"])]

    d = df.dropna(subset=["nuts3_citing", "nuts3_cited"]).copy()
    d = d[d["nuts3_citing"].isin(xy_nuts3.index) & d["nuts3_cited"].isin(xy_nuts3.index)]
    if d.empty:
        return pd.DataFrame(), {"n_located_nuts3_applicant_cites": 0, "median_distance_km": np.nan}

    a_xy = xy_nuts3.loc[d["nuts3_citing"]]
    b_xy = xy_nuts3.loc[d["nuts3_cited"]]
    d["km"] = np.hypot(a_xy["x"].to_numpy() - b_xy["x"].to_numpy(), a_xy["y"].to_numpy() - b_xy["y"].to_numpy()) / 1000.0
    d["band"] = pd.cut(d["km"], bins=bands, labels=band_labels)

    obs_dist = d["band"].value_counts(normalize=True).reindex(band_labels).fillna(0.0)

    # Same-year JTH cohort distance distribution (`T31 [cell 53]`)
    ep_valid = ep_loc_df.dropna(subset=["nuts3"]).copy()
    ep_valid = ep_valid[ep_valid["nuts3"].isin(xy_nuts3.index)]
    chance_accum = pd.Series(0.0, index=band_labels)
    valid_pairs = 0

    by_yr = {yr: grp["nuts3"].to_numpy() for yr, grp in ep_valid.groupby("appln_filing_year")}
    pair_weights = d.groupby(["citing_year", "nuts3_cited"]).size()
    for (yr, r_cited), weight in pair_weights.items():
        cohort_regions = by_yr.get(yr)
        if cohort_regions is None or len(cohort_regions) == 0:
            continue
        r_xy = xy_nuts3.loc[r_cited]
        c_xy = xy_nuts3.loc[cohort_regions]
        dists = np.hypot(c_xy["x"].to_numpy() - float(r_xy["x"]), c_xy["y"].to_numpy() - float(r_xy["y"])) / 1000.0
        b_counts = pd.Series(pd.cut(dists, bins=bands, labels=band_labels)).value_counts(normalize=True).reindex(band_labels).fillna(0.0)
        chance_accum += b_counts * float(weight)
        valid_pairs += int(weight)

    chance_dist = chance_accum / max(valid_pairs, 1)
    out = pd.DataFrame(
        {
            "distance_band": list(band_labels),
            "applicant_obs_pct": (100.0 * obs_dist).round(2).values,
            "by_chance_pct": (100.0 * chance_dist).round(2).values,
        }
    )
    out["lift_ratio"] = (out["applicant_obs_pct"] / out["by_chance_pct"].replace(0.0, np.nan)).round(2)

    within_100 = float(out.loc[out["distance_band"].isin(["same NUTS 3", "< 100 km"]), "applicant_obs_pct"].sum())
    chance_100 = float(out.loc[out["distance_band"].isin(["same NUTS 3", "< 100 km"]), "by_chance_pct"].sum())
    return out, {
        "n_located_nuts3_applicant_cites": int(len(d)),
        "median_distance_km": round(float(d["km"].median()), 1),
        "within_100km_obs_pct": round(within_100, 2),
        "within_100km_chance_pct": round(chance_100, 2),
    }


# ---------------------------------------------------------------------------
# 5. PATSTAT Fetchers for Step 2 (`T11`, `T30`, `T31`)
# ---------------------------------------------------------------------------


def fetch_sector_applicants_raw(
    patstat: Any,
    db: Any,
    sector_family_ids: list[int],
    *,
    year_min: int,
    year_max: int,
    strict_pi: bool = True,
) -> pd.DataFrame:
    """Fetch all applicant rows (`applt_seq_nr > 0`) for the sector's DOCDB families (`T11 [cell 39]`)."""
    _, _, _, func, _, _, _ = sa_primitives()
    models = patstat_models()
    TLS201, TLS206, TLS207 = models["TLS201_APPLN"], models["TLS206_PERSON"], models["TLS207_PERS_APPLN"]

    def _q(chunk: list[int]):
        conds = [
            TLS201.appln_id < 900_000_000,
            TLS201.earliest_filing_year < 9999,
            TLS201.docdb_family_id.in_(chunk),
            TLS207.applt_seq_nr > 0,
        ]
        if strict_pi:
            conds.append(TLS201.ipr_type == "PI")
        return (
            db.query(
                TLS201.docdb_family_id.label("unit_id"),
                TLS201.appln_id,
                TLS201.appln_auth,
                TLS201.earliest_filing_year,
                TLS206.person_id,
                TLS206.psn_id,
                TLS206.psn_name,
                TLS206.han_name,
                TLS206.psn_sector,
                func.trim(TLS206.person_ctry_code).label("ctry"),
            )
            .select_from(TLS201)
            .join(TLS207, TLS207.appln_id == TLS201.appln_id)
            .join(TLS206, TLS206.person_id == TLS207.person_id)
            .filter(*conds)
        )

    df = query_in_chunks(patstat, sector_family_ids, _q, chunk_size=2500)
    if df.empty:
        return df
    fam_yr = df.groupby("unit_id")["earliest_filing_year"].min()
    df["year"] = df["unit_id"].map(fam_yr)
    return df[df["year"].between(year_min, year_max)].reset_index(drop=True)


def fetch_global_first_patent_years(
    patstat: Any,
    db: Any,
    psn_ids: Iterable[int],
    *,
    year_max: int,
) -> pd.DataFrame:
    """Chunked 5,000-`psn_id` global PATSTAT query for `first_patent_year` ever in any field (`T11 [cell 40]`)."""
    _, _, _, func, _, _, _ = sa_primitives()
    models = patstat_models()
    TLS201, TLS206, TLS207 = models["TLS201_APPLN"], models["TLS206_PERSON"], models["TLS207_PERS_APPLN"]

    clean_ids = [int(x) for x in set(psn_ids) if pd.notna(x)]

    def _q(chunk: list[int]):
        return (
            db.query(
                TLS206.psn_id,
                func.min(TLS201.earliest_filing_year).label("first_patent_year"),
            )
            .join(TLS207, TLS207.person_id == TLS206.person_id)
            .join(TLS201, TLS201.appln_id == TLS207.appln_id)
            .filter(
                TLS206.psn_id.in_(chunk),
                TLS207.applt_seq_nr > 0,
                TLS201.appln_id < 900_000_000,
                TLS201.earliest_filing_year.between(1900, year_max),
            )
            .group_by(TLS206.psn_id)
        )

    return query_in_chunks(patstat, clean_ids, _q, chunk_size=5000)
