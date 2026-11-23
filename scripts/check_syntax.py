"""Deterministic repository syntax and hygiene verification script.

Checks Python compilation, YAML parsing, JSON/notebook parsing, and bans
Unicode box-drawing characters in authored Markdown files while skipping
quarantined archive/trashcan folders unless ``--include-archives`` is set.
"""

from __future__ import annotations

import argparse
import json
import os
import py_compile
import sys
from pathlib import Path
from typing import Iterable

import yaml

BOX_CHARS = frozenset("┌┐└┘│─►├┤┬┴┼╔╗╚╝║═")
DEFAULT_SKIP_DIRS = frozenset(
    {
        ".git",
        "__pycache__",
        ".pytest_cache",
        ".ipynb_checkpoints",
        "venv",
        ".venv",
        "archive_past_attempts",
        "past_attempts",
        "Unusable_Archive_files",
        "_markdown",
        "lecture_qmds",
        "lecture_pdfs",
        "exercises",
        "README_files",
    }
)


def iter_project_files(root: Path, include_archives: bool = False) -> Iterable[Path]:
    """Yield files under ``root``, pruning virtualenv, git, and archive directories."""
    skip = set(DEFAULT_SKIP_DIRS)
    if include_archives:
        skip -= {"archive_past_attempts", "past_attempts", "Unusable_Archive_files"}

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in skip)
        for name in sorted(filenames):
            if not name.startswith("."):
                yield Path(dirpath) / name


def check_file(path: Path, root: Path, check_md_ascii: bool = False) -> str | None:
    """Validate syntax for ``.py``, ``.yaml/.yml``, ``.json/.ipynb``, and optionally ``.md``."""
    rel = path.relative_to(root)
    suffix = path.suffix.lower()

    try:
        if suffix == ".py":
            py_compile.compile(str(path), doraise=True)
        elif suffix in {".yaml", ".yml"}:
            with path.open("r", encoding="utf-8") as handle:
                yaml.safe_load(handle)
        elif suffix in {".json", ".ipynb"}:
            with path.open("r", encoding="utf-8") as handle:
                json.load(handle)
        elif suffix == ".md" and check_md_ascii:
            with path.open("r", encoding="utf-8") as handle:
                for lineno, line in enumerate(handle, start=1):
                    bad = [ch for ch in line if ch in BOX_CHARS]
                    if bad:
                        return f"{rel}:{lineno}: disallowed box-drawing character(s) {bad!r}"
    except Exception as exc:  # noqa: BLE001
        return f"{rel}: {type(exc).__name__}: {exc}"
    return None


def main() -> int:
    """Run syntax checks across workspace files and return shell exit status."""
    parser = argparse.ArgumentParser(description="Verify Python, YAML, and JSON/ipynb syntax.")
    parser.add_argument("--root", default=".", help="Workspace root directory (default: current dir).")
    parser.add_argument("--include-archives", action="store_true", help="Also scan deprecated archive folders.")
    parser.add_argument("--check-md-ascii", action="store_true", help="Fail on box-drawing chars in any Markdown file.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    target_suffixes = {".py", ".yaml", ".yml", ".json", ".ipynb"}
    if args.check_md_ascii:
        target_suffixes.add(".md")
    checked = 0
    errors: list[str] = []

    for path in iter_project_files(root, include_archives=args.include_archives):
        if path.suffix.lower() not in target_suffixes:
            continue
        checked += 1
        err = check_file(path, root, check_md_ascii=args.check_md_ascii)
        if err:
            errors.append(err)

    print(f"Syntax check complete: files_checked={checked}, errors={len(errors)}")
    for err in errors:
        print(f"  ERROR: {err}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
