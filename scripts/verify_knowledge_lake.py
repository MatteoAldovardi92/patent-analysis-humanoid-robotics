"""Verify Knowledge Lake links, formatting hygiene, INDEX.yaml paths, and greenfield rules."""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

import yaml

BOX_CHARS = frozenset("┌┐└┘│─►├┤┬┴┼╔╗╚╝║═")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#\s]+)")
STALE_STEP_TERMS = ("03_unsupervised", "04_sieve", "lens-export", "MatteoAld")
AUTHORED_SUBDIRS = (
    "00_project_context",
    "02_tutorial_digests",
    "03_step_guides",
    "04_theory",
    "05_references",
    "06_playbooks",
    "07_project_progress",
)


def collect_authored_markdown(root: Path, kl_dir: Path) -> list[Path]:
    """Collect authored Markdown files in root GEMINI/AGENTS and Knowledge Lake lanes."""
    candidates = [
        kl_dir / "README.md",
        kl_dir / "AGENTS.md",
        root / "GEMINI.md",
        root / "AGENTS.md",
        root / "exploration" / "GEMINI.md",
    ]
    md_files = [p for p in candidates if p.exists()]
    for sub in AUTHORED_SUBDIRS:
        sub_dir = kl_dir / sub
        if sub_dir.is_dir():
            md_files.extend(sorted(sub_dir.glob("*.md")))
    return md_files


def collect_index_paths(idx_data: dict) -> list[str]:
    """Extract all relative Knowledge Lake paths declared inside INDEX.yaml."""
    paths: list[str] = []
    for p in idx_data.get("metadata", {}).get("entry_points", {}).values():
        paths.append(p)
    for task in idx_data.get("task_routing", []):
        paths.extend(task.get("primary_files", []))
    for section in idx_data.get("sections", {}).values():
        if "index" in section:
            paths.append(section["index"])
        for bucket in ("files", "digests", "supporting"):
            for item in section.get(bucket, []):
                if isinstance(item, str):
                    paths.append(item)
                elif isinstance(item, dict):
                    for key in ("path", "notebook", "markdown", "digest", "dataset"):
                        if key in item:
                            paths.append(item[key])
    return paths


def main() -> int:
    """Validate relative links, box-drawing rules, INDEX.yaml entries, and Step Guides."""
    parser = argparse.ArgumentParser(description="Verify Knowledge Lake integrity.")
    parser.add_argument("--root", default=".", help="Workspace root directory.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    kl_dir = root / "knowledge_lake_matteo_aldovardi"
    md_files = collect_authored_markdown(root, kl_dir)

    broken_links: list[str] = []
    ascii_hits: list[str] = []
    stale_hits: list[str] = []

    for md_path in md_files:
        rel = md_path.relative_to(root)
        in_step_guides = md_path.parent.name == "03_step_guides"
        with md_path.open("r", encoding="utf-8") as handle:
            for lineno, line in enumerate(handle, start=1):
                if any(ch in BOX_CHARS for ch in line):
                    ascii_hits.append(f"{rel}:{lineno}")
                if in_step_guides and any(term in line for term in STALE_STEP_TERMS):
                    stale_hits.append(f"{rel}:{lineno}: {line.strip()}")
                for match in LINK_RE.finditer(line):
                    target = match.group(1)
                    if target.startswith(("http://", "https://", "mailto:", "file://")):
                        continue
                    resolved = Path(os.path.normpath(md_path.parent / target))
                    if not resolved.exists():
                        broken_links.append(f"{rel}:{lineno} -> {target}")

    with (kl_dir / "INDEX.yaml").open("r", encoding="utf-8") as handle:
        idx_data = yaml.safe_load(handle)
    missing_idx = [p for p in collect_index_paths(idx_data) if not (kl_dir / p).exists()]

    print(
        f"Knowledge Lake check: md_files={len(md_files)}, "
        f"broken_links={len(broken_links)}, ascii_hits={len(ascii_hits)}, "
        f"missing_index_paths={len(missing_idx)}, stale_step_hits={len(stale_hits)}"
    )
    for bucket in (broken_links, ascii_hits, missing_idx, stale_hits):
        for item in bucket:
            print(f"  ISSUE: {item}", file=sys.stderr)

    return 1 if any((broken_links, ascii_hits, missing_idx, stale_hits)) else 0


if __name__ == "__main__":
    raise SystemExit(main())
