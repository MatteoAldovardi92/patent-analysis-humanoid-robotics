"""Step 3 — Run 02: Clarivate 4D Present Value Score (`mean` & `rrf`) + LOO Sensitivity Audit (`T40`).

Implements Tutorial 4 (`40_present_value_score.ipynb [cell 15-74]`):
1. **Volume**: Sectoral family share in `WINDOW` (denominator = ALL sector families in `WINDOW`) +
   split-window percentage-point momentum `volume_change`.
2. **Influence**: 5-year cohort-normalized family forward citations (`TLS228_DOCDB_FAM_CITN` with
   completeness mask `first_publn_year + 5 <= LAST_YEAR`), 3yr/7yr checks, `EP` `applicant_share`,
   and `TLS215` top-10% Category `X|I` `blocking_share` & `share_of_sector_blocking`.
3. **Success**: Firm `EP` grant rate (`success`, with fallback to cross-office `family_success` for
   firms without direct EP applications in `WINDOW`!) + cross-office `family_success` strictly
   excluding `WO` and national translations `T`.
4. **Globalization**: Mean distinct national offices (`appln_auth != 'WO'` & `appln_kind != 'T'`),
   `TLS231` validated EPC member states (`PGFP`, `VSFP`, `PG25` `NON-PAYMENT` only!), and
   `{CN, EP, JP, US}` `quadrilateral_share`.
5. **Dual Aggregation & LOO Robustness**: Scores firms via both Compensatory Ratio-to-Mean (`mean`)
   and Reciprocal Rank Fusion (`rrf`), and runs the full Leave-One-Out (`LOO`) Spearman $r_s$ suite.

Outputs (`step3_present_valuation/outputs/run_02_present_score/<env>/`):
    - clarivate_4d_present_scores.csv
    - present_score_refinements_extras.csv
    - loo_and_weight_sensitivity_spearman.csv
    - fig_02_present_score_mean_vs_rrf.png
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_GROUPS_MAP,
    DEFAULT_PIPELINE_CONFIG,
    DEFAULT_SECTOR_CONFIG,
    POLITO_COLORS,
    STEP3_DIR,
    ensure_step_run_dir,
    load_groups_map,
    load_pipeline_config,
    load_sector_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.common.tip_helpers import connect_patstat, patstat_models, query_in_chunks, resolve_sector_cohort, sa_primitives
from src.step2.competitive_metrics import filter_corporate_owners
from src.step3.valuation_metrics import (
    combine_scores,
    compute_national_family_metrics,
    flag_xi_blocking_families,
    forward_citations_with_completeness,
    normalise_by_cohort,
    parse_tls231_validated_ep_states,
    run_present_score_sensitivity_suite,
)


def _short_firm_label(name: str, max_len: int = 24) -> str:
    """Shorten long corporate names cleanly at word boundaries for figure labels."""
    s = str(name).strip()
    if len(s) <= max_len:
        return s
    words = s.split()
    out: list[str] = []
    for w in words:
        if out and len(" ".join(out + [w])) > max_len:
            break
        out.append(w)
    res = " ".join(out) if out else s[:max_len]
    return res.rstrip(" /-,")


def plot_mean_vs_rrf(scores_df: pd.DataFrame, out_path: Path) -> str:
    """Plot separated-scale comparison of Engine B (`rrf`, bounded <=100) vs. Engine A (`mean`, unbounded) & Rank Scatter."""
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.2), gridspec_kw={"width_ratios": [1.10, 1.00, 1.15]})
    if not scores_df.empty:
        sub = scores_df.sort_values("present_score_rrf", ascending=True)
        y = np.arange(len(sub))
        firm_labels = [_short_firm_label(f, 24) for f in sub["firm"]]

        # Panel A: Engine B — RRF (bounded [0, 100], 100 = Rank #1 on all 4D)
        axes[0].barh(y, sub["present_score_rrf"], height=0.62, color=POLITO_COLORS["navy"], alpha=0.90)
        axes[0].axvline(100.0, ls="--", lw=1.0, color=POLITO_COLORS["grey"], label="Rank #1 ceiling (100)")
        for yi, val in zip(y, sub["present_score_rrf"]):
            axes[0].text(float(val) + 1.5, yi, f"{val:.1f}", va="center", ha="left", fontsize=8.0, color=POLITO_COLORS["navy"])
        axes[0].set_yticks(y)
        axes[0].set_yticklabels(firm_labels, fontsize=8.5)
        axes[0].set_xlim(0, 114)
        axes[0].set_xlabel("RRF Score (Bounded 0-100; 100 = Rank #1)")
        axes[0].set_title("Engine B: RRF (Balanced Quality)", fontweight="bold")
        axes[0].legend(frameon=False, fontsize=7.8, loc="lower right")
        axes[0].grid(axis="x", alpha=0.25)

        # Panel B: Engine A — Ratio-to-Mean (unbounded; 100 = Panel Average)
        max_mean = max(float(sub["present_score_mean"].max()), 120.0)
        axes[1].barh(y, sub["present_score_mean"], height=0.62, color=POLITO_COLORS["orange"], alpha=0.90)
        axes[1].axvline(100.0, ls="--", lw=1.2, color=POLITO_COLORS["navy"], label="Panel Avg (100)")
        for yi, val in zip(y, sub["present_score_mean"]):
            axes[1].text(float(val) + max_mean * 0.018, yi, f"{val:.1f}", va="center", ha="left", fontsize=8.0, color="#8B3A00")
        axes[1].set_yticks(y)
        axes[1].set_yticklabels([])
        axes[1].set_xlim(0, max_mean * 1.18)
        axes[1].set_xlabel("Ratio-to-Mean Score (Unbounded; 100 = Avg)")
        axes[1].set_title("Engine A: Ratio-to-Mean (Scale Outliers)", fontweight="bold")
        axes[1].legend(frameon=False, fontsize=7.8, loc="lower right")
        axes[1].grid(axis="x", alpha=0.25)

        # Panel C: Rank Concordance Scatter
        rho_val = float(scores_df["present_score_mean"].corr(scores_df["present_score_rrf"], method="spearman"))
        axes[2].scatter(scores_df["rank_mean"], scores_df["rank_rrf"], s=75, color=POLITO_COLORS["blue"], alpha=0.88, zorder=3)
        m_rk = max(int(scores_df["rank_mean"].max()), 2)
        axes[2].plot([1, m_rk], [1, m_rk], ls="--", color=POLITO_COLORS["grey"], lw=1.0, zorder=1)
        for _, r in scores_df.iterrows():
            rk_m = int(r["rank_mean"])
            rk_r = int(r["rank_rrf"])
            lbl = _short_firm_label(str(r["firm"]), 22)
            if rk_m <= 2 and rk_r > rk_m:
                dx, dy, ha, va = (-8, -5, "right", "top")
            elif rk_m <= 2:
                dx, dy, ha, va = (-8, 2, "right", "center")
            elif rk_r < rk_m:
                dx, dy, ha, va = (-8, 4, "right", "bottom")
            else:
                dx, dy, ha, va = (8, -5, "left", "top")
            axes[2].annotate(
                lbl,
                (r["rank_mean"], r["rank_rrf"]),
                xytext=(dx, dy),
                textcoords="offset points",
                ha=ha,
                va=va,
                fontsize=7.8,
            )
        axes[2].set_xlim(m_rk + 0.55, 0.45)
        axes[2].set_ylim(m_rk + 0.55, 0.45)
        axes[2].set_xlabel("Rank under Engine A (Ratio-to-Mean)")
        axes[2].set_ylabel("Rank under Engine B (RRF)")
        rho_txt = f"r_s = {rho_val:.3f}" if pd.notna(rho_val) else "Rank Comparison"
        axes[2].set_title(f"Rank Concordance ({rho_txt})", fontweight="bold")
        axes[2].grid(alpha=0.25)
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 3 Run 02: Clarivate 4D Present Score & LOO audit.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--groups-map", default=str(DEFAULT_GROUPS_MAP), help="Path to config/groups_map.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute scores & LOO sensitivity from cached CSVs.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    groups_map = load_groups_map(args.groups_map)

    s2, s3 = pipe_cfg["step2"], pipe_cfg["step3"]
    name_method = str(s2.get("name_cleaning_method", "cleanco"))
    win = tuple(int(x) for x in s3["present_window"])
    last_yr = int(s3.get("last_citation_year", 2025))
    min_fams = 2 if env == "TEST" else int(s3.get("min_families", 10))
    max_firms = int(s3.get("max_scored_firms", 25))
    cit_w = int(s3.get("citation_window_years", 5))
    top_share = float(s3.get("blocking_top_share", 0.10))
    cohort_keys = [str(k) for k in s3.get("cohort_keys", ["cpc4", "priority_year"])]
    quad_offices = [str(o) for o in s3.get("quadrilateral_offices", ["CN", "EP", "JP", "US"])]
    weights = {str(k): float(v) for k, v in s3["clarivate_weights"].items()}
    prim_method = str(s3.get("primary_aggregation_method", "rrf"))
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP3_DIR, "run_02_present_score", env=env)
    fams_cache = out_dir / "raw_window_families.csv"
    members_cache = out_dir / "raw_window_members.csv"
    owners_cache = out_dir / "raw_window_owners.csv"
    fcit_cache = out_dir / "raw_tls228_fcit.csv"
    xi_cache = out_dir / "raw_xi_citations.csv"
    app_cit_cache = out_dir / "raw_ep_cit_origins.csv"
    tls231_cache = out_dir / "raw_tls231_events.csv"

    if args.from_cache and fams_cache.exists() and members_cache.exists() and owners_cache.exists():
        fams_df = pd.read_csv(fams_cache)
        members_df = pd.read_csv(members_cache)
        owners_df = pd.read_csv(owners_cache)
        fcit_df = pd.read_csv(fcit_cache) if fcit_cache.exists() else pd.DataFrame()
        xi_df = pd.read_csv(xi_cache) if xi_cache.exists() else pd.DataFrame()
        app_cit_df = pd.read_csv(app_cit_cache) if app_cit_cache.exists() else pd.DataFrame()
        tls231_df = pd.read_csv(tls231_cache) if tls231_cache.exists() else pd.DataFrame()
    else:
        print(f"[Step 3 Run 02] Connecting to PATSTAT ({env}) for Clarivate 4D extraction ...")
        patstat, db = connect_patstat(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        all_fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()

        _, _, _, func, _, _, _ = sa_primitives()
        models = patstat_models()
        TLS201, TLS206, TLS207 = models["TLS201_APPLN"], models["TLS206_PERSON"], models["TLS207_PERS_APPLN"]
        TLS211, TLS212, TLS215 = models["TLS211_PAT_PUBLN"], models["TLS212_CITATION"], models["TLS215_CITN_CATEG"]
        TLS224, TLS228, TLS231 = models["TLS224_APPLN_CPC"], models["TLS228_DOCDB_FAM_CITN"], models["TLS231_INPADOC_LEGAL_EVENT"]

        # 1. All family members & window filter
        members_all = query_in_chunks(
            patstat,
            all_fam_ids,
            lambda ch: db.query(
                TLS201.appln_id,
                TLS201.docdb_family_id,
                TLS201.appln_auth,
                TLS201.appln_kind,
                TLS201.earliest_filing_year,
                TLS201.earliest_publn_year,
                TLS201.granted,
            ).filter(
                TLS201.appln_id < 900_000_000,
                TLS201.ipr_type == "PI" if strict_pi else True,
                TLS201.docdb_family_id.in_(ch),
            ),
            chunk_size=2500,
        )
        valid_yr = members_all[members_all["earliest_filing_year"] < 9999]
        fam_prio = valid_yr.groupby("docdb_family_id")["earliest_filing_year"].min()
        valid_pub = members_all[members_all["earliest_publn_year"] < 9999]
        fam_pub = valid_pub.groupby("docdb_family_id")["earliest_publn_year"].min()

        fams_df = pd.DataFrame({"docdb_family_id": fam_prio.index, "priority_year": fam_prio.values})
        fams_df["first_publn_year"] = fams_df["docdb_family_id"].map(fam_pub)
        fams_df = fams_df[fams_df["priority_year"].between(win[0], win[1])].reset_index(drop=True)
        win_fam_ids = fams_df["docdb_family_id"].astype(int).tolist()

        members_df = members_all[members_all["docdb_family_id"].isin(win_fam_ids)].reset_index(drop=True)

        # Modal `cpc4` per family (`T40 [cell 5]`)
        cpc_rows = query_in_chunks(
            patstat,
            win_fam_ids,
            lambda ch: (
                db.query(
                    TLS201.docdb_family_id,
                    func.substr(func.replace(TLS224.cpc_class_symbol, " ", ""), 1, 4).label("cpc4"),
                )
                .join(TLS224, TLS201.appln_id == TLS224.appln_id)
                .filter(TLS201.appln_id < 900_000_000, TLS201.docdb_family_id.in_(ch))
            ),
            chunk_size=2500,
        )
        if not cpc_rows.empty:
            modal_cpc4 = cpc_rows.groupby("docdb_family_id")["cpc4"].agg(lambda s: s.value_counts().index[0])
            fams_df["cpc4"] = fams_df["docdb_family_id"].map(modal_cpc4).fillna("B25J")
        else:
            fams_df["cpc4"] = "B25J"

        # 2. Corporate owners in window
        owners_df = query_in_chunks(
            patstat,
            win_fam_ids,
            lambda ch: (
                db.query(TLS201.docdb_family_id, TLS206.psn_name, TLS206.psn_sector)
                .join(TLS207, TLS207.appln_id == TLS201.appln_id)
                .join(TLS206, TLS206.person_id == TLS207.person_id)
                .filter(TLS201.appln_id < 900_000_000, TLS207.applt_seq_nr > 0, TLS201.docdb_family_id.in_(ch))
                .distinct()
            ),
            chunk_size=2500,
        )

        # 3. `TLS228_DOCDB_FAM_CITN` family forward citations + citing publication years (`T40 [cell 22]`)
        fcit_raw = query_in_chunks(
            patstat,
            win_fam_ids,
            lambda ch: db.query(
                TLS228.docdb_family_id.label("citing_family"),
                TLS228.cited_docdb_family_id.label("cited_family"),
            ).filter(TLS228.cited_docdb_family_id.in_(ch)),
            chunk_size=2500,
        )
        if not fcit_raw.empty:
            fcit_raw = fcit_raw[fcit_raw["citing_family"] != fcit_raw["cited_family"]].drop_duplicates()
            citing_fams = fcit_raw["citing_family"].astype(int).unique().tolist()
            citing_pub = query_in_chunks(
                patstat,
                citing_fams,
                lambda ch: (
                    db.query(
                        TLS201.docdb_family_id.label("citing_family"),
                        func.min(TLS201.earliest_publn_year).label("citing_publn_year"),
                    )
                    .filter(TLS201.appln_id < 900_000_000, TLS201.earliest_publn_year < 9999, TLS201.docdb_family_id.in_(ch))
                    .group_by(TLS201.docdb_family_id)
                ),
                chunk_size=2500,
            )
            fcit_df = fcit_raw.merge(citing_pub, on="citing_family", how="inner")
            fcit_df = fcit_df.merge(
                fams_df[["docdb_family_id", "first_publn_year"]].rename(columns={"docdb_family_id": "cited_family"}),
                on="cited_family",
                how="inner",
            )
            fcit_df["lag"] = fcit_df["citing_publn_year"] - fcit_df["first_publn_year"]
        else:
            fcit_df = pd.DataFrame()

        # 4. `TLS211` -> `TLS212` -> `TLS215` for `applicant_share` (`EP` citing) and `X|I` blocking (`T40 [cell 30-32]`)
        win_app_ids = members_df["appln_id"].astype(int).unique().tolist()
        win_pubs = query_in_chunks(
            patstat,
            win_app_ids,
            lambda ch: db.query(TLS211.pat_publn_id, TLS211.appln_id).filter(TLS211.appln_id.in_(ch)),
            chunk_size=2500,
        )
        pub_to_fam = win_pubs.merge(members_df[["appln_id", "docdb_family_id"]], on="appln_id").set_index("pat_publn_id")["docdb_family_id"]
        win_pub_ids = win_pubs["pat_publn_id"].astype(int).unique().tolist() if not win_pubs.empty else []

        cit_pubs = query_in_chunks(
            patstat,
            win_pub_ids,
            lambda ch: db.query(
                TLS212.pat_publn_id.label("citing_publn"),
                TLS212.citn_replenished,
                TLS212.citn_id,
                TLS212.citn_origin,
                TLS212.cited_pat_publn_id,
            ).filter(TLS212.cited_pat_publn_id.in_(ch)),
            chunk_size=2500,
        )
        if not cit_pubs.empty:
            cit_pubs["cited_family"] = cit_pubs["cited_pat_publn_id"].map(pub_to_fam)
            citing_pub_ids = cit_pubs["citing_publn"].astype(int).unique().tolist()
            citing_meta = query_in_chunks(
                patstat,
                citing_pub_ids,
                lambda ch: (
                    db.query(
                        TLS211.pat_publn_id.label("citing_publn"),
                        TLS211.publn_auth.label("citing_office"),
                        TLS201.docdb_family_id.label("citing_family"),
                    )
                    .join(TLS201, TLS201.appln_id == TLS211.appln_id)
                    .filter(TLS211.pat_publn_id.in_(ch), TLS201.appln_id < 900_000_000)
                ),
                chunk_size=2500,
            )
            cit_full = cit_pubs.merge(citing_meta, on="citing_publn", how="inner")
            cit_full = cit_full[cit_full["citing_family"] != cit_full["cited_family"]]

            app_cit_df = cit_full[cit_full["citing_office"] == "EP"][["citing_family", "cited_family", "citn_origin"]].drop_duplicates()

            categ_rows = query_in_chunks(
                patstat,
                citing_pub_ids,
                lambda ch: db.query(
                    TLS215.pat_publn_id.label("citing_publn"),
                    TLS215.citn_replenished,
                    TLS215.citn_id,
                    TLS215.citn_categ,
                ).filter(TLS215.pat_publn_id.in_(ch)),
                chunk_size=2500,
            )
            if not categ_rows.empty:
                xi_keys = categ_rows[categ_rows["citn_categ"].fillna("").str.contains("X|I", regex=True)][
                    ["citing_publn", "citn_replenished", "citn_id"]
                ].drop_duplicates()
                xi_df = cit_full.merge(xi_keys, on=["citing_publn", "citn_replenished", "citn_id"], how="inner")[
                    ["citing_family", "cited_family"]
                ].drop_duplicates()
            else:
                xi_df = pd.DataFrame()
        else:
            app_cit_df, xi_df = pd.DataFrame(), pd.DataFrame()

        # 5. `TLS231_INPADOC_LEGAL_EVENT` for granted EP applications (`T40 [cell 44]`)
        ep_granted_ids = members_df[
            (members_df["appln_auth"] == "EP") & (members_df["granted"] == "Y")
        ]["appln_id"].astype(int).unique().tolist()
        tls231_df = query_in_chunks(
            patstat,
            ep_granted_ids,
            lambda ch: db.query(
                TLS231.appln_id,
                TLS231.event_code,
                TLS231.fee_country,
                TLS231.lapse_country,
                TLS231.lapse_text,
            ).filter(TLS231.appln_id.in_(ch), TLS231.event_code.in_(["PGFP", "VSFP", "PG25"])),
            chunk_size=2500,
        )

        fams_df.to_csv(fams_cache, index=False)
        members_df.to_csv(members_cache, index=False)
        owners_df.to_csv(owners_cache, index=False)
        fcit_df.to_csv(fcit_cache, index=False)
        xi_df.to_csv(xi_cache, index=False)
        app_cit_df.to_csv(app_cit_cache, index=False)
        tls231_df.to_csv(tls231_cache, index=False)

    # Harmonize corporate owners (`COMPANY` + deterministic `unknown` rescue) & select `TOP` panel (`>= min_fams`)
    fam_firm = filter_corporate_owners(owners_df, method=name_method, groups_map=groups_map)

    firm_counts = fam_firm.groupby("firm")["docdb_family_id"].nunique().sort_values(ascending=False)
    top_firms = firm_counts[firm_counts >= min_fams].head(max_firms).index.tolist()
    if not top_firms:
        top_firms = firm_counts.head(max_firms).index.tolist()

    # Family-level indicator columns
    fams_df["fwd3_norm"] = normalise_by_cohort(forward_citations_with_completeness(fams_df, fcit_df, w=3, last_year=last_yr), fams_df, cohort_keys)
    fams_df["fwd5_norm"] = normalise_by_cohort(forward_citations_with_completeness(fams_df, fcit_df, w=cit_w, last_year=last_yr), fams_df, cohort_keys)
    fams_df["fwd7_norm"] = normalise_by_cohort(forward_citations_with_completeness(fams_df, fcit_df, w=7, last_year=last_yr), fams_df, cohort_keys)

    blk_df = flag_xi_blocking_families(fams_df, xi_df, top_share=top_share)
    nat_df = compute_national_family_metrics(members_df, quadrilateral_offices=quad_offices)
    ep_granted_apps = members_df[(members_df["appln_auth"] == "EP") & (members_df["granted"] == "Y")]
    ep_states_df = parse_tls231_validated_ep_states(tls231_df, ep_granted_apps)

    fams_enriched = (
        fams_df.merge(blk_df[["docdb_family_id", "xi_count", "blocking"]], on="docdb_family_id", how="left")
        .merge(nat_df, on="docdb_family_id", how="left")
        .merge(ep_states_df, on="docdb_family_id", how="left")
    )

    # Aggregate 4 basic dimensions & refinements per `TOP` firm
    ff_top = fam_firm[fam_firm["firm"].isin(top_firms)].merge(fams_enriched, on="docdb_family_id", how="inner")
    total_sector_win_fams = max(len(fams_df), 1)
    total_sector_blocking = max(int(fams_enriched["blocking"].fillna(0).sum()), 1)

    mid_yr = (win[0] + win[1]) // 2
    sec_yr_totals = fams_df.groupby("priority_year")["docdb_family_id"].nunique().replace(0, np.nan)

    # EP application grant rate (`T40 [cell 36]`, with cross-office `family_success` fallback for non-EP filers)
    ep_members = members_df[members_df["appln_auth"] == "EP"].merge(fam_firm, on="docdb_family_id", how="inner")
    ep_firm_grant = ep_members.groupby("firm")["granted"].apply(lambda s: (s == "Y").mean())

    # Applicant share at EPO (`T40 [cell 30]`)
    if not app_cit_df.empty:
        ac_firm = app_cit_df.merge(fam_firm, left_on="cited_family", right_on="docdb_family_id", how="inner")
        ac_firm["is_app"] = (ac_firm["citn_origin"].astype(str).str.strip() == "APP").astype(float)
        ac_dedup = ac_firm.drop_duplicates(["firm", "citing_family", "cited_family", "is_app"])
        app_share_by_firm = ac_dedup.groupby("firm")["is_app"].mean()
    else:
        app_share_by_firm = pd.Series(dtype=float)

    basic_rows, extra_rows = [], []
    for f in top_firms:
        sub = ff_top[ff_top["firm"] == f]
        n_f = len(sub)
        vol = n_f / total_sector_win_fams
        inf = float(sub["fwd5_norm"].mean()) if sub["fwd5_norm"].notna().any() else 0.0
        fam_succ = float(sub["family_success"].mean()) if sub["family_success"].notna().any() else 0.0
        ep_succ = float(ep_firm_grant.loc[f]) if f in ep_firm_grant.index and pd.notna(ep_firm_grant.loc[f]) else fam_succ
        glob = float(sub["national_offices"].mean()) if sub["national_offices"].notna().any() else 1.0

        # Split-window `volume_change` (pp)
        f_yr = sub.groupby("priority_year")["docdb_family_id"].nunique()
        yr_shares = (f_yr.reindex(sec_yr_totals.index).fillna(0.0) / sec_yr_totals).fillna(0.0)
        h1 = yr_shares[yr_shares.index <= mid_yr].mean()
        h2 = yr_shares[yr_shares.index > mid_yr].mean()
        vol_chg_pp = 100.0 * (float(h2 or 0.0) - float(h1 or 0.0))

        basic_rows.append(
            {
                "firm": f,
                "families_in_window": n_f,
                "volume": round(vol, 5),
                "influence": round(inf, 4),
                "success": round(ep_succ, 4),
                "globalization": round(glob, 3),
            }
        )
        extra_rows.append(
            {
                "firm": f,
                "volume_change_pp": round(vol_chg_pp, 3),
                "fwd3_norm": round(float(sub["fwd3_norm"].mean()), 4) if sub["fwd3_norm"].notna().any() else np.nan,
                "fwd7_norm": round(float(sub["fwd7_norm"].mean()), 4) if sub["fwd7_norm"].notna().any() else np.nan,
                "applicant_share_ep": round(float(app_share_by_firm.get(f, np.nan)), 4) if f in app_share_by_firm.index else np.nan,
                "blocking_share": round(float(sub["blocking"].fillna(0).mean()), 4),
                "share_of_sector_blocking": round(float(sub["blocking"].fillna(0).sum()) / total_sector_blocking, 4),
                "family_success": round(fam_succ, 4),
                "ep_states": round(float(sub["ep_states"].mean()), 2) if sub["ep_states"].notna().any() else np.nan,
                "quadrilateral_share": round(float(sub["quadrilateral"].fillna(0).mean()), 4),
            }
        )

    firms_4d = pd.DataFrame(basic_rows).set_index("firm")
    extras_df = pd.DataFrame(extra_rows).set_index("firm")

    firms_4d["present_score_mean"] = combine_scores(firms_4d, weights, method="mean")
    firms_4d["rank_mean"] = firms_4d["present_score_mean"].rank(ascending=False, method="min").astype(int)
    firms_4d["present_score_rrf"] = combine_scores(firms_4d, weights, method="rrf")
    firms_4d["rank_rrf"] = firms_4d["present_score_rrf"].rank(ascending=False, method="min").astype(int)
    firms_4d["present_score_primary"] = (
        firms_4d["present_score_rrf"] if prim_method == "rrf" else firms_4d["present_score_mean"]
    )

    sens_df = run_present_score_sensitivity_suite(
        firms_4d[["volume", "influence", "success", "globalization"]],
        extras_df,
        weights,
        method=prim_method,
    )

    scores_reset = firms_4d.sort_values("present_score_primary", ascending=False).reset_index()
    extras_reset = extras_df.reindex(scores_reset["firm"]).reset_index()

    scores_out = out_dir / "clarivate_4d_present_scores.csv"
    extras_out = out_dir / "present_score_refinements_extras.csv"
    sens_out = out_dir / "loo_and_weight_sensitivity_spearman.csv"
    fam_metrics_out = out_dir / "mature_window_family_metrics.csv"

    scores_reset.to_csv(scores_out, index=False)
    extras_reset.to_csv(extras_out, index=False)
    sens_df.to_csv(sens_out, index=False)
    fams_enriched.to_csv(fam_metrics_out, index=False)

    fig2_rel = plot_mean_vs_rrf(scores_reset, out_dir / "fig_02_present_score_mean_vs_rrf.png")

    r_m_rrf, _ = (
        stats.spearmanr(scores_reset["present_score_mean"], scores_reset["present_score_rrf"])
        if len(scores_reset) >= 2
        else (np.nan, np.nan)
    )
    min_loo_r = float(sens_df["spearman_r_vs_baseline"].min()) if not sens_df.empty else np.nan

    write_step_feedback_packet(
        STEP3_DIR,
        out_dir,
        run_id=f"STEP3-RUN02-{env}",
        script="step3_present_valuation/scripts/run_02_clarivate_4d_present_score.py",
        env=env,
        parameters={
            "present_window": list(win),
            "min_families": min_fams,
            "weights": weights,
            "primary_method": prim_method,
        },
        metrics={
            "scored_firms": len(scores_reset),
            "mean_vs_rrf_spearman_r": round(float(r_m_rrf), 4) if pd.notna(r_m_rrf) else None,
            "min_sensitivity_spearman_r": round(min_loo_r, 4) if pd.notna(min_loo_r) else None,
            "sector_blocking_families_flagged": int(fams_enriched["blocking"].fillna(0).sum()),
        },
        artifacts=[
            str(scores_out.relative_to(PROJECT_ROOT)),
            str(extras_out.relative_to(PROJECT_ROOT)),
            str(sens_out.relative_to(PROJECT_ROOT)),
            str(fam_metrics_out.relative_to(PROJECT_ROOT)),
            fig2_rel,
        ],
        tables=[
            ("Clarivate 4D Present Value Leaderboard (`mean` vs `rrf`)", scores_reset, 25),
            ("Refinement Indicators (`blocking_share`, `ep_states`, `quadrilateral_share`)", extras_reset, 25),
            ("Leave-One-Out (`LOO`) & Weight Sensitivity Spearman $r_s$ Suite", sens_df, 12),
        ],
        decision_questions=[
            "Inspect divergences between `rank_mean` (rewards massive volume) and `rank_rrf` (rewards well-rounded quality).",
            "Verify LOO rank stability (`min_sensitivity_spearman_r`) and check high `blocking_share` firms for FTO threats.",
            "Proceed to Step 3 Run 03 (`make step3-run03 ENV=PROD`) for Mature 22 Patent Quality Indicators & PoliTo-Leonardo Profiles.",
        ],
        report_filename=f"run_02_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
