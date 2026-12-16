#!/usr/bin/env python3
"""Interactive Patent Labelling Widget (Local Browser GUI + Jupyter ipywidgets).

Built specifically for the Step 0 100-family blind validation split:
  - P1 (CSV rows 2-21,   index 0..19)  : Daniele -> label_1, Matteo -> label_2
  - P2 (CSV rows 22-41,  index 20..39) : Matteo  -> label_1, Daniele -> label_2
  - P3 (CSV rows 42-61,  index 40..59) : Derin   -> label_1, Shabab -> label_2
  - P4 (CSV rows 62-81,  index 60..79) : Shabab  -> label_1, Yas    -> label_2
  - P5 (CSV rows 82-101, index 80..99) : Yas     -> label_1, Derin  -> label_2

Features:
  - Enforces exact allowed labels from config/sector.yaml: "core", "borderline", "no"
    (prevents the "negative" typo that breaks 01_step0_dataset.ipynb).
  - Restricts edits ONLY to the selected annotator's assigned column on each row so
    you can never overwrite a teammate's independent label.
  - Auto-saves every click/keystroke immediately to a safe working CSV copy.
  - Keyboard shortcuts in browser mode: 1=core, 2=borderline, 3=no, 0=clear,
    Left/Right=prev/next, U=next unlabelled, N=focus notes.
  - Safe merge helper (--merge-into) to combine your completed labels back into a
    shared team CSV without touching any other person's cells.

Usage:
  python3 label_patents.py --annotator Matteo
  python3 label_patents.py --annotator Matteo --input /path/to/validation_sample_to_label.csv
  python3 label_patents.py --merge-source outputs/step0/validation_sample_matteo.csv \
      --merge-into /path/to/team_master.csv --annotator Matteo
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import re
import threading
import webbrowser
from typing import Any, Iterable

import pandas as pd

VALID_LABELS: tuple[str, ...] = ("core", "borderline", "no")


# ---------------------------------------------------------------------------
# Post-Labelling Validation Metrics (Wilson 95% CI, Cohen's kappa, Precision)
# ---------------------------------------------------------------------------

def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score confidence interval for a binomial proportion k / n."""
    if n <= 0:
        return float("nan"), float("nan")
    p = k / n
    denom = 1.0 + (z**2) / n
    centre = (p + (z**2) / (2.0 * n)) / denom
    half = z * math.sqrt(p * (1.0 - p) / n + (z**2) / (4.0 * n**2)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def _norm_labels(series: pd.Series) -> pd.Series:
    return series.fillna("").astype(str).str.strip().str.lower()


def cohens_kappa(
    labels_1: Iterable[Any],
    labels_2: Iterable[Any],
    valid_labels: tuple[str, ...] = VALID_LABELS,
) -> dict[str, float | int]:
    """Compute observed agreement and Cohen's kappa on doubly-labelled rows."""
    s1 = _norm_labels(pd.Series(list(labels_1)))
    s2 = _norm_labels(pd.Series(list(labels_2)))
    valid = set(valid_labels)
    mask = s1.isin(valid) & s2.isin(valid)
    n_both = int(mask.sum())
    if n_both == 0:
        return {"n_both": 0, "agreement": float("nan"), "expected_agreement": float("nan"), "kappa": float("nan")}
    b1, b2 = s1[mask], s2[mask]
    observed = float((b1 == b2).mean())
    expected = float(sum((b1 == lab).mean() * (b2 == lab).mean() for lab in valid_labels))
    kappa = (observed - expected) / (1.0 - expected) if expected < 1.0 else float("nan")
    return {"n_both": n_both, "agreement": observed, "expected_agreement": expected, "kappa": kappa}


def precision_summary_table(df: pd.DataFrame, label_col: str = "final_label") -> pd.DataFrame:
    """Compute strict (core) and broad (core + borderline) precision with 95% Wilson CIs."""
    rows = []
    definitions = (
        ("strict (core)", df[label_col] == "core"),
        ("broad (core + borderline)", df[label_col].isin(["core", "borderline"])),
    )
    n = len(df)
    for name, pos in definitions:
        k = int(pos.sum())
        low, high = wilson_interval(k, n)
        rows.append(
            {
                "definition": name,
                "positives": k,
                "labelled": n,
                "precision": (k / n) if n else float("nan"),
                "ci95_low": low,
                "ci95_high": high,
            }
        )
    return pd.DataFrame(rows)


def evaluate_validation_labels(
    labeled_df: pd.DataFrame,
    metadata_df: pd.DataFrame | None = None,
    valid_labels: tuple[str, ...] = VALID_LABELS,
) -> dict[str, Any]:
    """Evaluate a labelled validation_sample_to_label.csv (agreement, kappa, strict/broad precision)."""
    df = labeled_df.copy()
    if metadata_df is not None and "docdb_family_id" in metadata_df.columns:
        df = df.merge(metadata_df, on="docdb_family_id", how="left")

    for col in ("label_1", "label_2", "final_label"):
        if col not in df.columns:
            df[col] = ""
        df[col] = _norm_labels(df[col])

    invalid_tokens = {}
    valid_set = set(valid_labels)
    for col in ("label_1", "label_2", "final_label"):
        bad = df[col][(df[col] != "") & (~df[col].isin(valid_set))].value_counts().to_dict()
        if bad:
            invalid_tokens[col] = bad

    kappa_stats = cohens_kappa(df["label_1"], df["label_2"], valid_labels=valid_labels)
    agreed = df["label_1"].where((df["label_1"] == df["label_2"]) & df["label_1"].isin(valid_set), "")
    df["resolved_label"] = df["final_label"].where(df["final_label"].isin(valid_set), agreed)
    resolved = df[df["resolved_label"].isin(valid_set)].copy()

    disagreements = df[
        df["label_1"].isin(valid_set)
        & df["label_2"].isin(valid_set)
        & (df["label_1"] != df["label_2"])
        & (~df["final_label"].isin(valid_set))
    ].copy()

    by_branch: dict[str, pd.DataFrame] = {}
    if "found_by" in resolved.columns:
        for branch, grp in resolved.groupby("found_by"):
            by_branch[str(branch)] = precision_summary_table(grp, label_col="resolved_label")

    return {
        "n_total": len(df),
        "n_resolved": len(resolved),
        "n_unresolved_disagreements": len(disagreements),
        "invalid_tokens": invalid_tokens,
        "inter_annotator": kappa_stats,
        "overall_precision": precision_summary_table(resolved, label_col="resolved_label"),
        "by_branch": by_branch,
        "disagreements": disagreements,
        "false_positives": resolved[resolved["resolved_label"] == "no"].copy(),
    }

# Exact team package allocation (1-based CSV/Excel row numbers; row 1 = header)
TEAM_PACKAGES: dict[str, dict[str, Any]] = {
    "P1": {"csv_start": 2, "csv_end": 21, "label_1": "Daniele", "label_2": "Matteo"},
    "P2": {"csv_start": 22, "csv_end": 41, "label_1": "Matteo", "label_2": "Daniele"},
    "P3": {"csv_start": 42, "csv_end": 61, "label_1": "Derin", "label_2": "Shabab"},
    "P4": {"csv_start": 62, "csv_end": 81, "label_1": "Shabab", "label_2": "Yas"},
    "P5": {"csv_start": 82, "csv_end": 101, "label_1": "Yas", "label_2": "Derin"},
}


@dataclass(frozen=True)
class AssignedRow:
    df_index: int
    csv_row: int
    package: str
    target_col: str
    partner: str


def get_all_row_assignments(
    n_rows: int = 100,
    target_col: str = "final_label",
) -> list[AssignedRow]:
    """Return all ``n_rows`` rows for solo full-sample labelling (writes ``target_col``)."""
    if target_col not in ("label_1", "label_2", "final_label"):
        raise ValueError(f"Invalid target_col '{target_col}'. Must be one of: label_1, label_2, final_label.")
    rows: list[AssignedRow] = []
    for df_idx in range(n_rows):
        csv_row = df_idx + 2
        pkg = "ALL"
        for pkg_name, spec in TEAM_PACKAGES.items():
            if spec["csv_start"] <= csv_row <= spec["csv_end"]:
                pkg = pkg_name
                break
        rows.append(
            AssignedRow(
                df_index=df_idx,
                csv_row=csv_row,
                package=pkg,
                target_col=target_col,
                partner="solo (all rows)",
            )
        )
    return rows


def get_annotator_assignments(
    annotator: str,
    *,
    all_rows: bool = False,
    n_rows: int = 100,
    target_col: str = "final_label",
) -> list[AssignedRow]:
    """Return assigned rows for a team member (40 rows in team split, or all rows if ``all_rows=True``)."""
    target = annotator.strip().lower()
    if all_rows or target == "all":
        return get_all_row_assignments(n_rows=n_rows, target_col=target_col)
    rows: list[AssignedRow] = []
    for pkg_name, spec in TEAM_PACKAGES.items():
        l1 = spec["label_1"].lower()
        l2 = spec["label_2"].lower()
        if target == l1:
            col, partner = "label_1", spec["label_2"]
        elif target == l2:
            col, partner = "label_2", spec["label_1"]
        else:
            continue
        for csv_row in range(spec["csv_start"], spec["csv_end"] + 1):
            rows.append(
                AssignedRow(
                    df_index=csv_row - 2,
                    csv_row=csv_row,
                    package=pkg_name,
                    target_col=col,
                    partner=partner,
                )
            )
    if not rows:
        known = sorted({s["label_1"] for s in TEAM_PACKAGES.values()} | {s["label_2"] for s in TEAM_PACKAGES.values()})
        raise ValueError(f"Unknown annotator '{annotator}'. Known team members: {', '.join(known)} (or 'all')")
    return rows


def clean_display_text(text: Any) -> str:
    """Strip JPO XML paragraph tags (<P>) for readability without altering saved CSV."""
    if pd.isna(text):
        return ""
    cleaned = re.sub(r"</?P>", "\n", str(text), flags=re.IGNORECASE)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def load_or_init_working_csv(input_csv: Path, output_csv: Path) -> pd.DataFrame:
    """Load existing progress from output_csv if present; otherwise copy input_csv."""
    source = output_csv if output_csv.exists() else input_csv
    df = pd.read_csv(source, dtype=str, keep_default_na=False)
    for col in ("docdb_family_id", "title", "abstract", "label_1", "label_2", "final_label", "notes"):
        if col not in df.columns:
            df[col] = ""
    if not output_csv.exists():
        output_csv.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_csv, index=False)
    return df


def merge_annotator_labels(
    source_csv: Path,
    target_csv: Path,
    annotator: str,
    merged_out_csv: Path | None = None,
) -> dict[str, int]:
    """Safely copy ONLY annotator's assigned column (and non-empty notes) into target_csv."""
    src = pd.read_csv(source_csv, dtype=str, keep_default_na=False)
    dst = pd.read_csv(target_csv, dtype=str, keep_default_na=False)
    assignments = get_annotator_assignments(annotator)

    src_by_fam = {row["docdb_family_id"]: row for _, row in src.iterrows()}
    updated_labels = 0
    updated_notes = 0

    for item in assignments:
        if item.df_index >= len(dst):
            continue
        fam_id = dst.at[item.df_index, "docdb_family_id"]
        if fam_id not in src_by_fam:
            continue
        src_row = src_by_fam[fam_id]
        val = src_row.get(item.target_col, "").strip().lower()
        if val in VALID_LABELS:
            dst.at[item.df_index, item.target_col] = val
            updated_labels += 1
        note = src_row.get("notes", "").strip()
        if note:
            existing = dst.at[item.df_index, "notes"].strip()
            if not existing:
                dst.at[item.df_index, "notes"] = note
                updated_notes += 1
            elif note not in existing:
                dst.at[item.df_index, "notes"] = f"{existing} | [{annotator}] {note}"
                updated_notes += 1

    out_path = merged_out_csv or target_csv
    out_path.parent.mkdir(parents=True, exist_ok=True)
    dst.to_csv(out_path, index=False)
    return {"assigned": len(assignments), "updated_labels": updated_labels, "updated_notes": updated_notes}


# ---------------------------------------------------------------------------
# Mode 1: Zero-Dependency Local Browser GUI (Keyboard Shortcuts + Auto-Save)
# ---------------------------------------------------------------------------

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Step 0 Patent Labeller</title>
<style>
  :root {
    --bg: #0f172a; --card: #1e293b; --muted: #94a3b8; --text: #f1f5f9;
    --border: #334155; --core: #16a34a; --borderline: #d97706; --no: #dc2626;
    --accent: #38bdf8;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
         background: var(--bg); color: var(--text); line-height: 1.55; }
  .wrap { max-width: 960px; margin: 0 auto; padding: 20px 18px 48px; }
  header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 14px; }
  h1 { font-size: 1.25rem; margin: 0; }
  .pill { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 0.78rem;
          background: #1e3a5f; color: #bae6fd; font-weight: 600; }
  .pill.um { background: #451a03; color: #fde68a; }
  .pill.pkg { background: #312e81; color: #c7d2fe; }
  .bar-bg { width: 100%; height: 10px; background: #1e293b; border-radius: 999px; overflow: hidden; margin: 8px 0 14px; border: 1px solid var(--border); }
  .bar-fill { height: 100%; background: linear-gradient(90deg, #38bdf8, #22c55e); transition: width 0.2s; }
  .stats { display: flex; flex-wrap: wrap; gap: 10px; font-size: 0.85rem; color: var(--muted); margin-bottom: 12px; }
  .stats strong { color: var(--text); }
  .filters { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
  .fbtn { background: var(--card); color: var(--text); border: 1px solid var(--border); padding: 6px 12px;
          border-radius: 8px; cursor: pointer; font-size: 0.82rem; }
  .fbtn.active { border-color: var(--accent); background: #0c4a6e; }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 22px; box-shadow: 0 10px 25px rgba(0,0,0,0.25); }
  .meta { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px; font-size: 0.84rem; color: var(--muted); }
  .title { font-size: 1.2rem; font-weight: 700; margin: 0 0 12px; color: #fff; }
  .abstract { font-size: 0.98rem; color: #e2e8f0; white-space: pre-wrap; max-height: 360px; overflow-y: auto;
              padding: 14px; background: #0f172a; border-radius: 10px; border: 1px solid var(--border); }
  .actions { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 18px; }
  .lbtn { padding: 14px 10px; border-radius: 10px; border: 2px solid transparent; font-size: 1rem; font-weight: 700;
          cursor: pointer; color: #fff; transition: transform 0.08s, opacity 0.15s; }
  .lbtn:hover { transform: translateY(-1px); }
  .lbtn.core { background: #14532d; border-color: #22c55e; }
  .lbtn.core.selected { background: var(--core); box-shadow: 0 0 0 3px rgba(34,197,94,0.35); }
  .lbtn.borderline { background: #78350f; border-color: #f59e0b; }
  .lbtn.borderline.selected { background: var(--borderline); box-shadow: 0 0 0 3px rgba(245,158,11,0.35); }
  .lbtn.no { background: #7f1d1d; border-color: #ef4444; }
  .lbtn.no.selected { background: var(--no); box-shadow: 0 0 0 3px rgba(239,68,68,0.35); }
  .kbd { display: inline-block; padding: 1px 6px; font-size: 0.75rem; border-radius: 4px;
         background: rgba(0,0,0,0.35); border: 1px solid rgba(255,255,255,0.25); margin-right: 6px; }
  .notes-row { margin-top: 14px; }
  textarea { width: 100%; background: #0f172a; color: var(--text); border: 1px solid var(--border);
             border-radius: 8px; padding: 10px; font-family: inherit; font-size: 0.9rem; resize: vertical; }
  .nav { display: flex; justify-content: space-between; align-items: center; margin-top: 16px; gap: 10px; flex-wrap: wrap; }
  .nbtn { background: #334155; color: #fff; border: none; padding: 9px 15px; border-radius: 8px; cursor: pointer; font-weight: 600; }
  .nbtn:hover { background: #475569; }
  .save-status { font-size: 0.82rem; color: #86efac; }
  .guide { margin-top: 18px; padding: 14px 16px; background: #111827; border: 1px solid var(--border); border-radius: 10px; font-size: 0.84rem; color: var(--muted); }
  .guide summary { cursor: pointer; color: #bae6fd; font-weight: 600; }
  .guide ul { margin: 8px 0 0 18px; padding: 0; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Step 0 Blind Patent Labeller — <span id="annotatorName"></span></h1>
    <div id="saveStatus" class="save-status">Auto-save ready</div>
  </header>
  <div class="stats" id="statsBar"></div>
  <div class="bar-bg"><div class="bar-fill" id="progressBar" style="width:0%"></div></div>
  <div class="filters" id="filterBar">
    <button class="fbtn active" data-filter="all">All Assigned (40)</button>
    <button class="fbtn" data-filter="unlabelled">Unlabelled</button>
    <button class="fbtn" data-filter="P1">P1 (rows 2–21)</button>
    <button class="fbtn" data-filter="P2">P2 (rows 22–41)</button>
    <button class="fbtn" data-filter="labelled">Labelled</button>
  </div>

  <div class="card" id="card">
    <div class="meta" id="metaRow"></div>
    <h2 class="title" id="patentTitle">Loading...</h2>
    <div class="abstract" id="patentAbstract"></div>

    <div class="actions">
      <button class="lbtn core" id="btnCore" onclick="setLabel('core')"><span class="kbd">1</span>core</button>
      <button class="lbtn borderline" id="btnBorderline" onclick="setLabel('borderline')"><span class="kbd">2</span>borderline</button>
      <button class="lbtn no" id="btnNo" onclick="setLabel('no')"><span class="kbd">3</span>no</button>
    </div>

    <div class="notes-row">
      <textarea id="notesBox" rows="2" placeholder="Optional notes (press N to focus; e.g., 'component-only hand', 'CN utility model', 'exoskeleton', 'wheeled upper-body')"></textarea>
    </div>

    <div class="nav">
      <div>
        <button class="nbtn" onclick="step(-1)">&larr; Prev</button>
        <button class="nbtn" onclick="step(1)">Next &rarr;</button>
        <button class="nbtn" onclick="jumpUnlabelled()">Next Unlabelled (U)</button>
      </div>
      <div>
        <button class="nbtn" onclick="setLabel('')" style="background:#475569">Clear (0)</button>
      </div>
    </div>
  </div>

  <details class="guide">
    <summary>Quick Labelling Reference &amp; Shortcuts (Keys: 1=core, 2=borderline, 3=no, 0=clear, &larr;/&rarr;=nav, U=next unlabelled, N=notes)</summary>
    <ul>
      <li><strong>core</strong>: Full humanoid / bipedal walking robot system, whole-body control, gait/balance, or architecture explicitly designed for humanoid/biped robots.</li>
      <li><strong>borderline</strong>: Dedicated humanoid subsystem/component (e.g., dexterous 5-finger hand, humanoid neck/waist/elbow joint, upper-body on wheels) or application-specific humanoid use case (align final rule with team's labelling strategy doc!).</li>
      <li><strong>no</strong>: False positive (exoskeleton/wearable, quadruped/hexapod, stationary 6-axis industrial arm, footwear/orthosis, weeding/mobile-phone gimmick, virtual avatar/screen). <em>Always saved as exact string <code>no</code> (not <code>negative</code>).</em></li>
      <li><strong>Blind protocol</strong>: Branch (<code>CPC</code> / <code>IPC only</code>) and matched keywords are intentionally hidden.</li>
    </ul>
  </details>
</div>

<script>
let state = { annotator: "", output_csv: "", items: [] };
let filterMode = "all";
let visibleIndices = [];
let cursor = 0;
let noteTimer = null;

async function fetchState() {
  const res = await fetch("/api/state");
  state = await res.json();
  document.getElementById("annotatorName").textContent = state.annotator;
  rebuildFilterButtons();
  applyFilter(false);
}

function rebuildFilterButtons() {
  const pkgs = [...new Set(state.items.map(x => x.package))];
  const bar = document.getElementById("filterBar");
  bar.innerHTML = "";
  const defs = [
    ["all", `All Assigned (${state.items.length})`],
    ["unlabelled", "Unlabelled"],
    ...pkgs.map(p => [p, `${p} (${state.items.find(x=>x.package===p).target_col})`]),
    ["labelled", "Labelled"],
  ];
  for (const [key, label] of defs) {
    const b = document.createElement("button");
    b.className = "fbtn" + (filterMode === key ? " active" : "");
    b.textContent = label;
    b.onclick = () => { filterMode = key; rebuildFilterButtons(); applyFilter(true); };
    bar.appendChild(b);
  }
}

function applyFilter(resetCursor) {
  visibleIndices = [];
  state.items.forEach((item, idx) => {
    const labelled = ["core", "borderline", "no"].includes(item.label);
    if (filterMode === "all" ||
        (filterMode === "unlabelled" && !labelled) ||
        (filterMode === "labelled" && labelled) ||
        filterMode === item.package) {
      visibleIndices.push(idx);
    }
  });
  if (resetCursor) cursor = 0;
  if (cursor >= visibleIndices.length) cursor = Math.max(0, visibleIndices.length - 1);
  render();
}

function renderStats() {
  const total = state.items.length;
  const counts = { core: 0, borderline: 0, no: 0 };
  for (const it of state.items) if (counts[it.label] !== undefined) counts[it.label]++;
  const done = counts.core + counts.borderline + counts.no;
  const pct = total ? Math.round((done / total) * 100) : 0;
  document.getElementById("progressBar").style.width = pct + "%";
  document.getElementById("statsBar").innerHTML =
    `<span>Progress: <strong>${done}/${total} (${pct}%)</strong></span>` +
    `<span>Core: <strong>${counts.core}</strong></span>` +
    `<span>Borderline: <strong>${counts.borderline}</strong></span>` +
    `<span>No: <strong>${counts.no}</strong></span>` +
    `<span>Saving to: <code>${state.output_csv}</code></span>`;
}

function render() {
  renderStats();
  if (visibleIndices.length === 0) {
    document.getElementById("metaRow").innerHTML = "";
    document.getElementById("patentTitle").textContent = "No patents match this filter — nice work!";
    document.getElementById("patentAbstract").textContent = "Switch back to 'All Assigned' to review your labels.";
    document.getElementById("notesBox").value = "";
    return;
  }
  const it = state.items[visibleIndices[cursor]];
  const umFlag = /^the utility model/i.test(it.abstract.trim())
    ? `<span class="pill um">Note: text says "utility model"</span>` : "";
  document.getElementById("metaRow").innerHTML =
    `<span class="pill pkg">${it.package} &middot; writes <code>${it.target_col}</code></span>` +
    `<span class="pill">Item ${cursor + 1} / ${visibleIndices.length}</span>` +
    `<span>CSV row <strong>${it.csv_row}</strong></span>` +
    `<span>DOCDB Family <strong>${it.docdb_family_id}</strong></span>` +
    `<span>Paired with: ${it.partner}</span>` + umFlag;

  document.getElementById("patentTitle").textContent = it.title || "(No English title)";
  document.getElementById("patentAbstract").textContent = it.abstract || "(No English abstract)";
  document.getElementById("notesBox").value = it.notes || "";

  document.getElementById("btnCore").classList.toggle("selected", it.label === "core");
  document.getElementById("btnBorderline").classList.toggle("selected", it.label === "borderline");
  document.getElementById("btnNo").classList.toggle("selected", it.label === "no");
}

async function saveCurrent(labelVal, notesVal, autoAdvance) {
  if (visibleIndices.length === 0) return;
  const it = state.items[visibleIndices[cursor]];
  it.label = labelVal;
  it.notes = notesVal;
  document.getElementById("saveStatus").textContent = "Saving...";
  const res = await fetch("/api/label", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ df_index: it.df_index, label: labelVal, notes: notesVal }),
  });
  if (res.ok) {
    document.getElementById("saveStatus").textContent = `Saved row ${it.csv_row} (${it.target_col}=${labelVal || "empty"})`;
  } else {
    document.getElementById("saveStatus").textContent = "ERROR saving!";
  }
  if (autoAdvance && labelVal !== "") {
    if (filterMode === "unlabelled") {
      applyFilter(false);
    } else if (cursor < visibleIndices.length - 1) {
      cursor++;
      render();
    } else {
      render();
    }
  } else {
    render();
  }
}

function setLabel(val) {
  const notes = document.getElementById("notesBox").value;
  saveCurrent(val, notes, val !== "");
}

function step(delta) {
  if (visibleIndices.length === 0) return;
  cursor = Math.max(0, Math.min(visibleIndices.length - 1, cursor + delta));
  render();
}

function jumpUnlabelled() {
  const pos = visibleIndices.findIndex(idx => !["core", "borderline", "no"].includes(state.items[idx].label));
  if (pos >= 0) { cursor = pos; render(); }
}

document.getElementById("notesBox").addEventListener("input", () => {
  clearTimeout(noteTimer);
  noteTimer = setTimeout(() => {
    if (visibleIndices.length === 0) return;
    const it = state.items[visibleIndices[cursor]];
    saveCurrent(it.label, document.getElementById("notesBox").value, false);
  }, 350);
});

document.addEventListener("keydown", (e) => {
  const inInput = document.activeElement && document.activeElement.tagName === "TEXTAREA";
  if (inInput) {
    if (e.key === "Escape") document.activeElement.blur();
    return;
  }
  if (e.key === "1") setLabel("core");
  else if (e.key === "2") setLabel("borderline");
  else if (e.key === "3") setLabel("no");
  else if (e.key === "0") setLabel("");
  else if (e.key === "ArrowLeft" || e.key === "j" || e.key === "J") step(-1);
  else if (e.key === "ArrowRight" || e.key === "k" || e.key === "K") step(1);
  else if (e.key === "u" || e.key === "U") jumpUnlabelled();
  else if (e.key === "n" || e.key === "N") { e.preventDefault(); document.getElementById("notesBox").focus(); }
});

fetchState();
</script>
</body>
</html>
"""


def run_web_labeler(
    input_csv: Path,
    output_csv: Path,
    annotator: str = "Matteo",
    port: int = 8765,
    open_browser: bool = True,
    all_rows: bool = False,
    target_col: str = "final_label",
) -> None:
    """Launch a zero-dependency local web labelling app for assigned patents (40 or all rows)."""
    df = load_or_init_working_csv(input_csv, output_csv)
    assignments = get_annotator_assignments(
        annotator, all_rows=all_rows, n_rows=len(df), target_col=target_col
    )
    assignment_by_idx = {a.df_index: a for a in assignments}
    lock = threading.Lock()

    def _serialize_state() -> dict[str, Any]:
        items = []
        for a in assignments:
            if a.df_index >= len(df):
                continue
            row = df.iloc[a.df_index]
            items.append(
                {
                    "df_index": a.df_index,
                    "csv_row": a.csv_row,
                    "package": a.package,
                    "target_col": a.target_col,
                    "partner": a.partner,
                    "docdb_family_id": str(row["docdb_family_id"]),
                    "title": clean_display_text(row["title"]),
                    "abstract": clean_display_text(row["abstract"]),
                    "label": str(row[a.target_col]).strip().lower(),
                    "notes": str(row["notes"]),
                }
            )
        return {"annotator": annotator, "output_csv": str(output_csv), "items": items}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send(self, code: int, body: bytes, content_type: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path == "/":
                self._send(200, HTML_PAGE.encode("utf-8"), "text/html; charset=utf-8")
            elif self.path == "/api/state":
                with lock:
                    payload = json.dumps(_serialize_state()).encode("utf-8")
                self._send(200, payload, "application/json")
            else:
                self._send(404, b"Not found", "text/plain")

        def do_POST(self) -> None:
            if self.path != "/api/label":
                self._send(404, b"Not found", "text/plain")
                return
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            idx = int(data["df_index"])
            label = str(data.get("label", "")).strip().lower()
            notes = str(data.get("notes", ""))
            if idx not in assignment_by_idx or (label != "" and label not in VALID_LABELS):
                self._send(400, b"Invalid row or label", "text/plain")
                return
            with lock:
                col = assignment_by_idx[idx].target_col
                df.at[idx, col] = label
                df.at[idx, "notes"] = notes
                df.to_csv(output_csv, index=False)
            self._send(200, b'{"ok":true}', "application/json")

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"Step 0 Blind Patent Labeller running for {annotator}: {url}")
    print(f"Input CSV  : {input_csv}")
    print(f"Saving to  : {output_csv}")
    print("Press Ctrl+C to stop (every click is auto-saved).")
    if open_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped. All labels saved to:", output_csv)
    finally:
        server.server_close()


# ---------------------------------------------------------------------------
# Mode 2: Native Jupyter ipywidgets Interface (for VS Code / JupyterLab / TIP)
# ---------------------------------------------------------------------------

def launch_jupyter_labeler(
    input_csv: str | Path,
    output_csv: str | Path,
    annotator: str = "Matteo",
    all_rows: bool = False,
    target_col: str = "final_label",
):
    """Display an interactive ipywidgets patent labeller right inside a Jupyter notebook."""
    import ipywidgets as widgets
    from IPython.display import display

    in_path, out_path = Path(input_csv), Path(output_csv)
    df = load_or_init_working_csv(in_path, out_path)
    assignments = get_annotator_assignments(
        annotator, all_rows=all_rows, n_rows=len(df), target_col=target_col
    )
    pos = {"i": 0}

    # Start at the first unlabelled assigned patent
    for k, a in enumerate(assignments):
        if str(df.at[a.df_index, a.target_col]).strip().lower() not in VALID_LABELS:
            pos["i"] = k
            break

    progress = widgets.IntProgress(min=0, max=len(assignments), description="Progress:", bar_style="info")
    status_html = widgets.HTML()
    card_html = widgets.HTML()
    notes_box = widgets.Textarea(
        description="Notes:",
        placeholder="Optional notes (e.g., component-only hand, utility model, exoskeleton)",
        layout=widgets.Layout(width="100%", height="64px"),
    )

    btn_core = widgets.Button(description="core", button_style="success", icon="check")
    btn_border = widgets.Button(description="borderline", button_style="warning", icon="question")
    btn_no = widgets.Button(description="no", button_style="danger", icon="times")
    btn_prev = widgets.Button(description="← Prev")
    btn_next = widgets.Button(description="Next →")
    btn_unlab = widgets.Button(description="Next Unlabelled")

    def _render():
        done = sum(
            str(df.at[a.df_index, a.target_col]).strip().lower() in VALID_LABELS for a in assignments
        )
        progress.value = done
        a = assignments[pos["i"]]
        row = df.iloc[a.df_index]
        cur_label = str(row[a.target_col]).strip().lower() or "—"
        title = escape(clean_display_text(row["title"]))
        abstr = escape(clean_display_text(row["abstract"])).replace("\n", "<br>")
        um_note = (
            " <span style='background:#fef3c7;color:#92400e;padding:2px 6px;border-radius:4px;font-size:12px;'>"
            "Utility model text</span>"
            if str(row["abstract"]).strip().lower().startswith("the utility model")
            else ""
        )
        status_html.value = (
            f"<b>{escape(annotator)}</b> | Item <b>{pos['i'] + 1}/{len(assignments)}</b> | "
            f"<b>{a.package}</b> (CSV row <b>{a.csv_row}</b>, writes <code>{a.target_col}</code>, "
            f"paired with {escape(a.partner)}) | Current: <b>{escape(cur_label)}</b> | "
            f"Done: <b>{done}/{len(assignments)}</b>{um_note}"
        )
        card_html.value = (
            f"<div style='border:1px solid #cbd5e1;border-radius:10px;padding:14px;background:#f8fafc;color:#0f172a;'>"
            f"<div style='font-size:12px;color:#475569;margin-bottom:4px;'>DOCDB Family: <b>{escape(str(row['docdb_family_id']))}</b></div>"
            f"<div style='font-size:16px;font-weight:700;margin-bottom:8px;'>{title}</div>"
            f"<div style='font-size:14px;line-height:1.5;max-height:280px;overflow-y:auto;'>{abstr}</div>"
            f"</div>"
        )
        notes_box.value = str(row["notes"])

    def _save_label(val: str):
        a = assignments[pos["i"]]
        df.at[a.df_index, a.target_col] = val
        df.at[a.df_index, "notes"] = notes_box.value
        df.to_csv(out_path, index=False)
        if pos["i"] < len(assignments) - 1:
            pos["i"] += 1
        _render()

    def _save_note(_change=None):
        a = assignments[pos["i"]]
        df.at[a.df_index, "notes"] = notes_box.value
        df.to_csv(out_path, index=False)

    btn_core.on_click(lambda _: _save_label("core"))
    btn_border.on_click(lambda _: _save_label("borderline"))
    btn_no.on_click(lambda _: _save_label("no"))
    btn_prev.on_click(lambda _: (pos.__setitem__("i", max(0, pos["i"] - 1)), _render()))
    btn_next.on_click(lambda _: (pos.__setitem__("i", min(len(assignments) - 1, pos["i"] + 1)), _render()))

    def _jump_unlab(_):
        for k, a in enumerate(assignments):
            if str(df.at[a.df_index, a.target_col]).strip().lower() not in VALID_LABELS:
                pos["i"] = k
                break
        _render()

    btn_unlab.on_click(_jump_unlab)
    notes_box.observe(_save_note, names="value")

    ui = widgets.VBox(
        [
            progress,
            status_html,
            card_html,
            widgets.HBox([btn_core, btn_border, btn_no]),
            notes_box,
            widgets.HBox([btn_prev, btn_next, btn_unlab]),
        ]
    )
    _render()
    display(ui)
    return ui


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Interactive Step 0 Patent Labelling Tool (Run 02: launch right AFTER Run 01 PROD "
            "generates validation_sample_to_label.csv, and BEFORE Run 03 Semantic Search)."
        )
    )
    parser.add_argument("--annotator", default="Matteo", help="Team member name (Matteo, Daniele, Derin, Shabab, Yas, or 'all')")
    parser.add_argument(
        "--all",
        dest="all_rows",
        action="store_true",
        help="Label ALL rows in the input CSV (e.g. all 100 patents) instead of only the 40-row team package",
    )
    parser.add_argument(
        "--target-col",
        default="final_label",
        choices=("final_label", "label_1", "label_2"),
        help="Column to write when --all (or --annotator all) is used (default: final_label)",
    )
    parser.add_argument(
        "--input",
        default="step0_sector_delimitation/outputs/run_01_query_v12/prod/validation_sample_to_label.csv",
        help="Path to blind validation_sample_to_label.csv produced by Run 01 PROD",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Working CSV path for auto-saving labels (default: step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_<annotator>.csv)",
    )
    parser.add_argument("--port", type=int, default=8765, help="Local web server port")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser")
    parser.add_argument("--merge-source", default=None, help="Merge completed labels from this CSV")
    parser.add_argument("--merge-into", default=None, help="Target master CSV to merge into")
    parser.add_argument("--merge-out", default=None, help="Optional separate output path for merged CSV")
    args = parser.parse_args()

    if args.merge_source and args.merge_into:
        res = merge_annotator_labels(
            Path(args.merge_source),
            Path(args.merge_into),
            args.annotator,
            Path(args.merge_out) if args.merge_out else None,
        )
        print(f"Merged {args.annotator}'s labels:", res)
        return

    input_path = Path(args.input)
    if not input_path.exists():
        raise FileNotFoundError(
            f"Input validation CSV not found: {input_path}\n"
            "Run Step 0 Run 01 on PROD first (`make step0-run01 ENV=PROD`) to generate "
            "`validation_sample_to_label.csv`, or pass `--input /path/to/validation_sample_to_label.csv`."
        )

    out_path = (
        Path(args.output)
        if args.output
        else Path("step0_sector_delimitation/outputs/run_02_gold_labels")
        / f"validation_sample_{args.annotator.lower()}.csv"
    )
    run_web_labeler(
        input_csv=input_path,
        output_csv=out_path,
        annotator=args.annotator,
        port=args.port,
        open_browser=not args.no_browser,
        all_rows=args.all_rows,
        target_col=args.target_col,
    )


if __name__ == "__main__":
    main()
