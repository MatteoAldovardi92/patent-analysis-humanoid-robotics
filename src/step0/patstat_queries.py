"""Course-compliant PATSTAT SQLAlchemy ORM query builders for Step 0.

Enforces all mandatory PATSTAT hygiene rules from:
- knowledge_lake_matteo_aldovardi/AGENTS.md
- knowledge_lake_matteo_aldovardi/06_playbooks/PATSTAT_SQL_AND_SQLALCHEMY_PLAYBOOK.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

import pandas as pd

DUMMY_APPLN_ID_LIMIT = 900_000_000


def _sqla() -> tuple[Any, Any, Any]:
    """Lazily import SQLAlchemy helpers so non-PATSTAT scripts run without sqlalchemy."""
    from sqlalchemy import distinct, func, or_

    return distinct, func, or_


def normalize_cpc_prefix(symbol: str) -> str:
    """Strip internal spaces and trailing SQL wildcards from a CPC prefix."""
    return symbol.replace(" ", "").rstrip("%").strip()


@dataclass
class PatstatBundle:
    """Live PATSTAT client, ORM session, and imported TLS model classes."""

    client: Any
    db: Any
    TLS201_APPLN: Any
    TLS202_APPLN_TITLE: Any
    TLS203_APPLN_ABSTR: Any
    TLS224_APPLN_CPC: Any


def connect_patstat(env: str = "TEST") -> PatstatBundle:
    """Connect to EPO TIP PATSTAT (``TEST`` or ``PROD``) with lazy imports."""
    env_upper = env.upper()
    if env_upper not in {"TEST", "PROD"}:
        raise ValueError(f"PATSTAT env must be 'TEST' or 'PROD', got {env!r}")

    try:
        from epo.tipdata.patstat import PatstatClient
        from epo.tipdata.patstat.database.models import (
            TLS201_APPLN,
            TLS202_APPLN_TITLE,
            TLS203_APPLN_ABSTR,
            TLS224_APPLN_CPC,
        )
    except ImportError as exc:
        raise RuntimeError(
            "epo.tipdata.patstat is not installed in this Python environment. "
            "Run this script inside the EPO TIP Jupyter/Python environment."
        ) from exc

    client = PatstatClient(env=env_upper)
    db = client.orm()
    return PatstatBundle(
        client=client,
        db=db,
        TLS201_APPLN=TLS201_APPLN,
        TLS202_APPLN_TITLE=TLS202_APPLN_TITLE,
        TLS203_APPLN_ABSTR=TLS203_APPLN_ABSTR,
        TLS224_APPLN_CPC=TLS224_APPLN_CPC,
    )


def base_hygiene_filters(
    TLS201_APPLN: Any,
    *,
    year_min: int,
    year_max: int,
    ipr_type: str = "PI",
    max_appln_id_exclusive: int = DUMMY_APPLN_ID_LIMIT,
) -> list[Any]:
    """Return mandatory PATSTAT hygiene predicates on ``TLS201_APPLN``."""
    return [
        TLS201_APPLN.appln_id < max_appln_id_exclusive,
        TLS201_APPLN.ipr_type == ipr_type,
        TLS201_APPLN.earliest_filing_year.between(year_min, year_max),
    ]


def cpc_prefix_condition(cpc_col: Any, prefixes: Sequence[str]) -> Any:
    """OR-condition matching blank-stripped CPC symbols against normalized prefixes."""
    _, func, or_ = _sqla()
    cleaned = [normalize_cpc_prefix(p) for p in prefixes if normalize_cpc_prefix(p)]
    if not cleaned:
        raise ValueError("cpc_prefix_condition requires at least one non-empty CPC prefix.")
    sym = func.replace(cpc_col, " ", "")
    return or_(*(sym.like(f"{code}%") for code in cleaned))


def keyword_condition(title_col: Any, abstr_col: Any, terms: Sequence[str]) -> Any:
    """Case-insensitive substring OR-condition across title and abstract columns."""
    _, func, or_ = _sqla()
    cleaned = [t.strip().lower() for t in terms if t.strip()]
    if not cleaned:
        raise ValueError("keyword_condition requires at least one non-empty keyword.")
    title_l = func.lower(title_col)
    abstr_l = func.lower(abstr_col)
    return or_(
        *(title_l.like(f"%{term}%") for term in cleaned),
        *(abstr_l.like(f"%{term}%") for term in cleaned),
    )


def count_prefix_volume(
    bundle: PatstatBundle,
    prefix: str,
    *,
    year_min: int,
    year_max: int,
    keywords: Sequence[str] | None = None,
) -> tuple[int, int]:
    """Return ``(n_applns, n_docdb_families)`` for a single CPC prefix (optionally AND keywords)."""
    distinct, func, _ = _sqla()
    t201 = bundle.TLS201_APPLN
    t202 = bundle.TLS202_APPLN_TITLE
    t203 = bundle.TLS203_APPLN_ABSTR
    t224 = bundle.TLS224_APPLN_CPC

    q = (
        bundle.db.query(
            func.count(distinct(t201.appln_id)).label("n_applns"),
            func.count(distinct(t201.docdb_family_id)).label("n_families"),
        )
        .select_from(t201)
        .join(t224, t201.appln_id == t224.appln_id)
        .filter(
            *base_hygiene_filters(t201, year_min=year_min, year_max=year_max),
            cpc_prefix_condition(t224.cpc_class_symbol, [prefix]),
        )
    )
    if keywords:
        q = (
            q.outerjoin(t202, t201.appln_id == t202.appln_id)
            .outerjoin(t203, t201.appln_id == t203.appln_id)
            .filter(keyword_condition(t202.appln_title, t203.appln_abstract, keywords))
        )

    df = bundle.client.df(q)
    if df.empty:
        return 0, 0
    return int(df["n_applns"].iloc[0] or 0), int(df["n_families"].iloc[0] or 0)


def sample_prefix_families(
    bundle: PatstatBundle,
    prefix: str,
    *,
    year_min: int,
    year_max: int,
    limit: int = 20,
    keywords: Sequence[str] | None = None,
) -> pd.DataFrame:
    """Fetch a sample of English-titled/abstracted families for manual precision screening."""
    t201 = bundle.TLS201_APPLN
    t202 = bundle.TLS202_APPLN_TITLE
    t203 = bundle.TLS203_APPLN_ABSTR
    t224 = bundle.TLS224_APPLN_CPC

    q = (
        bundle.db.query(
            t201.docdb_family_id,
            t201.appln_id,
            t201.appln_auth,
            t201.earliest_filing_year,
            t202.appln_title,
            t203.appln_abstract,
        )
        .select_from(t201)
        .join(t224, t201.appln_id == t224.appln_id)
        .outerjoin(t202, t201.appln_id == t202.appln_id)
        .outerjoin(t203, t201.appln_id == t203.appln_id)
        .filter(
            *base_hygiene_filters(t201, year_min=year_min, year_max=year_max),
            cpc_prefix_condition(t224.cpc_class_symbol, [prefix]),
        )
    )
    if keywords:
        q = q.filter(keyword_condition(t202.appln_title, t203.appln_abstract, keywords))

    # Oversample slightly to deduplicate to distinct DOCDB families in pandas
    df = bundle.client.df(q.limit(limit * 4))
    if df.empty:
        return df
    df = df.sort_values(by=["appln_abstract", "appln_title"], na_position="last")
    df = df.drop_duplicates(subset=["docdb_family_id"]).head(limit).copy()
    df.insert(0, "cpc_prefix", normalize_cpc_prefix(prefix))
    return df


def count_prefix_pair_overlap(
    bundle: PatstatBundle,
    prefix_a: str,
    prefix_b: str,
    *,
    year_min: int,
    year_max: int,
) -> int:
    """Count distinct ``docdb_family_id``s carrying BOTH ``prefix_a`` and ``prefix_b``."""
    distinct, func, _ = _sqla()
    t201 = bundle.TLS201_APPLN
    t224 = bundle.TLS224_APPLN_CPC

    q_a = (
        bundle.db.query(t201.docdb_family_id.label("docdb_family_id"))
        .select_from(t201)
        .join(t224, t201.appln_id == t224.appln_id)
        .filter(
            *base_hygiene_filters(t201, year_min=year_min, year_max=year_max),
            cpc_prefix_condition(t224.cpc_class_symbol, [prefix_a]),
        )
        .distinct()
        .subquery()
    )
    q_b = (
        bundle.db.query(t201.docdb_family_id.label("docdb_family_id"))
        .select_from(t201)
        .join(t224, t201.appln_id == t224.appln_id)
        .filter(
            *base_hygiene_filters(t201, year_min=year_min, year_max=year_max),
            cpc_prefix_condition(t224.cpc_class_symbol, [prefix_b]),
        )
        .distinct()
        .subquery()
    )
    q = bundle.db.query(func.count(distinct(q_a.c.docdb_family_id)).label("n_overlap")).join(
        q_b, q_a.c.docdb_family_id == q_b.c.docdb_family_id
    )
    df = bundle.client.df(q)
    return int(df["n_overlap"].iloc[0] or 0) if not df.empty else 0


def query_seed_family_ids(
    bundle: PatstatBundle,
    *,
    cpc_prefixes: Sequence[str] | None,
    keywords: Sequence[str] | None,
    year_min: int,
    year_max: int,
) -> set[int]:
    """Return distinct ``docdb_family_id``s matching CPC prefixes, keywords, or both.

    Always uses ``outerjoin`` on ``TLS202_APPLN_TITLE`` and ``TLS203_APPLN_ABSTR``
    so filings without English abstracts are never silently dropped before OR evaluation.
    """
    t201 = bundle.TLS201_APPLN
    t202 = bundle.TLS202_APPLN_TITLE
    t203 = bundle.TLS203_APPLN_ABSTR
    t224 = bundle.TLS224_APPLN_CPC

    q = bundle.db.query(t201.docdb_family_id).select_from(t201).filter(
        *base_hygiene_filters(t201, year_min=year_min, year_max=year_max)
    )
    if cpc_prefixes:
        q = q.join(t224, t201.appln_id == t224.appln_id).filter(
            cpc_prefix_condition(t224.cpc_class_symbol, cpc_prefixes)
        )
    if keywords:
        q = (
            q.outerjoin(t202, t201.appln_id == t202.appln_id)
            .outerjoin(t203, t201.appln_id == t203.appln_id)
            .filter(keyword_condition(t202.appln_title, t203.appln_abstract, keywords))
        )

    df = bundle.client.df(q.distinct())
    if df.empty:
        return set()
    return set(df["docdb_family_id"].dropna().astype(int).tolist())


def propagate_families_to_applications(
    bundle: PatstatBundle,
    family_ids: Sequence[int],
    *,
    chunk_size: int = 5000,
) -> pd.DataFrame:
    """Expand seed ``docdb_family_id``s to all valid ``PI`` member applications.

    Uses ``outerjoin`` to attach titles and abstracts where available so non-English
    family members are preserved in the master application table.
    """
    t201 = bundle.TLS201_APPLN
    t202 = bundle.TLS202_APPLN_TITLE
    t203 = bundle.TLS203_APPLN_ABSTR

    fam_list = sorted(set(int(f) for f in family_ids))
    if not fam_list:
        return pd.DataFrame(
            columns=[
                "docdb_family_id",
                "appln_id",
                "appln_auth",
                "appln_nr",
                "appln_kind",
                "appln_filing_year",
                "earliest_filing_year",
                "earliest_publn_year",
                "granted",
                "appln_title",
                "appln_title_lg",
                "appln_abstract",
                "appln_abstract_lg",
            ]
        )

    frames: list[pd.DataFrame] = []
    for start in range(0, len(fam_list), chunk_size):
        chunk = fam_list[start : start + chunk_size]
        q = (
            bundle.db.query(
                t201.docdb_family_id,
                t201.appln_id,
                t201.appln_auth,
                t201.appln_nr,
                t201.appln_kind,
                t201.appln_filing_year,
                t201.earliest_filing_year,
                t201.earliest_publn_year,
                t201.granted,
                t202.appln_title,
                t202.appln_title_lg,
                t203.appln_abstract,
                t203.appln_abstract_lg,
            )
            .select_from(t201)
            .outerjoin(t202, t201.appln_id == t202.appln_id)
            .outerjoin(t203, t201.appln_id == t203.appln_id)
            .filter(
                t201.docdb_family_id.in_(chunk),
                t201.appln_id < DUMMY_APPLN_ID_LIMIT,
                t201.ipr_type == "PI",
                t201.earliest_filing_year < 9999,
            )
        )
        frames.append(bundle.client.df(q))

    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def fetch_candidate_pool_abstracts(
    bundle: PatstatBundle,
    cpc_prefixes: Sequence[str],
    *,
    year_min: int,
    year_max: int,
    max_families: int,
) -> pd.DataFrame:
    """Fetch deduplicated English abstracts (1 per ``docdb_family_id``) for Query B."""
    t201 = bundle.TLS201_APPLN
    t202 = bundle.TLS202_APPLN_TITLE
    t203 = bundle.TLS203_APPLN_ABSTR
    t224 = bundle.TLS224_APPLN_CPC

    q = (
        bundle.db.query(
            t201.docdb_family_id,
            t201.appln_id,
            t201.appln_auth,
            t201.earliest_filing_year,
            t202.appln_title,
            t203.appln_abstract,
        )
        .select_from(t201)
        .join(t224, t201.appln_id == t224.appln_id)
        .join(t203, t201.appln_id == t203.appln_id)
        .outerjoin(t202, t201.appln_id == t202.appln_id)
        .filter(
            *base_hygiene_filters(t201, year_min=year_min, year_max=year_max),
            cpc_prefix_condition(t224.cpc_class_symbol, cpc_prefixes),
            t203.appln_abstract_lg == "en",
            t203.appln_abstract.isnot(None),
        )
        .order_by(t201.earliest_filing_year.desc(), t201.docdb_family_id.asc())
        .limit(max_families * 3)
    )
    df = bundle.client.df(q)
    if df.empty:
        return df

    # Prefer EP / WO / US English representatives when deduplicating to 1 row per family
    auth_rank = {"EP": 0, "WO": 1, "US": 2}
    df["_auth_rank"] = df["appln_auth"].map(lambda a: auth_rank.get(str(a), 3))
    df = (
        df.sort_values(by=["docdb_family_id", "_auth_rank", "appln_id"])
        .drop_duplicates(subset=["docdb_family_id"])
        .drop(columns=["_auth_rank"])
        .head(max_families)
        .reset_index(drop=True)
    )
    return df
