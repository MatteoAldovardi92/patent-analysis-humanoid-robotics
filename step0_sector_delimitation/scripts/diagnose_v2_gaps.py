"""Step 0 V2 — Read-Only Recall & Precision Gap Diagnostics (before editing config/sector.yaml).

Runs four targeted diagnostics on PATSTAT (TEST or PROD) and writes a compact, Git-trackable
Markdown report (`v2_gap_diagnostics.md`) so Query v2.0 decisions are 100% data-driven:
  1. Frontier player recall audit (Tesla, Agility Robotics, Boston Dynamics, Unitree, Figure AI, etc.)
  2. Exclusive `anthropomorphic` impact audit inside v1.2 (how many families depend solely on it)
  3. Untested candidate keyword & compound expansion audit (volume outside v1.2 + sample titles)
  4. Keyword-only hits outside B25J / B62D57/032 (top missing CPC4 subclasses + sample titles)

Usage:
    make step0-diagnose-v2 ENV=PROD
    python3 step0_sector_delimitation/scripts/diagnose_v2_gaps.py --env PROD
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.step0.config_loader import (
    DEFAULT_SECTOR_CONFIG,
    df_to_markdown_table,
    ensure_run_dir,
    get_active_keywords,
    get_class_prefixes,
    load_sector_config,
)
from src.step0.patstat_queries import (
    _patstat_models,
    _sa,
    base_appln_filters,
    block_keyword_only,
    build_v12_family_table,
    connect_patstat,
    fetch_family_texts_for_ids,
    keyword_condition,
    symbol_prefix_condition,
    v12_block_cpc,
    v12_block_ipc,
)

FRONTIER_PLAYERS: list[tuple[str, str]] = [
    ("TESLA", "TESLA"),
    ("AGILITY ROBOTICS", "AGILITY ROBOTICS"),
    ("BOSTON DYNAMICS", "BOSTON DYNAMICS"),
    ("UNITREE", "UNITREE"),
    ("FIGURE AI", "FIGURE AI"),
    ("APPTRONIK", "APPTRONIK"),
    ("SANCTUARY", "SANCTUARY"),
    ("1X / HALODI", "HALODI"),
    ("FOURIER", "FOURIER"),
    ("UBTECH", "UBTECH"),
]

CANDIDATE_EXPANSIONS: list[tuple[str, list[str], list[str]]] = [
    ("ZMP / zero moment point (B25J U B62D57/032)", ["B25J", "B62D57/032"], ["zero moment point", "zmp"]),
    ("torso (B62D57/032 only)", ["B62D57/032"], ["torso"]),
    ("torso (B25J U B62D57/032)", ["B25J", "B62D57/032"], ["torso"]),
    ("upper body (B62D57/032 only)", ["B62D57/032"], ["upper body"]),
    ("upper body (B25J U B62D57/032)", ["B25J", "B62D57/032"], ["upper body"]),
    ("body trunk / trunk (B62D57/032 only)", ["B62D57/032"], ["body trunk", "trunk"]),
    (
        "dexterous / five-finger hand (B25J)",
        ["B25J"],
        ["dexterous hand", "multi-fingered hand", "five-finger", "five finger"],
    ),
    ("human-like / humanlike (B62D57/032 only)", ["B62D57/032"], ["human-like", "humanlike", "human-shaped"]),
    ("gait (B62D57/032 only)", ["B62D57/032"], ["gait"]),
    ("leg joint (B62D57/032 only)", ["B62D57/032"], ["leg joint"]),
]


def _family_ids_for_prefixes_keywords(
    patstat,
    db,
    prefixes: list[str],
    keywords: list[str],
    year_min: int,
    year_max: int,
    strict_pi: bool,
) -> set[int]:
    """Return in-window DOCDB family IDs matching (CPC U IPC) prefixes AND keywords."""
    _, func, _ = _sa()
    TLS201_APPLN, *_ = _patstat_models()
    subq = (
        v12_block_cpc(db, prefixes, keywords, strict_pi=strict_pi)
        .union(v12_block_ipc(db, prefixes, keywords, strict_pi=strict_pi))
        .subquery()
    )
    df = patstat.df(
        db.query(
            TLS201_APPLN.docdb_family_id,
            func.min(TLS201_APPLN.earliest_filing_year).label("priority_year"),
        )
        .filter(
            *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
            TLS201_APPLN.docdb_family_id.in_(subq.select()),
        )
        .group_by(TLS201_APPLN.docdb_family_id)
    )
    if df.empty:
        return set()
    df = df[df["priority_year"].between(year_min, year_max)]
    return set(df["docdb_family_id"].astype(int))


def _sample_titles_md(patstat, db, fam_ids: list[int], strict_pi: bool, max_n: int = 8) -> list[str]:
    """Fetch clean English titles + coherent publn codes for up to max_n families."""
    if not fam_ids:
        return ["*(none)*"]
    pick = sorted(fam_ids)[:max_n]
    texts = fetch_family_texts_for_ids(patstat, db, pick, strict_pi=strict_pi)
    lines = []
    for _, r in texts.iterrows():
        auth = "" if pd.isna(r.get("publn_auth")) else str(r.get("publn_auth")).strip()
        nr = "" if pd.isna(r.get("publn_nr")) else str(r.get("publn_nr")).strip()
        kind = "" if pd.isna(r.get("publn_kind")) else str(r.get("publn_kind")).strip()
        pub = f"{auth}{nr}{kind}" if auth and nr else "no-publn"
        title = "" if pd.isna(r.get("title")) else str(r.get("title")).strip()
        lines.append(f"- `{int(r['docdb_family_id'])}` (`{pub}`): {title[:120]}")
    return lines


def audit_frontier_players(
    patstat,
    db,
    v12_ids: set[int],
    year_min: int,
    year_max: int,
    strict_pi: bool,
) -> tuple[pd.DataFrame, dict[str, list[int]]]:
    """Audit robotics families (B25J / B62D57 or robot/humanoid/biped text) for key frontier players."""
    _, func, or_ = _sa()
    (
        TLS201_APPLN,
        TLS202_APPLN_TITLE,
        TLS203_APPLN_ABSTR,
        TLS206_PERSON,
        TLS207_PERS_APPLN,
        TLS209_APPLN_IPC,
        _,
        TLS224_APPLN_CPC,
    ) = _patstat_models()

    rows = []
    missed_by_player: dict[str, list[int]] = {}
    robotics_kw = ["robot", "humanoid", "biped", "optimus", "legged", "actuator"]

    for label, pattern in FRONTIER_PLAYERS:
        # Step 1: all applicant families for this player in year window
        q_player = (
            db.query(
                TLS201_APPLN.docdb_family_id,
                func.min(TLS201_APPLN.earliest_filing_year).label("priority_year"),
            )
            .select_from(TLS201_APPLN)
            .join(TLS207_PERS_APPLN, TLS201_APPLN.appln_id == TLS207_PERS_APPLN.appln_id)
            .join(TLS206_PERSON, TLS207_PERS_APPLN.person_id == TLS206_PERSON.person_id)
            .filter(
                *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
                TLS207_PERS_APPLN.applt_seq_nr > 0,
                func.upper(TLS206_PERSON.psn_name).like(f"%{pattern.upper()}%"),
            )
            .group_by(TLS201_APPLN.docdb_family_id)
        )
        df_all = patstat.df(q_player)
        if not df_all.empty:
            df_all = df_all[df_all["priority_year"].between(year_min, year_max)]
        all_ids = set(df_all["docdb_family_id"].astype(int)) if not df_all.empty else set()

        # Step 2: filter to robotics-relevant families (B25J / B62D57 in CPC/IPC OR robotics keywords)
        if all_ids:
            id_list = sorted(all_ids)
            rob_ids: set[int] = set()
            for i in range(0, len(id_list), 1000):
                chunk = id_list[i : i + 1000]
                q_rob = (
                    db.query(TLS201_APPLN.docdb_family_id)
                    .select_from(TLS201_APPLN)
                    .outerjoin(TLS224_APPLN_CPC, TLS201_APPLN.appln_id == TLS224_APPLN_CPC.appln_id)
                    .outerjoin(TLS209_APPLN_IPC, TLS201_APPLN.appln_id == TLS209_APPLN_IPC.appln_id)
                    .outerjoin(TLS202_APPLN_TITLE, TLS201_APPLN.appln_id == TLS202_APPLN_TITLE.appln_id)
                    .outerjoin(TLS203_APPLN_ABSTR, TLS201_APPLN.appln_id == TLS203_APPLN_ABSTR.appln_id)
                    .filter(
                        *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
                        TLS201_APPLN.docdb_family_id.in_(chunk),
                        or_(
                            symbol_prefix_condition(TLS224_APPLN_CPC.cpc_class_symbol, ["B25J", "B62D57"]),
                            symbol_prefix_condition(TLS209_APPLN_IPC.ipc_class_symbol, ["B25J", "B62D57"]),
                            keyword_condition(TLS202_APPLN_TITLE, TLS203_APPLN_ABSTR, robotics_kw),
                        ),
                    )
                    .distinct()
                )
                df_rob = patstat.df(q_rob)
                if not df_rob.empty:
                    rob_ids |= set(df_rob["docdb_family_id"].astype(int))
        else:
            rob_ids = set()

        in_v12 = all_ids & v12_ids
        missed_rob = sorted(rob_ids - v12_ids)
        missed_by_player[label] = missed_rob
        rows.append(
            {
                "player": label,
                "total_patstat_fams": len(all_ids),
                "robotics_fams": len(rob_ids),
                "in_v12": len(in_v12),
                "missed_robotics": len(missed_rob),
            }
        )

    return pd.DataFrame(rows), missed_by_player


def audit_keyword_only_outside_classes(
    patstat,
    db,
    v12_ids: set[int],
    keywords: list[str],
    year_min: int,
    year_max: int,
    strict_pi: bool,
) -> tuple[int, pd.DataFrame, list[int]]:
    """Find families matching v1.2 keywords OUTSIDE B25J / B62D57/032 and rank their CPC4 subclasses."""
    distinct, func, _ = _sa()
    TLS201_APPLN, *_, TLS224_APPLN_CPC = _patstat_models()

    kw_subq = block_keyword_only(db, keywords, strict_pi=strict_pi).subquery()
    df_kw = patstat.df(
        db.query(
            TLS201_APPLN.docdb_family_id,
            func.min(TLS201_APPLN.earliest_filing_year).label("priority_year"),
        )
        .filter(
            *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
            TLS201_APPLN.docdb_family_id.in_(kw_subq.select()),
        )
        .group_by(TLS201_APPLN.docdb_family_id)
    )
    if df_kw.empty:
        return 0, pd.DataFrame(columns=["cpc4", "families"]), []
    df_kw = df_kw[df_kw["priority_year"].between(year_min, year_max)]
    outside_ids = sorted(set(df_kw["docdb_family_id"].astype(int)) - v12_ids)
    if not outside_ids:
        return 0, pd.DataFrame(columns=["cpc4", "families"]), []

    # Count top CPC4 subclasses across outside_ids (chunked)
    cpc4_counts: dict[str, set[int]] = {}
    for i in range(0, len(outside_ids), 1000):
        chunk = outside_ids[i : i + 1000]
        q_cpc = (
            db.query(
                TLS201_APPLN.docdb_family_id,
                func.substr(func.replace(TLS224_APPLN_CPC.cpc_class_symbol, " ", ""), 1, 4).label("cpc4"),
            )
            .select_from(TLS201_APPLN)
            .join(TLS224_APPLN_CPC, TLS201_APPLN.appln_id == TLS224_APPLN_CPC.appln_id)
            .filter(
                *base_appln_filters(TLS201_APPLN, strict_pi=strict_pi),
                TLS201_APPLN.docdb_family_id.in_(chunk),
            )
            .distinct()
        )
        df_c = patstat.df(q_cpc)
        for fam, c4 in zip(df_c["docdb_family_id"], df_c["cpc4"]):
            if c4:
                cpc4_counts.setdefault(str(c4), set()).add(int(fam))

    top_cpc4 = pd.DataFrame(
        [{"cpc4": k, "families": len(v)} for k, v in cpc4_counts.items()]
    ).sort_values("families", ascending=False).head(20).reset_index(drop=True)
    return len(outside_ids), top_cpc4, outside_ids


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0 V2 read-only recall & precision gap diagnostics.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    args = parser.parse_args()

    cfg = load_sector_config(args.config)
    prefixes = get_class_prefixes(cfg)
    keywords = get_active_keywords(cfg)
    year_min = int(cfg["years"]["min"])
    year_max = int(cfg["years"]["max"])
    truncated_from = int(cfg["years"]["truncated_from"])
    strict_pi = bool(cfg.get("strict_pi", True))
    env = args.env.upper()

    out_dir = ensure_run_dir("run_01_v2_diagnostics", env=env)
    report_path = out_dir / "v2_gap_diagnostics.md"

    print(f"Connecting to PATSTAT ({env}) ...")
    patstat, db = connect_patstat(env=env)

    # Baseline v1.2 families
    v12_df, v12_summary = build_v12_family_table(
        patstat,
        db,
        prefixes=prefixes,
        keywords=keywords,
        year_min=year_min,
        year_max=year_max,
        truncated_from=truncated_from,
        strict_pi=strict_pi,
    )
    v12_ids = set(v12_df["docdb_family_id"].astype(int))
    print(f"Baseline v1.2 in-window families: {len(v12_ids):,}")

    sections: list[str] = [
        f"# Step 0 V2 Recall & Precision Gap Diagnostics (`{env}`)",
        "",
        f"- **Baseline Query v1.2 (`{year_min}–{year_max}`, `strict_pi={strict_pi}`):** `{len(v12_ids):,}` families (`{v12_summary}`)",
        "",
    ]

    # 1. Frontier Player Recall Audit
    print("1/4 Auditing frontier humanoid players ...")
    player_df, missed_by_player = audit_frontier_players(
        patstat, db, v12_ids, year_min=year_min, year_max=year_max, strict_pi=strict_pi
    )
    sections.extend(
        [
            "## 1. Frontier Player Recall Audit (`2000–2025`)",
            "",
            df_to_markdown_table(player_df, max_rows=20),
            "",
            "### Sample Missed Robotics Families by Frontier Player",
            "",
        ]
    )
    for player, m_ids in missed_by_player.items():
        if not m_ids:
            continue
        sections.append(f"**{player}** (`{len(m_ids)}` missed robotics families; showing up to 6):")
        sections.extend(_sample_titles_md(patstat, db, m_ids, strict_pi=strict_pi, max_n=6))
        sections.append("")

    # 2. Exclusive `anthropomorphic` impact audit
    print("2/4 Auditing exclusive `anthropomorphic` families inside v1.2 ...")
    kw_without_anthro = [k for k in keywords if k.lower() != "anthropomorphic"]
    v12_no_anthro = _family_ids_for_prefixes_keywords(
        patstat, db, prefixes, kw_without_anthro, year_min, year_max, strict_pi
    )
    anthro_only_ids = sorted(v12_ids - v12_no_anthro)
    sections.extend(
        [
            "## 2. Exclusive `anthropomorphic` Impact Inside v1.2",
            "",
            f"- Families in v1.2: `{len(v12_ids):,}`",
            f"- Families in v1.2 **without** `anthropomorphic`: `{len(v12_no_anthro):,}`",
            f"- **Exclusive `anthropomorphic` families (would be dropped):** `{len(anthro_only_ids):,}` ({len(anthro_only_ids) / max(len(v12_ids), 1) * 100:.1f}%)",
            "",
            "### Sample Exclusive `anthropomorphic` Families (first 10):",
            *_sample_titles_md(patstat, db, anthro_only_ids, strict_pi=strict_pi, max_n=10),
            "",
        ]
    )

    # 3. Untested Candidate Keyword Expansions
    print("3/4 Auditing untested candidate keyword expansions outside v1.2 ...")
    exp_rows = []
    exp_samples: list[tuple[str, list[int]]] = []
    for name, exp_prefixes, exp_terms in CANDIDATE_EXPANSIONS:
        cand_ids = _family_ids_for_prefixes_keywords(
            patstat, db, exp_prefixes, exp_terms, year_min, year_max, strict_pi
        )
        new_ids = sorted(cand_ids - v12_ids)
        exp_rows.append(
            {
                "candidate": name,
                "total_matched": len(cand_ids),
                "new_outside_v12": len(new_ids),
            }
        )
        exp_samples.append((name, new_ids))

    exp_df = pd.DataFrame(exp_rows)
    sections.extend(
        [
            "## 3. Untested Candidate Keyword Expansions (Outside v1.2)",
            "",
            df_to_markdown_table(exp_df, max_rows=20),
            "",
            "### Sample New Families Added by Each Candidate (up to 5 each)",
            "",
        ]
    )
    for name, new_ids in exp_samples:
        sections.append(f"**{name}** (`+{len(new_ids):,}` new):")
        sections.extend(_sample_titles_md(patstat, db, new_ids, strict_pi=strict_pi, max_n=5))
        sections.append("")

    # 4. Keyword-only hits outside B25J / B62D57/032
    print("4/4 Auditing keyword-only hits outside B25J / B62D57/032 ...")
    n_outside, top_cpc4_df, outside_ids = audit_keyword_only_outside_classes(
        patstat, db, v12_ids, keywords, year_min=year_min, year_max=year_max, strict_pi=strict_pi
    )
    sections.extend(
        [
            "## 4. Keyword-Only Matches Outside `B25J` / `B62D57/032`",
            "",
            f"- Total in-window families matching v1.2 keywords **outside** `B25J` & `B62D57/032`: **`{n_outside:,}`**",
            "",
            "### Top 20 CPC4 Subclasses Among Outside-Class Keyword Matches",
            "",
            df_to_markdown_table(top_cpc4_df, max_rows=20),
            "",
            "### Sample Outside-Class Keyword Matches (first 10):",
            *_sample_titles_md(patstat, db, outside_ids, strict_pi=strict_pi, max_n=10),
            "",
        ]
    )

    report_path.write_text("\n".join(sections), encoding="utf-8")
    print(f"\nDone! Diagnostics report saved to: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
