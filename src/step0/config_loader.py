"""Configuration loading, run-directory resolution, manifest & feedback-report helpers for Step 0."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_SECTOR_CONFIG = PROJECT_ROOT / "config" / "sector_config.yaml"
DEFAULT_VERIFIED_TAXONOMY = PROJECT_ROOT / "config" / "cpc_taxonomy_verified.yaml"
DEFAULT_FOCAL_PATENTS = PROJECT_ROOT / "config" / "focal_patents.yaml"
STEP0_DIR = PROJECT_ROOT / "step0_sector_delimitation"
DEFAULT_STEP0_OUTPUT_DIR = STEP0_DIR / "outputs"
DEFAULT_STEP0_REPORTS_DIR = STEP0_DIR / "reports"


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a UTF-8 YAML mapping from ``path``."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Required config file not found: {p}")
    with p.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected YAML mapping at {p}, got {type(data).__name__}")
    return data


def load_sector_config(path: str | Path = DEFAULT_SECTOR_CONFIG) -> dict[str, Any]:
    """Load and lightly validate ``config/sector_config.yaml``."""
    cfg = load_yaml(path)
    for key in ("time_window", "cpc_candidates", "lexical_anchors", "query_b", "audit"):
        if key not in cfg:
            raise KeyError(f"Missing required top-level key '{key}' in {path}")
    return cfg


def load_verified_taxonomy(path: str | Path = DEFAULT_VERIFIED_TAXONOMY) -> dict[str, Any]:
    """Load ``config/cpc_taxonomy_verified.yaml`` produced by Run 00."""
    data = load_yaml(path)
    if "groups" not in data:
        raise KeyError(
            f"Verified taxonomy at {path} must contain a top-level 'groups' key. "
            "Run step0_sector_delimitation/scripts/run_00_build_cpc_taxonomy.py first."
        )
    return data


def load_focal_patents(path: str | Path = DEFAULT_FOCAL_PATENTS) -> list[int]:
    """Return list of curated gold-standard ``docdb_family_id`` integers (may be empty)."""
    p = Path(path)
    if not p.exists():
        return []
    data = load_yaml(p)
    entries = data.get("focal_patents") or []
    ids: list[int] = []
    for item in entries:
        if isinstance(item, int):
            ids.append(item)
        elif isinstance(item, dict) and "docdb_family_id" in item:
            ids.append(int(item["docdb_family_id"]))
    return sorted(set(ids))


def extract_candidate_entries(cfg: dict[str, Any]) -> list[dict[str, str]]:
    """Flatten ``cpc_candidates`` sections into a uniform list with ``tier`` tag."""
    cpc_cfg = cfg["cpc_candidates"]
    rows: list[dict[str, str]] = []
    for tier_key in ("tier1_unconditional", "tier2_with_keywords", "boundary_audit"):
        for item in cpc_cfg.get(tier_key) or []:
            rows.append(
                {
                    "tier": tier_key,
                    "symbol": str(item["symbol"]).replace(" ", "").rstrip("%"),
                    "main_group": str(item["main_group"]).replace(" ", "").rstrip("%"),
                    "pillar": str(item.get("pillar", "")),
                    "note": str(item.get("note", "")),
                }
            )
    return rows


def ensure_run_dir(
    run_name: str,
    env: str | None = None,
    base_dir: Path = DEFAULT_STEP0_OUTPUT_DIR,
) -> Path:
    """Create and return the output directory for a Step 0 run."""
    target = base_dir / run_name / env.lower() if env else base_dir / run_name
    target.mkdir(parents=True, exist_ok=True)
    return target


def df_to_markdown_table(df: pd.DataFrame, max_rows: int = 30, max_col_width: int = 90) -> str:
    """Render a DataFrame as a clean GitHub-flavored Markdown table without extra dependencies."""
    if df.empty:
        return "_No rows returned._"
    sub = df.head(max_rows).copy()
    cols = [str(c) for c in sub.columns]
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(":---" for _ in cols) + " |"
    lines = [header, sep]
    for _, row in sub.iterrows():
        cells: list[str] = []
        for col in sub.columns:
            val = row[col]
            txt = "" if pd.isna(val) else str(val).replace("\n", " ").replace("|", "\\|").strip()
            if len(txt) > max_col_width:
                txt = txt[: max_col_width - 3].rstrip() + "..."
            cells.append(txt)
        lines.append("| " + " | ".join(cells) + " |")
    if len(df) > max_rows:
        lines.append(f"\n_Showing first {max_rows} of {len(df):,} rows (see CSV for full table)._")
    return "\n".join(lines)


def write_run_manifest(
    out_dir: Path,
    *,
    run_id: str,
    script: str,
    env: str,
    parameters: dict[str, Any],
    metrics: dict[str, Any],
    artifacts: list[str],
    tables: Sequence[tuple[str, pd.DataFrame, int]] = (),
    decision_questions: Sequence[str] = (),
    report_filename: str | None = None,
    reports_dir: Path = DEFAULT_STEP0_REPORTS_DIR,
) -> tuple[Path, Path, Path | None]:
    """Persist ``run_manifest.json``, ``feedback_packet.md``, and a non-destructive report draft."""
    now = datetime.now(timezone.utc)
    manifest = {
        "run_id": run_id,
        "timestamp_utc": now.isoformat(),
        "script": script,
        "env": env,
        "parameters": parameters,
        "metrics": metrics,
        "artifacts": artifacts,
    }
    manifest_path = out_dir / "run_manifest.json"
    with manifest_path.open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, sort_keys=True)

    date_str = now.strftime("%Y-%m-%d")

    # Build rich Markdown feedback packet for collaborative post-run review
    packet_lines = [
        f"# Feedback Packet — `{run_id}`",
        "",
        f"- **Date (UTC):** `{now.strftime('%Y-%m-%d %H:%M UTC')}`",
        f"- **Environment:** `{env}`",
        f"- **Script:** `{script}`",
        "",
        "## 1. Parameters & Observed Metrics",
        "",
        "| Key | Value |",
        "| :--- | :--- |",
    ]
    for k, v in sorted(parameters.items()):
        packet_lines.append(f"| `param.{k}` | `{v}` |")
    for k, v in sorted(metrics.items()):
        packet_lines.append(f"| `metric.{k}` | `{v}` |")

    packet_lines.extend(["", "## 2. Generated Artifacts", ""])
    for art in artifacts:
        packet_lines.append(f"- `{art}`")

    if tables:
        packet_lines.extend(["", "## 3. Empirical Tables & Samples for Review", ""])
        for title, df, max_r in tables:
            packet_lines.extend([f"### {title}", "", df_to_markdown_table(df, max_rows=max_r), ""])

    if decision_questions:
        packet_lines.extend(["## 4. Decision Checklist Before Next Run", ""])
        for q in decision_questions:
            packet_lines.append(f"- [ ] {q}")
        packet_lines.append("")

    packet_path = out_dir / "feedback_packet.md"
    packet_path.write_text("\n".join(packet_lines), encoding="utf-8")

    # Create a report draft in step0_sector_delimitation/reports/ without overwriting finalized reports
    report_path: Path | None = None
    if report_filename:
        reports_dir.mkdir(parents=True, exist_ok=True)
        report_path = reports_dir / report_filename
        if not report_path.exists():
            report_draft = "\n".join(
                [
                    f"# Decision Report — `{run_id}` (`{date_str}`)",
                    "",
                    f"> **Feedback Packet Source:** `{packet_path.relative_to(PROJECT_ROOT)}`",
                    "",
                    "## 1. Run Summary & Observed Metrics",
                    "",
                    f"- **Environment:** `{env}`",
                    f"- **Script:** `{script}`",
                    f"- **Key Parameters:** `{json.dumps(parameters, sort_keys=True)}`",
                    f"- **Observed Metrics:** `{json.dumps(metrics, sort_keys=True)}`",
                    "",
                    "## 2. Collaborative Review & Empirical Findings",
                    "",
                    "- **Signal Quality & Precision:** _Pending post-run review._",
                    "- **Boundary / Anomaly Diagnostics:** _Pending post-run review._",
                    "",
                    "## 3. Decisions Locked for Next Run",
                    "",
                    "- **Config / Parameter Updates:** _Pending post-run decision._",
                    "- **Rationale:** _Pending post-run decision._",
                    "- **Next Run Gate:** `[ ] Approved to launch next run`",
                    "",
                ]
            )
            report_path.write_text(report_draft, encoding="utf-8")

    print("\n--- Suggested RUN_LOG.md Entry ---")
    print(f"### `[{date_str}]` · `{run_id}` — {script}")
    print(f"- **Environment:** `{env}`")
    print(f"- **Script:** `{script}`")
    print(f"- **Key Parameters:** `{json.dumps(parameters, sort_keys=True)}`")
    print(f"- **Observed Counts / Metrics:** `{json.dumps(metrics, sort_keys=True)}`")
    print(f"- **Feedback Packet:** `{packet_path.relative_to(PROJECT_ROOT)}`")
    if report_path:
        print(f"- **Decision Report:** `{report_path.relative_to(PROJECT_ROOT)}`")
    print("----------------------------------\n")
    return manifest_path, packet_path, report_path
