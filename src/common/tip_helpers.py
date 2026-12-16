"""EPO TIP (`PatstatClient` & `EPABClient`) lazy connectors, chunked SQL helpers, and XML/claim parsers."""

from __future__ import annotations

import ast
import html
import json
import re
from pathlib import Path
from typing import Any, Callable, Iterable

import pandas as pd

from src.common.io_helpers import load_master_cohort_csv, resolve_master_cohort_path
from src.step0.config_loader import get_active_keywords, get_class_prefixes, get_expansion_blocks
from src.step0.patstat_queries import build_v12_family_table, connect_patstat


def sa_primitives():
    """Lazy import of SQLAlchemy query expressions."""
    from sqlalchemy import and_, case, distinct, func, literal, or_
    from sqlalchemy.orm import aliased

    return and_, case, distinct, func, literal, or_, aliased


def patstat_models() -> dict[str, Any]:
    """Lazy import of all PATSTAT ORM models used across Steps 0-3."""
    from epo.tipdata.patstat.database.models import (
        TLS201_APPLN,
        TLS202_APPLN_TITLE,
        TLS203_APPLN_ABSTR,
        TLS206_PERSON,
        TLS207_PERS_APPLN,
        TLS209_APPLN_IPC,
        TLS211_PAT_PUBLN,
        TLS212_CITATION,
        TLS214_NPL_PUBLN,
        TLS215_CITN_CATEG,
        TLS224_APPLN_CPC,
        TLS228_DOCDB_FAM_CITN,
        TLS230_APPLN_TECHN_FIELD,
        TLS231_INPADOC_LEGAL_EVENT,
        TLS801_COUNTRY,
        TLS901_TECHN_FIELD_IPC,
    )

    return {
        "TLS201_APPLN": TLS201_APPLN,
        "TLS202_APPLN_TITLE": TLS202_APPLN_TITLE,
        "TLS203_APPLN_ABSTR": TLS203_APPLN_ABSTR,
        "TLS206_PERSON": TLS206_PERSON,
        "TLS207_PERS_APPLN": TLS207_PERS_APPLN,
        "TLS209_APPLN_IPC": TLS209_APPLN_IPC,
        "TLS211_PAT_PUBLN": TLS211_PAT_PUBLN,
        "TLS212_CITATION": TLS212_CITATION,
        "TLS214_NPL_PUBLN": TLS214_NPL_PUBLN,
        "TLS215_CITN_CATEG": TLS215_CITN_CATEG,
        "TLS224_APPLN_CPC": TLS224_APPLN_CPC,
        "TLS228_DOCDB_FAM_CITN": TLS228_DOCDB_FAM_CITN,
        "TLS230_APPLN_TECHN_FIELD": TLS230_APPLN_TECHN_FIELD,
        "TLS231_INPADOC_LEGAL_EVENT": TLS231_INPADOC_LEGAL_EVENT,
        "TLS801_COUNTRY": TLS801_COUNTRY,
        "TLS901_TECHN_FIELD_IPC": TLS901_TECHN_FIELD_IPC,
    }


def query_in_chunks(
    patstat: Any,
    ids: Iterable[int | str],
    build_query_fn: Callable[[list[Any]], Any],
    chunk_size: int = 2500,
) -> pd.DataFrame:
    """Execute a parameterized ``.in_(chunk)`` SQLAlchemy query in memory- and SQL-safe batches."""
    unique_ids = list(dict.fromkeys(ids))
    if not unique_ids:
        return pd.DataFrame()
    frames: list[pd.DataFrame] = []
    for start in range(0, len(unique_ids), chunk_size):
        chunk = unique_ids[start : start + chunk_size]
        df_chunk = patstat.df(build_query_fn(chunk))
        if df_chunk is not None and not df_chunk.empty:
            frames.append(df_chunk)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def resolve_sector_cohort(
    patstat: Any,
    db: Any,
    sector_cfg: dict[str, Any],
    *,
    env: str = "PROD",
    master_csv: str | Path | None = None,
    recompute_if_missing: bool = True,
) -> tuple[pd.DataFrame, str]:
    """Return ``(master_families_df, cohort_source_label)`` for downstream Steps 1-3.

    Prefers the frozen Step 0 master cohort CSV (`step0_master_families.csv`). If absent
    (e.g., on `ENV=TEST` before freezing), rebuilds Query v1.2 directly from `config/sector.yaml`.
    """
    resolved = resolve_master_cohort_path(env=env, explicit_path=master_csv)
    if resolved is not None:
        df = load_master_cohort_csv(resolved)
        return df, str(resolved)

    if not recompute_if_missing:
        raise FileNotFoundError(
            f"Frozen Step 0 cohort not found for env={env}. Run `make step0-run04-freeze ENV={env}` first."
        )

    prefixes = get_class_prefixes(sector_cfg)
    keywords = get_active_keywords(sector_cfg)
    expansion_blocks = get_expansion_blocks(sector_cfg)
    years = sector_cfg["years"]
    strict_pi = bool(sector_cfg.get("strict_pi", True))
    qver = str(sector_cfg.get("query_version", "v1.2")).replace(".", "")
    families_df, _ = build_v12_family_table(
        patstat,
        db,
        prefixes=prefixes,
        keywords=keywords,
        year_min=int(years["min"]),
        year_max=int(years["max"]),
        truncated_from=int(years["truncated_from"]),
        strict_pi=strict_pi,
        expansion_blocks=expansion_blocks,
    )
    return families_df, f"live_query_{qver}_{env.lower()}"


def connect_epab(env: str = "PROD") -> Any:
    """Instantiate EPO TIP ``EPABClient(env=...)`` lazily."""
    from epo.tipdata.epab import EPABClient

    return EPABClient(env=env.upper())


def strip_tags(text: Any) -> str:
    """Remove XML tags, unescape HTML entities, and collapse whitespace (T20 [cell 20])."""
    if text is None or (isinstance(text, float) and pd.isna(text)):
        return ""
    unescaped = html.unescape(re.sub(r"<[^>]+>", " ", str(text)))
    return re.sub(r"\s+", " ", unescaped).strip()


def text_in(value: Any, language: str = "EN") -> str:
    """Extract text in target language from EPAB list, ``{language, text}`` dict, or ``{en, de, fr}`` dict.

    Follows official Tutorial 20 (`20_ep_fulltext_epab.ipynb [cell 20]`).
    """
    lang_up = language.upper()
    lang_low = language.lower()
    if isinstance(value, list):
        parts = [v for v in value if isinstance(v, dict) and str(v.get("language", lang_up)).upper() == lang_up]
        chosen = parts or value
        return " ".join(filter(None, (text_in(v, language=lang_up) for v in chosen))).strip()
    if isinstance(value, dict):
        if "text" in value:
            rec_lang = str(value.get("language", lang_up)).upper()
            if rec_lang != lang_up:
                return ""
            return strip_tags(value.get("text", ""))
        key = lang_low if lang_low in value else next(iter(value), None)
        return text_in(value[key], language=lang_up) if key else ""
    return strip_tags(value) if value else ""


_CLAIM_SPLIT_RE = re.compile(r"(?:^|\s)(\d{1,3})\s*\.\s+(?=[A-Z])")


def _coerce_raw_claims(raw_claims: Any) -> Any:
    """Deserialize JSON or Python-literal claim payloads (and numpy arrays) loaded from CSV caches."""
    if raw_claims is None:
        return ""
    if hasattr(raw_claims, "tolist") and not isinstance(raw_claims, (str, bytes)):
        return raw_claims.tolist()
    if isinstance(raw_claims, float) and pd.isna(raw_claims):
        return ""
    if isinstance(raw_claims, str):
        s = raw_claims.strip()
        if not s or s.lower() == "nan":
            return ""
        if s.startswith(("[", "{")) and s.endswith(("]", "}")):
            for parser in (json.loads, ast.literal_eval):
                try:
                    parsed = parser(s)
                    if isinstance(parsed, (list, dict)):
                        return parsed
                except (ValueError, SyntaxError, TypeError):
                    continue
        return s
    return raw_claims


def parse_claims_structure(raw_claims: Any, language: str = "EN") -> dict[str, Any]:
    """Extract English claims text, claim count, and Independent Claim 1 text & word count.

    Handles both XML-tagged `<claim num="0001">...</claim>` blocks from EPAB (including JSON or
    Python-literal serialized `epab_claims_raw` read back from CSV) and plain numbered text.
    When neither `<claim>` tags nor sequential numbered claim boundaries (`1. ... 2. ...`) can be
    reliably identified in flattened text, returns `claim_1_words=None` and `n_claims=None` rather
    than miscounting the entire claims section as Claim 1.
    Under the All-Elements Rule (Lecture 22), shorter Independent Claim 1 word count = broader scope.
    """
    raw_claims = _coerce_raw_claims(raw_claims)
    raw_en_xml = ""
    if isinstance(raw_claims, list):
        en_blocks = [
            str(item.get("text", ""))
            for item in raw_claims
            if isinstance(item, dict) and str(item.get("language", "")).upper() == language.upper()
        ]
        raw_en_xml = " ".join(en_blocks)
    elif isinstance(raw_claims, dict):
        if str(raw_claims.get("language", language)).upper() == language.upper():
            raw_en_xml = str(raw_claims.get("text", ""))
    elif isinstance(raw_claims, str):
        raw_en_xml = raw_claims

    if not raw_en_xml.strip():
        return {"full_claims_text": "", "n_claims": 0, "claim_1_text": "", "claim_1_words": None}

    xml_claims = re.findall(r"<claim\b[^>]*>(.*?)</claim>", raw_en_xml, flags=re.IGNORECASE | re.DOTALL)
    if xml_claims:
        cleaned_claims = [strip_tags(c) for c in xml_claims if strip_tags(c)]
    else:
        flat = strip_tags(raw_en_xml)
        if not flat:
            return {"full_claims_text": "", "n_claims": 0, "claim_1_text": "", "claim_1_words": None}

        padded = " " + flat
        matches = list(_CLAIM_SPLIT_RE.finditer(padded))
        # Build a verified sequential chain starting at claim 1 -> 2 -> ...
        seq_matches: list[re.Match[str]] = []
        expected = 1
        for m in matches:
            num = int(m.group(1))
            if num == expected:
                seq_matches.append(m)
                expected += 1

        if len(seq_matches) >= 2:
            cleaned_claims = []
            for idx, m in enumerate(seq_matches):
                start = m.end()
                end = seq_matches[idx + 1].start() if idx + 1 < len(seq_matches) else len(padded)
                seg = padded[start:end].strip()
                if seg:
                    cleaned_claims.append(seg)
        else:
            # Boundary uncertain: keep full_claims_text for readability, but do not guess Claim 1.
            return {
                "full_claims_text": flat,
                "n_claims": None,
                "claim_1_text": "",
                "claim_1_words": None,
            }

    if not cleaned_claims:
        return {"full_claims_text": "", "n_claims": 0, "claim_1_text": "", "claim_1_words": None}

    claim_1 = re.sub(r"^\s*1\s*\.\s*", "", cleaned_claims[0]).strip()
    words_1 = re.findall(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", claim_1)
    return {
        "full_claims_text": " ".join(cleaned_claims),
        "n_claims": len(cleaned_claims),
        "claim_1_text": claim_1,
        "claim_1_words": len(words_1) if words_1 else None,
    }


__all__ = [
    "connect_epab",
    "connect_patstat",
    "parse_claims_structure",
    "patstat_models",
    "query_in_chunks",
    "resolve_sector_cohort",
    "sa_primitives",
    "strip_tags",
    "text_in",
]
