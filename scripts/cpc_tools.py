"""Deterministic parser and CLI auditor for official CPCTitleListYYYYMM.zip schemes.

Maintains an integer-depth ancestor register so hierarchical subgroup titles never
lose their parent context or rely on LLM memory.
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CPC_ZIP = "/tmp/CPCTitleList202608.zip"


def normalize_cpc(symbol: str) -> str:
    """Strip internal spaces and trailing SQL wildcards from a CPC code."""
    return symbol.replace(" ", "").rstrip("%").strip()


def load_cpc_dictionary(zip_path: str | Path) -> dict[str, tuple[int | str, str, str]]:
    """Parse ``CPCTitleListYYYYMM.zip`` -> ``{symbol: (level, leaf_title, full_lineage)}``."""
    zp = Path(zip_path)
    if not zp.exists():
        raise FileNotFoundError(
            f"CPC zip not found at '{zp}'. Download CPCTitleListYYYYMM.zip from "
            "https://www.cooperativepatentclassification.org/cpcSchemeAndDefinitions/bulk"
        )

    cpc: dict[str, tuple[int | str, str, str]] = {}
    with zipfile.ZipFile(zp) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith(".txt"):
                continue
            slots: dict[int, str] = {}
            with archive.open(name) as handle:
                for raw in handle:
                    parts = raw.decode("utf-8").rstrip("\r\n").split("\t")
                    if len(parts) < 3:
                        continue
                    sym = parts[0].strip()
                    lvl_raw = parts[1].strip()
                    title = "\t".join(parts[2:]).strip()
                    if lvl_raw == "":
                        slots.clear()
                        cpc[sym] = ("", title, title)
                    else:
                        lvl = int(lvl_raw)
                        for k in [k for k in slots if k >= lvl]:
                            del slots[k]
                        slots[lvl] = title
                        chain = " > ".join(slots[k] for k in sorted(slots))
                        cpc[sym] = (lvl, title, chain)
    return cpc


def cmd_lookup(cpc: dict[str, tuple[int | str, str, str]], codes: list[str]) -> int:
    """Print live official level, leaf title, and lineage for requested CPC symbols."""
    missing = 0
    for code in codes:
        norm = normalize_cpc(code)
        entry = cpc.get(norm)
        if not entry:
            missing += 1
            print(f"{code} ({norm}): MISSING IN CPC DICTIONARY")
        else:
            lvl, title, chain = entry
            print(f"{code} ({norm}) | L{lvl} | title: {title}\n  lineage: {chain}")
    return 1 if missing else 0


def cmd_search(cpc: dict[str, tuple[int | str, str, str]], queries: list[str], limit: int) -> int:
    """Search official CPC titles and full ancestor paths for lowercase substrings."""
    for query in queries:
        q = query.lower()
        hits = [(sym, entry) for sym, entry in cpc.items() if q in entry[2].lower()]
        print(f"Query {query!r}: {len(hits)} hit(s)")
        for sym, (lvl, title, _) in hits[:limit]:
            print(f"  {sym} (L{lvl}): {title}")
    return 0


def _check_entry(
    cpc: dict[str, tuple[int | str, str, str]],
    symbol: str,
    yaml_level: Any,
    yaml_desc: str,
) -> tuple[bool, bool, bool]:
    """Return ``(is_missing, level_mismatch, desc_drift)`` for a single YAML entry."""
    entry = cpc.get(normalize_cpc(symbol))
    if not entry:
        print(f"  MISSING CODE: {symbol}")
        return True, False, False
    live_lvl, live_title, _ = entry
    lvl_bad = yaml_level is not None and yaml_level != live_lvl
    desc_bad = bool(yaml_desc) and yaml_desc.strip() != live_title.strip()
    if lvl_bad or desc_bad:
        print(f"  DRIFT {symbol}: yaml(L{yaml_level})={yaml_desc!r} | live(L{live_lvl})={live_title!r}")
    return False, lvl_bad, desc_bad


def cmd_audit_yaml(cpc: dict[str, tuple[int | str, str, str]], yaml_path: Path, strict: bool) -> int:
    """Audit a taxonomy or sector YAML file against official CPC definitions."""
    with yaml_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)

    missing = lvl_bad = desc_bad = total = 0
    if isinstance(data, dict) and "groups" in data:
        for grp, gdata in data["groups"].items():
            total += 1
            m, l, d = _check_entry(cpc, grp, gdata.get("level", 0), gdata.get("official_title", ""))
            missing, lvl_bad, desc_bad = missing + m, lvl_bad + l, desc_bad + d
            for sub in gdata.get("subgroups_level_2", []):
                total += 1
                m, l, d = _check_entry(cpc, sub["symbol"], sub.get("level"), sub.get("description", ""))
                missing, lvl_bad, desc_bad = missing + m, lvl_bad + l, desc_bad + d
    elif isinstance(data, dict) and "cpc_codes" in data:
        for pat in data["cpc_codes"]:
            total += 1
            m, _, _ = _check_entry(cpc, pat, None, "")
            missing += m
    else:
        print(f"Unsupported YAML structure in {yaml_path}", file=sys.stderr)
        return 2

    print(
        f"CPC YAML audit ({yaml_path}): total={total}, missing={missing}, "
        f"level_mismatches={lvl_bad}, description_drifts={desc_bad}"
    )
    if missing or (strict and (lvl_bad or desc_bad)):
        return 1
    return 0


def main() -> int:
    """Parse CLI arguments and dispatch CPC lookup, search, or YAML audit."""
    parser = argparse.ArgumentParser(description="Live CPCTitleListYYYYMM.zip lookup, search, and audit.")
    parser.add_argument("--zip", default=DEFAULT_CPC_ZIP, help="Path to CPCTitleListYYYYMM.zip.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_lookup = sub.add_parser("lookup", help="Inspect exact CPC symbols.")
    p_lookup.add_argument("--codes", nargs="+", required=True)

    p_search = sub.add_parser("search", help="Search official CPC titles.")
    p_search.add_argument("--query", nargs="+", required=True)
    p_search.add_argument("--limit", type=int, default=20)

    p_audit = sub.add_parser("audit-yaml", help="Audit a taxonomy or sector YAML file.")
    p_audit.add_argument("--yaml", required=True)
    p_audit.add_argument("--strict", action="store_true", help="Exit non-zero on level or description drift.")

    args = parser.parse_args()
    try:
        cpc = load_cpc_dictionary(args.zip)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.command == "lookup":
        return cmd_lookup(cpc, args.codes)
    if args.command == "search":
        return cmd_search(cpc, args.query, args.limit)
    return cmd_audit_yaml(cpc, Path(args.yaml), args.strict)


if __name__ == "__main__":
    raise SystemExit(main())
