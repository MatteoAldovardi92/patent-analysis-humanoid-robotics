"""Shared configuration loading, cohort resolution, figure saving & manifest helpers for Steps 1-5."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Sequence

import pandas as pd

from src.step0.config_loader import (
    DEFAULT_SECTOR_CONFIG,
    DEFAULT_VERIFIED_TAXONOMY,
    PROJECT_ROOT,
    df_to_markdown_table,
    load_sector_config,
    load_yaml,
    write_run_manifest,
)

DEFAULT_PIPELINE_CONFIG = PROJECT_ROOT / "config" / "pipeline_config.yaml"
DEFAULT_GROUPS_MAP = PROJECT_ROOT / "config" / "groups_map.yaml"

STEP0_DIR = PROJECT_ROOT / "step0_sector_delimitation"
STEP1_DIR = PROJECT_ROOT / "step1_macro_landscape"
STEP2_DIR = PROJECT_ROOT / "step2_competitive_landscape"
STEP3_DIR = PROJECT_ROOT / "step3_present_valuation"
STEP4_DIR = PROJECT_ROOT / "step4_future_scoring"
STEP5_DIR = PROJECT_ROOT / "step5_strategic_synthesis"

POLITO_COLORS = {
    "navy": "#0B2545",
    "orange": "#E07A2F",
    "blue": "#2E6F95",
    "teal": "#2A9D8F",
    "grey": "#7F8C8D",
    "light": "#E8EEF2",
    "red": "#C0392B",
}


def load_pipeline_config(path: str | Path = DEFAULT_PIPELINE_CONFIG) -> dict[str, Any]:
    """Load and validate ``config/pipeline_config.yaml``."""
    cfg = load_yaml(path)
    for key in ("project", "step1", "step2", "step3", "step4", "step5"):
        if key not in cfg:
            raise KeyError(f"Missing required top-level section '{key}' in {path}")
    return cfg


def load_groups_map(path: str | Path = DEFAULT_GROUPS_MAP) -> dict[str, str]:
    """Load verified corporate group regex rules from ``config/groups_map.yaml``."""
    p = Path(path)
    if not p.exists():
        return {}
    data = load_yaml(p)
    raw_groups = data.get("groups") or {}
    if not isinstance(raw_groups, dict):
        raise ValueError(f"Expected 'groups' mapping in {p}, got {type(raw_groups).__name__}")
    compiled_out: dict[str, str] = {}
    for canonical, pattern in raw_groups.items():
        pat_str = str(pattern).strip()
        if pat_str:
            re.compile(pat_str, flags=re.IGNORECASE)
            compiled_out[str(canonical).strip()] = pat_str
    return compiled_out


def ensure_step_run_dir(step_dir: Path, run_name: str, env: str | None = None) -> Path:
    """Create and return ``<step_dir>/outputs/<run_name>[/<env_lower>]``."""
    base = step_dir / "outputs" / run_name
    target = base / env.lower() if env else base
    target.mkdir(parents=True, exist_ok=True)
    return target


def resolve_master_cohort_path(
    env: str = "PROD",
    explicit_path: str | Path | None = None,
) -> Path | None:
    """Locate frozen Step 0 master cohort CSV (with fallback to Run 01 v12_families.csv)."""
    if explicit_path:
        p = Path(explicit_path)
        if not p.exists():
            raise FileNotFoundError(f"Explicit master cohort CSV not found: {p}")
        return p

    env_low = env.lower()
    candidates = [
        STEP0_DIR / "outputs" / "frozen" / env_low / "step0_master_families.csv",
        STEP0_DIR / "outputs" / "frozen" / "prod" / "step0_master_families.csv" if env_low == "prod" else None,
        STEP0_DIR / "outputs" / "run_01_query_v12" / env_low / "v12_families.csv",
    ]
    for cand in candidates:
        if cand is not None and cand.is_file():
            return cand
    return None


def load_master_cohort_csv(path: str | Path) -> pd.DataFrame:
    """Read frozen Step 0 master families CSV and standardize ``docdb_family_id`` to int."""
    df = pd.read_csv(path)
    if "docdb_family_id" not in df.columns:
        raise KeyError(f"Master cohort CSV at {path} must contain 'docdb_family_id'")
    df = df.dropna(subset=["docdb_family_id"]).copy()
    df["docdb_family_id"] = df["docdb_family_id"].astype(int)
    return df.drop_duplicates(subset=["docdb_family_id"]).reset_index(drop=True)


def write_step_feedback_packet(
    step_dir: Path,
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
) -> tuple[Path, Path, Path | None]:
    """Write ``run_manifest.json``, ``feedback_packet.md``, and a step-scoped report draft."""
    return write_run_manifest(
        out_dir,
        run_id=run_id,
        script=script,
        env=env,
        parameters=parameters,
        metrics=metrics,
        artifacts=artifacts,
        tables=tables,
        decision_questions=decision_questions,
        report_filename=report_filename,
        reports_dir=step_dir / "reports",
    )


def save_matplotlib_figure(fig: Any, path: Path, dpi: int = 180) -> str:
    """Save a matplotlib figure cleanly and close it, returning path relative to PROJECT_ROOT."""
    import matplotlib.pyplot as plt

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def shade_truncated_window(ax: Any, last_complete_year: int, year_max: int, label: str = "Truncated (18m lag)") -> None:
    """Shade incomplete priority/filing years (> last_complete_year) in light grey (T02 convention)."""
    if year_max > last_complete_year:
        ax.axvspan(
            last_complete_year + 0.5,
            year_max + 0.5,
            color="#D5DBDB",
            alpha=0.45,
            zorder=0,
            label=label,
        )


__all__ = [
    "DEFAULT_GROUPS_MAP",
    "DEFAULT_PIPELINE_CONFIG",
    "DEFAULT_SECTOR_CONFIG",
    "DEFAULT_VERIFIED_TAXONOMY",
    "POLITO_COLORS",
    "PROJECT_ROOT",
    "STEP0_DIR",
    "STEP1_DIR",
    "STEP2_DIR",
    "STEP3_DIR",
    "STEP4_DIR",
    "STEP5_DIR",
    "df_to_markdown_table",
    "ensure_step_run_dir",
    "load_groups_map",
    "load_master_cohort_csv",
    "load_pipeline_config",
    "load_sector_config",
    "load_yaml",
    "resolve_master_cohort_path",
    "save_matplotlib_figure",
    "shade_truncated_window",
    "write_step_feedback_packet",
]
