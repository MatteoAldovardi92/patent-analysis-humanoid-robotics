"""PATSTAT SQLAlchemy ORM helpers for Step 0 (Query v1.2 + Semantic Residual Candidate Pool).

Aligned with the team's Step 0 Query v1.2 (CPC + IPC branches, family table, 15-seed recall,
missed-seed diagnostics, 13 known players, keyword-only check) and Semantic Residual pool
(all B62D57/032 UNION B25J with broad/rejected locomotion keywords, excluding v1.2 families).

Enforces mandatory PATSTAT data hygiene by default:
- appln_id < 900_000_000 (excludes dummy/artificial EPO applications)
- ipr_type == "PI" (patents of invention only; set strict_pi=False only for UM inflation checks)
- earliest_filing_year < 9999 (excludes unknown date sentinel)
- func.replace(symbol, " ", "") for fixed-width CPC/IPC prefix matching
- outerjoin + COALESCE on TLS202_APPLN_TITLE / TLS203_APPLN_ABSTR
"""

from __future__ import annotations

from typing import Any, Iterable

import pandas as pd


def normalize_symbol_prefix(symbol: str) -> str:
    """Strip internal spaces and trailing SQL wildcards from a CPC/IPC symbol."""
    return symbol.replace(" ", "").rstrip("%").strip()


def _sa():
    """Lazy import of SQLAlchemy primitives so local offline unit tests work without SQLAlchemy."""
    from sqlalchemy import distinct, func, or_

    return distinct, func, or_


def _sa_case():
    """Lazy import of SQLAlchemy ``case``so existing 3-tuple ``_sa()`` unpackings stay"""
    from sqlalchemy import case

    return case 

def connect_patstat(env: str = "TEST"):
    """Instantiate EPO TIP ``PatstatClient`` and return ``(patstat, db)``."""
    from epo.tipdata.patstat import PatstatClient

    patstat = PatstatClient(env=env.upper())
    return patstat, patstat.orm()


def _patstat_models():
    """Lazy import of TIP PATSTAT models so local offline tests work cleanly."""
    from epo.tipdata.patstat.database.models import (
        TLS201_APPLN,
        TLS202_APPLN_TITLE,
        TLS203_APPLN_ABSTR,
        TLS206_PERSON,
        TLS207_PERS_APPLN,
        TLS209_APPLN_IPC,
        TLS211_PAT_PUBLN,
        TLS224_APPLN_CPC,
    )

    return (
        TLS201_APPLN,
        TLS202_APPLN_TITLE,
        TLS203_APPLN_ABSTR,
        TLS206_PERSON,
        TLS207_PERS_APPLN,
        TLS209_APPLN_IPC,
        TLS211_PAT_PUBLN,
        TLS224_APPLN_CPC,
    )


def base_appln_filters(TLS201_APPLN, strict_pi: bool = True) -> tuple:
    """Application-level PATSTAT hygiene filters."""
    filters = [
        TLS201_APPLN.appln_id < 900_000_000,
        TLS201_APPLN.earliest_filing_year < 9999,
    ]
    if strict_pi:
        filters.append(TLS201_APPLN.ipr_type == "PI")
    return tuple(filters)


def symbol_prefix_condition(symbol_column, codes: Iterable[str]):
    """OR-condition matching blank-stripped CPC or IPC prefixes."""
    _, func, or_ = _sa()
    stripped = func.replace(symbol_column, " ", "")
    patterns = [normalize_symbol_prefix(code) + "%" for code in codes]
    return or_(*(stripped.like(p) for p in patterns))


def keyword_condition(TLS202_APPLN_TITLE, TLS203_APPLN_ABSTR, terms: Iterable[str]):
    """Case-insensitive substring OR-condition across COALESCE'd title or abstract."""
    _, func, or_ = _sa()
    title = func.lower(func.coalesce(TLS202_APPLN_TITLE.appln_title, ""))
    abstract = func.lower(func.coalesce(TLS203_APPLN_ABSTR.appln_abstract, ""))
    clauses = []
    for term in terms:
        needle = f"%{term.lower()}%"
        clauses.append(title.like(needle))
        clauses.append(abstract.like(needle))
    return or_(*clauses)


def class_keyword_family_query(
    db,
    class_table,
    symbol_column,
    prefixes: Iterable[str],
    keywords: Iterable[str],
    strict_pi: bool = True,
):
    """Families with at least one application matching a class prefix AND a keyword."""
    TLS201_APPLN, TLS202_APPLN_TITLE, TLS203_APPLN_ABSTR, *_ = _patstat_models()
    return (
        db.query(TLS201_APPLN.docdb_family_id.label("docdb_family_id"))
        .select_from(TLS201_APPLN)
        .join(class_table, TLS201_APPLN.appln_id == class_table.appln_id)
        .outerjoin(TLS202_APPLN_TITLE, TLS201_APPLN.appln_id == TLS202_APPLN_TITLE.appln_id)
        .outerjoin(TLS203_APPLN_ABSTR, TLS201_APPLN.appln_id == TLS203_APPLN_ABSTR.appln_id)
        .filter(
            *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
            symbol_prefix_condition(symbol_column, prefixes),
            keyword_condition(TLS202_APPLN_TITLE, TLS203_APPLN_ABSTR, keywords),
        )
        .distinct()
    )


def v12_block_cpc(db, prefixes: Iterable[str], keywords: Iterable[str], strict_pi: bool = True):
    """Query v1.2 CPC branch (TLS224_APPLN_CPC)."""
    *_, TLS224_APPLN_CPC = _patstat_models()
    return class_keyword_family_query(
        db, TLS224_APPLN_CPC, TLS224_APPLN_CPC.cpc_class_symbol, prefixes, keywords, strict_pi=strict_pi
    )


def v12_block_ipc(db, prefixes: Iterable[str], keywords: Iterable[str], strict_pi: bool = True):
    """Query v1.2 IPC fallback branch (TLS209_APPLN_IPC) for filings missing CPC."""
    _, _, _, _, _, TLS209_APPLN_IPC, _, _ = _patstat_models()
    return class_keyword_family_query(
        db, TLS209_APPLN_IPC, TLS209_APPLN_IPC.ipc_class_symbol, prefixes, keywords, strict_pi=strict_pi
    )


def v12_sector_family_subquery(db, prefixes: Iterable[str], keywords: Iterable[str], strict_pi: bool = True):
    """CPC branch UNION IPC branch as a subquery."""
    return (
        v12_block_cpc(db, prefixes, keywords, strict_pi=strict_pi)
        .union(v12_block_ipc(db, prefixes, keywords, strict_pi=strict_pi))
        .subquery()
    )


def block_keyword_only(db, keywords: Iterable[str], strict_pi: bool = True):
    """Diagnostic check: families matching keywords regardless of CPC/IPC class."""
    TLS201_APPLN, TLS202_APPLN_TITLE, TLS203_APPLN_ABSTR, *_ = _patstat_models()
    return (
        db.query(TLS201_APPLN.docdb_family_id.label("docdb_family_id"))
        .select_from(TLS201_APPLN)
        .outerjoin(TLS202_APPLN_TITLE, TLS201_APPLN.appln_id == TLS202_APPLN_TITLE.appln_id)
        .outerjoin(TLS203_APPLN_ABSTR, TLS201_APPLN.appln_id == TLS203_APPLN_ABSTR.appln_id)
        .filter(
            *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
            keyword_condition(TLS202_APPLN_TITLE, TLS203_APPLN_ABSTR, keywords),
        )
        .distinct()
    )


def build_v12_family_table(
    patstat,
    db,
    prefixes: Iterable[str],
    keywords: Iterable[str],
    year_min: int = 2000,
    year_max: int = 2025,
    truncated_from: int = 2023,
    strict_pi: bool = True,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Run Query v1.2 CPC + IPC branches and return ``(family_df, branch_summary)``."""
    distinct, func, _ = _sa()
    TLS201_APPLN, *_ = _patstat_models()
    fam_cpc = {int(f) for f in patstat.df(v12_block_cpc(db, prefixes, keywords, strict_pi=strict_pi))["docdb_family_id"]}
    fam_ipc = {int(f) for f in patstat.df(v12_block_ipc(db, prefixes, keywords, strict_pi=strict_pi))["docdb_family_id"]}
    all_families = fam_cpc | fam_ipc

    sector = v12_sector_family_subquery(db, prefixes, keywords, strict_pi=strict_pi)
    families = patstat.df(
        db.query(
            TLS201_APPLN.docdb_family_id,
            func.min(TLS201_APPLN.earliest_filing_year).label("priority_year"),
            func.count(distinct(TLS201_APPLN.appln_id)).label("n_applications"),
            func.count(distinct(TLS201_APPLN.appln_auth)).label("n_offices"),
        )
        .filter(
            *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
            TLS201_APPLN.docdb_family_id.in_(sector.select()),
        )
        .group_by(TLS201_APPLN.docdb_family_id)
    )

    def _found_by(fam: int) -> str:
        if fam in fam_cpc and fam in fam_ipc:
            return "CPC+IPC"
        return "CPC" if fam in fam_cpc else "IPC only"

    families["found_by"] = families["docdb_family_id"].map(_found_by)
    families = families[families["priority_year"].between(year_min, year_max)].copy()
    families["truncated"] = families["priority_year"] >= truncated_from

    summary = {
        "cpc_branch": len(fam_cpc),
        "ipc_branch": len(fam_ipc),
        "both": len(fam_cpc & fam_ipc),
        "ipc_only": len(fam_ipc - fam_cpc),
        "total_unfiltered_years": len(all_families),
        "total_in_window": len(families),
        "truncated_count": int(families["truncated"].sum()),
        "strict_pi": int(strict_pi),
    }
    return families.reset_index(drop=True), summary


PUB_OFFICE_PRIORITY: dict[str, int] = {
    "EP": 0,
    "US": 1,
    "WO": 2,
    "CN": 3,
    "JP": 4,
    "KR": 5,
}


def select_best_family_text(df_texts: pd.DataFrame) -> pd.DataFrame:
    """Pick the best title and abstract independently per DOCDB family (English > longest)."""
    empty_cols = {
        "docdb_family_id": pd.Series(dtype="int64"),
        "title": pd.Series(dtype="object"),
        "abstract": pd.Series(dtype="object"),
    }
    if df_texts.empty:
        return pd.DataFrame(empty_cols)

    def _pick_best(text_col: str, lg_col: str, out_col: str) -> pd.DataFrame:
        sub = df_texts[["docdb_family_id", text_col, lg_col]].copy()
        sub[text_col] = sub[text_col].fillna("").astype(str).str.strip()
        sub = sub[sub[text_col] != ""]
        if sub.empty:
            return pd.DataFrame(
                {"docdb_family_id": pd.Series(dtype="int64"), out_col: pd.Series(dtype="object")}
            )
        sub["docdb_family_id"] = sub["docdb_family_id"].astype("int64")

        # === QUIZ 2/4 =========================================================
        # Replace the 3 `raise NotImplementedError(...)` / placeholder lines below:
        #   2A: Set `sub["_is_en"]` to True when `lg_col` (stripped, lowercased) == "en".
        #   2B: Set `sub["_len"]` to the character length of `sub[text_col]`.
        #   2C: Sort by `["docdb_family_id", "_is_en", "_len", text_col]` so that
        #       English (`True`) beats non-English (`False`) and longer text wins.
        #       (Careful: which columns should be ascending=True vs False?)
        # ======================================================================
        raise NotImplementedError("Complete QUIZ 2A-2C in select_best_family_text()")
        sub["_is_en"] = True 
        sub["_len"] = len(sub[text_col])
        sub = sub.sort_values(
            ["docdb_family_id", "_is_en", "_len", text_col],
            ascending=[True, False, False, True],  
        )
        return (
            sub.drop_duplicates(subset=["docdb_family_id"], keep="first")[["docdb_family_id", text_col]]
            .rename(columns={text_col: out_col})
            .reset_index(drop=True)
        )

    best_titles = _pick_best("appln_title", "appln_title_lg", "title")
    best_abstracts = _pick_best("appln_abstract", "appln_abstract_lg", "abstract")
    merged = best_titles.merge(best_abstracts, on="docdb_family_id", how="outer")
    return merged[["docdb_family_id", "title", "abstract"]].reset_index(drop=True)


def select_representative_publication(df_publns: pd.DataFrame) -> pd.DataFrame:
    """Pick one coherent (publn_auth, publn_nr, publn_kind) row per DOCDB family."""
    empty_cols = {
        "docdb_family_id": pd.Series(dtype="int64"),
        "publn_auth": pd.Series(dtype="object"),
        "publn_nr": pd.Series(dtype="object"),
        "publn_kind": pd.Series(dtype="object"),
    }
    if df_publns.empty:
        return pd.DataFrame(empty_cols)

    sub = df_publns[["docdb_family_id", "publn_auth", "publn_nr", "publn_kind", "publn_date"]].copy()
    for col in ("publn_auth", "publn_nr", "publn_kind"):
        sub[col] = sub[col].fillna("").astype(str).str.strip()
    sub = sub[(sub["publn_auth"] != "") & (sub["publn_nr"] != "")]
    if sub.empty:
        return pd.DataFrame(empty_cols)

    sub["docdb_family_id"] = sub["docdb_family_id"].astype("int64")

    # === QUIZ 3/4 =============================================================
    # Replace the `raise NotImplementedError(...)` and 3 placeholder lines below:
    #   3A: Map `sub["publn_auth"].str.upper()` via `PUB_OFFICE_PRIORITY` (default 99, int).
    #   3B: Set `sub["_grant_rank"]` to 0 if `publn_kind` starts with "B" (granted), else 1.
    #   3C: Parse `sub["publn_date"]` with `pd.to_datetime(..., errors="coerce")` and
    #       fill `NaT` (including PATSTAT sentinel 9999-12-31) with `pd.Timestamp.max`.
    # ==========================================================================
    raise NotImplementedError("Complete QUIZ 3A-3C in select_representative_publication()")
    sub["_office_rank"] = PUB_OFFICE_PRIORITY(sub["publn_auth"].str.upper())
    sub["_grant_rank"] = [ 0 if pbln_kind.startwith("B") else 1]
    sub["_publn_date"] = None   # QUIZ 3C

    sub = sub.sort_values(
        ["docdb_family_id", "_office_rank", "_grant_rank", "_publn_date", "publn_nr"],
        ascending=[True, True, True, True, True],
    )
    return (
        sub.drop_duplicates(subset=["docdb_family_id"], keep="first")[
            ["docdb_family_id", "publn_auth", "publn_nr", "publn_kind"]
        ]
        .reset_index(drop=True)
    )


def fetch_family_texts_for_ids(
    patstat,
    db,
    family_ids: Iterable[int],
    strict_pi: bool = True,
    chunk_size: int = 1000,
) -> pd.DataFrame:
    """Fetch one English-priority title + abstract and one coherent representative publn per DOCDB family."""
    TLS201_APPLN, TLS202_APPLN_TITLE, TLS203_APPLN_ABSTR, _, _, _, TLS211_PAT_PUBLN, _ = _patstat_models()
    ids = sorted({int(x) for x in family_ids})
    out_cols = ["docdb_family_id", "title", "abstract", "publn_auth", "publn_nr", "publn_kind"]
    if not ids:
        return pd.DataFrame(columns=out_cols)

    frames: list[pd.DataFrame] = []
    for i in range(0, len(ids), chunk_size):
        chunk = ids[i : i + chunk_size]

        # Query A: Texts only (no TLS211 -> avoids m x n Cartesian row multiplication)
        q_texts = (
            db.query(
                TLS201_APPLN.docdb_family_id.label("docdb_family_id"),
                TLS202_APPLN_TITLE.appln_title_lg.label("appln_title_lg"),
                TLS202_APPLN_TITLE.appln_title.label("appln_title"),
                TLS203_APPLN_ABSTR.appln_abstract_lg.label("appln_abstract_lg"),
                TLS203_APPLN_ABSTR.appln_abstract.label("appln_abstract"),
            )
            .select_from(TLS201_APPLN)
            .outerjoin(TLS202_APPLN_TITLE, TLS201_APPLN.appln_id == TLS202_APPLN_TITLE.appln_id)
            .outerjoin(TLS203_APPLN_ABSTR, TLS201_APPLN.appln_id == TLS203_APPLN_ABSTR.appln_id)
            .filter(
                *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
                TLS201_APPLN.docdb_family_id.in_(chunk),
            )
        )

        # Query B: Publications only (keeps auth, nr, kind strictly from the same TLS211 row)
        q_publns = (
            db.query(
                TLS201_APPLN.docdb_family_id.label("docdb_family_id"),
                TLS211_PAT_PUBLN.publn_auth.label("publn_auth"),
                TLS211_PAT_PUBLN.publn_nr.label("publn_nr"),
                TLS211_PAT_PUBLN.publn_kind.label("publn_kind"),
                TLS211_PAT_PUBLN.publn_date.label("publn_date"),
            )
            .select_from(TLS201_APPLN)
            .join(TLS211_PAT_PUBLN, TLS201_APPLN.appln_id == TLS211_PAT_PUBLN.appln_id)
            .filter(
                *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
                TLS201_APPLN.docdb_family_id.in_(chunk),
            )
        )

        # === QUIZ 4A/4 ========================================================
        # 1. Run `patstat.df(q_texts)` through `select_best_family_text(...)`.
        # 2. Run `patstat.df(q_publns)` through `select_representative_publication(...)`.
        # 3. Left-merge both onto `base` on `"docdb_family_id"` and append `chunk_df[out_cols]`.
        # ======================================================================
        raise NotImplementedError("Complete QUIZ 4A/4 in fetch_family_texts_for_ids()")
        best_texts = None  # QUIZ 4A step 1
        best_publns = None  # QUIZ 4A step 2
        base = pd.DataFrame({"docdb_family_id": pd.Series(chunk, dtype="int64")})
        chunk_df = base  # QUIZ 4A step 3
        frames.append(chunk_df[out_cols])

    return pd.concat(frames, ignore_index=True).drop_duplicates(subset=["docdb_family_id"]).reset_index(drop=True)


def fetch_candidate_pool_outside_v12(
    patstat,
    db,
    v12_family_ids: set[int],
    *,
    unconditional_prefixes: Iterable[str],
    broad_b25j_prefix: str,
    broad_keywords: Iterable[str],
    year_min: int = 2000,
    year_max: int = 2025,
    strict_pi: bool = True,
) -> pd.DataFrame:
    """Pull English-abstract candidate families OUTSIDE Query v1.2 for Semantic Residual search.

    Candidate perimeter: all families in ``unconditional_prefixes`` (e.g. ``B62D57/032``)
    UNION ``broad_b25j_prefix`` intersected with ``broad_keywords`` (CPC or IPC), minus ``v12_family_ids``.
    """
    _, func, or_ = _sa()
    (
        TLS201_APPLN,
        TLS202_APPLN_TITLE,
        TLS203_APPLN_ABSTR,
        _,
        _,
        TLS209_APPLN_IPC,
        _,
        TLS224_APPLN_CPC,
    ) = _patstat_models()

    def _pool_query(class_tbl, sym_col):
        # === QUIZ 4B/4 ========================================================
        # `appln_abstract_lg == "en"` is already filtered below, but `appln_title`
        # still uses bare `func.max(...)`, so CJK titles beat English titles!
        # TASK:
        #   1. Call `case = _sa_case()`
        #   2. Build `en_title = func.max(case((TLS202_APPLN_TITLE.appln_title_lg == "en", ...), else_=None))`
        #   3. Build `any_title = func.max(TLS202_APPLN_TITLE.appln_title)`
        #   4. Replace `func.max(TLS202_APPLN_TITLE.appln_title).label("title")` below
        #      with `func.coalesce(en_title, any_title).label("title")`.
        # ======================================================================
        return (
            db.query(
                TLS201_APPLN.docdb_family_id.label("docdb_family_id"),
                func.min(TLS201_APPLN.earliest_filing_year).label("priority_year"),
                func.max(TLS202_APPLN_TITLE.appln_title).label("title"),  # QUIZ 4B: replace this line!
                func.max(TLS203_APPLN_ABSTR.appln_abstract).label("abstract"),
            )
            .select_from(TLS201_APPLN)
            .join(class_tbl, TLS201_APPLN.appln_id == class_tbl.appln_id)
            .outerjoin(TLS202_APPLN_TITLE, TLS201_APPLN.appln_id == TLS202_APPLN_TITLE.appln_id)
            .outerjoin(TLS203_APPLN_ABSTR, TLS201_APPLN.appln_id == TLS203_APPLN_ABSTR.appln_id)
            .filter(
                *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
                TLS201_APPLN.earliest_filing_year.between(year_min, year_max),
                TLS203_APPLN_ABSTR.appln_abstract_lg == "en",
                or_(
                    symbol_prefix_condition(sym_col, unconditional_prefixes),
                    (
                        symbol_prefix_condition(sym_col, [broad_b25j_prefix])
                        & keyword_condition(TLS202_APPLN_TITLE, TLS203_APPLN_ABSTR, broad_keywords)
                    ),
                ),
            )
            .group_by(TLS201_APPLN.docdb_family_id)
        )

    cand_cpc = patstat.df(_pool_query(TLS224_APPLN_CPC, TLS224_APPLN_CPC.cpc_class_symbol))
    cand_ipc = patstat.df(_pool_query(TLS209_APPLN_IPC, TLS209_APPLN_IPC.ipc_class_symbol))
    cand_df = (
        pd.concat([cand_cpc, cand_ipc], ignore_index=True)
        .drop_duplicates(subset=["docdb_family_id"])
        .reset_index(drop=True)
    )
    if cand_df.empty:
        return cand_df
    cand_df["docdb_family_id"] = cand_df["docdb_family_id"].astype(int)
    cand_df = cand_df[~cand_df["docdb_family_id"].isin(v12_family_ids)].reset_index(drop=True)
    cand_df["text"] = (
        cand_df["title"].fillna("").astype(str).str.strip()
        + ". "
        + cand_df["abstract"].fillna("").astype(str).str.strip()
    ).str.strip()
    return cand_df


def check_seed_recall(
    db,
    seeds: dict[str, dict[str, Any]],
    retrieved_families: set[int],
) -> tuple[pd.DataFrame, dict[str, str]]:
    """Map seed publications via TLS211_PAT_PUBLN and compute strict (core) / broad recall."""
    TLS201_APPLN, _, _, _, _, _, TLS211_PAT_PUBLN, _ = _patstat_models()
    rows = []
    for seed_name, spec in seeds.items():
        q_rows = (
            db.query(TLS201_APPLN.docdb_family_id)
            .join(TLS211_PAT_PUBLN, TLS211_PAT_PUBLN.appln_id == TLS201_APPLN.appln_id)
            .filter(
                TLS211_PAT_PUBLN.publn_auth == spec["auth"],
                TLS211_PAT_PUBLN.publn_nr == str(spec["number"]),
            )
            .distinct()
            .all()
        )
        fams = {int(r[0]) for r in q_rows}
        rows.append(
            {
                "seed": seed_name,
                "label": spec["label"],
                "in_patstat": bool(fams),
                "found": bool(fams & retrieved_families),
                "docdb_family_id": min(fams) if fams else None,
            }
        )
    df = pd.DataFrame(rows)
    checked = df[df["in_patstat"]]
    strict = checked[checked["label"] == "core"]
    summary = {
        "strict_core": f"{int(strict['found'].sum())}/{len(strict)}",
        "broad_all": f"{int(checked['found'].sum())}/{len(checked)}",
        "not_in_patstat": ", ".join(df.loc[~df["in_patstat"], "seed"].tolist()) or "none",
    }
    return df, summary


def diagnose_family(
    db,
    family_id: int,
    prefixes: Iterable[str],
    keywords: Iterable[str],
) -> dict[str, Any]:
    """Inspect titles, abstract preview, CPC, IPC, and matched keywords for one DOCDB family."""
    (
        TLS201_APPLN,
        TLS202_APPLN_TITLE,
        TLS203_APPLN_ABSTR,
        _,
        _,
        TLS209_APPLN_IPC,
        _,
        TLS224_APPLN_CPC,
    ) = _patstat_models()
    fam = int(family_id)

    def _texts(col, tbl):
        rows = (
            db.query(col)
            .join(TLS201_APPLN, TLS201_APPLN.appln_id == tbl.appln_id)
            .filter(TLS201_APPLN.docdb_family_id == fam)
            .distinct()
            .all()
        )
        return [r[0] for r in rows if r[0]]

    def _syms(col, tbl):
        rows = (
            db.query(col)
            .join(TLS201_APPLN, TLS201_APPLN.appln_id == tbl.appln_id)
            .filter(TLS201_APPLN.docdb_family_id == fam)
            .distinct()
            .all()
        )
        return sorted({r[0].replace(" ", "") for r in rows if r[0]})

    titles = _texts(TLS202_APPLN_TITLE.appln_title, TLS202_APPLN_TITLE)
    abstracts = _texts(TLS203_APPLN_ABSTR.appln_abstract, TLS203_APPLN_ABSTR)
    cpc = _syms(TLS224_APPLN_CPC.cpc_class_symbol, TLS224_APPLN_CPC)
    ipc = _syms(TLS209_APPLN_IPC.ipc_class_symbol, TLS209_APPLN_IPC)
    blob = (" ".join(titles) + " " + " ".join(abstracts)).lower()
    norm_prefixes = tuple(normalize_symbol_prefix(p) for p in prefixes)

    return {
        "docdb_family_id": fam,
        "titles": titles,
        "abstract_preview": next((a for a in abstracts if a.isascii()), abstracts[0] if abstracts else "")[:400],
        "cpc": cpc,
        "ipc": ipc,
        "cpc_match": any(s.startswith(norm_prefixes) for s in cpc),
        "ipc_match": any(s.startswith(norm_prefixes) for s in ipc),
        "matched_keywords": [k for k in keywords if k.lower() in blob],
    }


def top_applicants_for_families(
    patstat,
    db,
    sector_subquery,
    limit: int = 30,
    strict_pi: bool = True,
) -> pd.DataFrame:
    """Top applicants (applt_seq_nr > 0) ranked by distinct DOCDB families."""
    distinct, func, _ = _sa()
    TLS201_APPLN, _, _, TLS206_PERSON, TLS207_PERS_APPLN, *_ = _patstat_models()
    n_fam = func.count(distinct(TLS201_APPLN.docdb_family_id))
    q = (
        db.query(
            TLS206_PERSON.psn_name,
            func.max(TLS206_PERSON.person_ctry_code).label("country"),
            n_fam.label("families"),
        )
        .select_from(TLS201_APPLN)
        .join(TLS207_PERS_APPLN, TLS201_APPLN.appln_id == TLS207_PERS_APPLN.appln_id)
        .join(TLS206_PERSON, TLS207_PERS_APPLN.person_id == TLS206_PERSON.person_id)
        .filter(
            *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
            TLS201_APPLN.docdb_family_id.in_(sector_subquery.select()),
            TLS207_PERS_APPLN.applt_seq_nr > 0,
        )
        .group_by(TLS206_PERSON.psn_name)
        .order_by(n_fam.desc())
        .limit(limit)
    )
    return patstat.df(q)


def known_players_for_families(
    patstat,
    db,
    sector_subquery,
    players: Iterable[str],
    strict_pi: bool = True,
) -> pd.Series:
    """Count sector DOCDB families matching each known player substring."""
    distinct, func, _ = _sa()
    TLS201_APPLN, _, _, TLS206_PERSON, TLS207_PERS_APPLN, *_ = _patstat_models()
    n_fam = func.count(distinct(TLS201_APPLN.docdb_family_id))
    hits = {}
    for player in players:
        q = (
            db.query(n_fam.label("families"))
            .select_from(TLS201_APPLN)
            .join(TLS207_PERS_APPLN, TLS201_APPLN.appln_id == TLS207_PERS_APPLN.appln_id)
            .join(TLS206_PERSON, TLS207_PERS_APPLN.person_id == TLS206_PERSON.person_id)
            .filter(
                *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
                TLS201_APPLN.docdb_family_id.in_(sector_subquery.select()),
                TLS207_PERS_APPLN.applt_seq_nr > 0,
                func.upper(TLS206_PERSON.psn_name).like(f"%{player.upper()}%"),
            )
        )
        hits[player] = int(patstat.df(q).iloc[0, 0])
    return pd.Series(hits, name="families").sort_values(ascending=False)
