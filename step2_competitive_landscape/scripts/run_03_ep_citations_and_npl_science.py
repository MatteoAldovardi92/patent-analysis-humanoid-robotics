"""Step 2 — Run 03: EP Citation Network, `TLS215` Categories, Tchibo Screen & `TLS214` NPL (`T30`).

Implements (`30_patent_citations.ipynb`):
1. Restricts citing applications/publications strictly to `EP` (`appln_auth == "EP"`, `publn_auth == "EP"`)
   to avoid USPTO Duty of Candor super-citer bias, while allowing cited prior art from any office worldwide.
2. Collects backward citations across ALL publication stages (`A1`, `A2`, `A3`, `B1`, `B2`...) and takes
   the application-level set union (`citing_appln_id`, `cited_pat_publn_id`), filtering artificial IDs `< 900_000_001`.
3. Joins `TLS215_CITN_CATEG` on all 3 composite keys `(pat_publn_id, citn_replenished, citn_id)` after
   exploding/deduplicating claim-group category letters (`X`, `I`, `Y`, `A`, `D`, `P`, `E`).
4. Builds the `APP`-only inter-firm citation network (`SAME_GROUP` via `config/groups_map.yaml`) and screens
   ALL sector firms for **"The Tchibo Anomaly"** (`is_cited_by_the_others >= min` & `cites_the_others / in <= max`).
5. Computes forward EP citations, 3-char `cpc3` technological diffusion, and `days_to_first_citation` (`< 0` cleaned).
6. Extracts `TLS214_NPL_PUBLN` (`cited_npl_publn_id != "0"` text filter!) with 3-stage year parsing and
   computes cohort median Science-to-Patent lag $\\Delta t_{\\text{science}}$.

Outputs (`step2_competitive_landscape/outputs/run_03_citations_npl/<env>/`):
    - citn_origin_and_category_summary.csv
    - inter_firm_app_citation_balance.csv
    - inter_firm_app_flows.csv
    - tchibo_anomaly_upstream_specialists.csv
    - forward_citation_lag_by_year.csv
    - npl_science_lag_by_year.csv
    - fig_03_inter_firm_citation_balance.png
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

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_GROUPS_MAP,
    DEFAULT_PIPELINE_CONFIG,
    DEFAULT_SECTOR_CONFIG,
    POLITO_COLORS,
    STEP2_DIR,
    ensure_step_run_dir,
    load_groups_map,
    load_pipeline_config,
    load_sector_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.common.tip_helpers import connect_patstat, patstat_models, query_in_chunks, resolve_sector_cohort
from src.step2.competitive_metrics import (
    build_inter_firm_citation_balance,
    deduplicate_tls215_categories,
    extract_npl_years_and_lags,
    harmonize_name,
)


def plot_firm_citation_balance(balance_df: pd.DataFrame, out_path: Path) -> str:
    """Horizontal stacked/grouped bar chart of Top-Firm `APP` Citation Balance (`T30 [cell 31]`)."""
    from matplotlib.ticker import MaxNLocator

    sub = balance_df.copy()
    if not sub.empty:
        nonzero = sub[
            (sub["is_cited_by_the_others"] + sub["cites_the_others"] + sub["self_citations"]) > 0
        ]
        if not nonzero.empty:
            sub = nonzero
        sub = sub.iloc[::-1]

    fig_h = max(3.6, min(6.0, 0.55 * max(len(sub), 1) + 1.8))
    fig, ax = plt.subplots(figsize=(10.2, fig_h))
    if not sub.empty:
        y = np.arange(len(sub))
        h = 0.27
        ax.barh(y + h, sub["is_cited_by_the_others"], height=h, color=POLITO_COLORS["orange"], label="Is cited by others (Knowledge Source)")
        ax.barh(y, sub["cites_the_others"], height=h, color=POLITO_COLORS["blue"], label="Cites others (Follower / Integrator)")
        ax.barh(y - h, sub["self_citations"], height=h, color=POLITO_COLORS["navy"], label="Self-citations (Internal Accumulation)")
        ax.set_yticks(y)
        ax.set_yticklabels([str(f)[:32] for f in sub["firm"]], fontsize=9.0)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_xlabel("Applicant-Given (APP) Citations Among Top Sector Firms")
        ax.set_title("Inter-Firm Knowledge Flow Balance (EP Citing Applications — Active Firms)", fontweight="bold")
        ax.legend(frameon=False, fontsize=8.5, loc="lower right")
        ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 2 Run 03: EP citation network, TLS215 & TLS214 NPL.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment (PROD strongly recommended).")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--groups-map", default=str(DEFAULT_GROUPS_MAP), help="Path to config/groups_map.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute network & Tchibo screen from cached CSVs.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    groups_map = load_groups_map(args.groups_map)

    s1, s2 = pipe_cfg["step1"], pipe_cfg["step2"]
    year_min, last_complete = int(s1["year_min"]), int(s1["last_complete_year"])
    method = str(s2.get("name_cleaning_method", "cleanco"))
    top_n = int(s2.get("top_n_firms", 20))
    origins = [str(o) for o in s2.get("flow_origins", ["APP"])]
    tchibo_min = int(s2.get("tchibo_min_cited_by_others", 3))
    tchibo_ratio = float(s2.get("tchibo_max_out_to_in_ratio", 0.25))
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP2_DIR, "run_03_citations_npl", env=env)
    ep_cache = out_dir / "raw_ep_sector_apps.csv"
    back_cache = out_dir / "raw_ep_backward_citations.csv"
    fwd_cache = out_dir / "raw_ep_forward_citations.csv"
    npl_cache = out_dir / "raw_ep_npl_citations.csv"

    if args.from_cache and ep_cache.exists() and back_cache.exists():
        ep_df = pd.read_csv(ep_cache)
        back_df = pd.read_csv(back_cache)
        fwd_df = pd.read_csv(fwd_cache) if fwd_cache.exists() else pd.DataFrame()
        npl_raw_df = pd.read_csv(npl_cache) if npl_cache.exists() else pd.DataFrame()
    else:
        print(f"[Step 2 Run 03] Connecting to PATSTAT ({env}) ...")
        patstat, db = connect_patstat(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()

        models = patstat_models()
        TLS201, TLS206, TLS207 = models["TLS201_APPLN"], models["TLS206_PERSON"], models["TLS207_PERS_APPLN"]
        TLS211, TLS212 = models["TLS211_PAT_PUBLN"], models["TLS212_CITATION"]
        TLS214, TLS215 = models["TLS214_NPL_PUBLN"], models["TLS215_CITN_CATEG"]

        # 1. Sector EP applications (`appln_auth == "EP"`, `T30 [cell 6, 10]`)
        def _q_ep(chunk: list[int]):
            conds = [
                TLS201.appln_id < 900_000_000,
                TLS201.appln_auth == "EP",
                TLS201.appln_filing_year.between(year_min, last_complete),
                TLS201.docdb_family_id.in_(chunk),
            ]
            if strict_pi:
                conds.append(TLS201.ipr_type == "PI")
            return db.query(
                TLS201.appln_id,
                TLS201.docdb_family_id,
                TLS201.appln_filing_date,
                TLS201.appln_filing_year,
                TLS201.granted,
            ).filter(*conds)

        ep_df = query_in_chunks(patstat, fam_ids, _q_ep, chunk_size=2500)
        if not ep_df.empty:
            ep_ids = ep_df["appln_id"].astype(int).tolist()

            def _q_owner(chunk: list[int]):
                return (
                    db.query(TLS207.appln_id, TLS206.psn_name, TLS206.person_ctry_code, TLS207.applt_seq_nr)
                    .join(TLS206, TLS206.person_id == TLS207.person_id)
                    .filter(TLS207.appln_id.in_(chunk), TLS207.applt_seq_nr > 0)
                )

            own_df = query_in_chunks(patstat, ep_ids, _q_owner, chunk_size=2500)
            if not own_df.empty:
                first_own = own_df.sort_values(["appln_id", "applt_seq_nr"]).drop_duplicates("appln_id")
                ep_df = ep_df.merge(first_own[["appln_id", "psn_name", "person_ctry_code"]], on="appln_id", how="left")
            else:
                ep_df["psn_name"] = "UNKNOWN"
                ep_df["person_ctry_code"] = ""

            # 2. All publications of sector EP applications (`TLS211_PAT_PUBLN`)
            pubs_df = query_in_chunks(
                patstat,
                ep_ids,
                lambda ch: db.query(TLS211.pat_publn_id, TLS211.appln_id, TLS211.publn_kind, TLS211.publn_date).filter(TLS211.appln_id.in_(ch)),
                chunk_size=2500,
            )
            pub_ids = pubs_df["pat_publn_id"].astype(int).unique().tolist() if not pubs_df.empty else []

            # 3. Two-step backward patent citations + 3-key `TLS215_CITN_CATEG` (`T30 [cell 15, 34]`)
            back_raw = query_in_chunks(
                patstat,
                pub_ids,
                lambda ch: (
                    db.query(
                        TLS211.appln_id.label("citing_appln_id"),
                        TLS212.pat_publn_id,
                        TLS212.citn_replenished,
                        TLS212.citn_id,
                        TLS212.citn_origin,
                        TLS212.cited_pat_publn_id,
                    )
                    .join(TLS212, TLS212.pat_publn_id == TLS211.pat_publn_id)
                    .filter(
                        TLS211.pat_publn_id.in_(ch),
                        TLS212.cited_pat_publn_id > 0,
                        TLS212.cited_pat_publn_id < 900_000_001,
                    )
                    .distinct()
                ),
                chunk_size=2500,
            )
            if not back_raw.empty:
                cited_pub_ids = back_raw["cited_pat_publn_id"].astype(int).unique().tolist()
                cited_meta = query_in_chunks(
                    patstat,
                    cited_pub_ids,
                    lambda ch: db.query(
                        TLS211.pat_publn_id.label("cited_pat_publn_id"),
                        TLS211.publn_auth.label("cited_auth"),
                        TLS211.publn_date.label("cited_date"),
                        TLS211.appln_id.label("cited_appln_id"),
                    ).filter(TLS211.pat_publn_id.in_(ch)),
                    chunk_size=2500,
                )
                back_df = back_raw.merge(cited_meta, on="cited_pat_publn_id", how="left")

                categ_raw = query_in_chunks(
                    patstat,
                    pub_ids,
                    lambda ch: db.query(
                        TLS215.pat_publn_id,
                        TLS215.citn_replenished,
                        TLS215.citn_id,
                        TLS215.citn_categ,
                    ).filter(TLS215.pat_publn_id.in_(ch)),
                    chunk_size=2500,
                )
                letters_df = deduplicate_tls215_categories(categ_raw)
                back_df = back_df.merge(letters_df, on=["pat_publn_id", "citn_replenished", "citn_id"], how="left")
            else:
                back_df = pd.DataFrame()

            # 4. Forward EP citations (`T30 [cell 36]`)
            fwd_raw = query_in_chunks(
                patstat,
                pub_ids,
                lambda ch: db.query(
                    TLS212.pat_publn_id.label("citing_pat_publn_id"),
                    TLS212.cited_pat_publn_id,
                    TLS212.citn_origin,
                ).filter(TLS212.cited_pat_publn_id.in_(ch)),
                chunk_size=2500,
            )
            if not fwd_raw.empty:
                citing_p_ids = fwd_raw["citing_pat_publn_id"].astype(int).unique().tolist()
                citing_ep_meta = query_in_chunks(
                    patstat,
                    citing_p_ids,
                    lambda ch: db.query(
                        TLS211.pat_publn_id.label("citing_pat_publn_id"),
                        TLS211.appln_id.label("citing_appln_id"),
                        TLS211.publn_date.label("citing_date"),
                    ).filter(TLS211.pat_publn_id.in_(ch), TLS211.publn_auth == "EP"),
                    chunk_size=2500,
                )
                fwd_df = fwd_raw.merge(citing_ep_meta, on="citing_pat_publn_id", how="inner")
                pub_to_app = pubs_df.set_index("pat_publn_id")["appln_id"]
                fwd_df["cited_appln_id"] = fwd_df["cited_pat_publn_id"].map(pub_to_app)
                fwd_df = fwd_df[fwd_df["citing_appln_id"] != fwd_df["cited_appln_id"]].reset_index(drop=True)
            else:
                fwd_df = pd.DataFrame()

            # 5. Non-Patent Literature (`TLS214_NPL_PUBLN`, `cited_npl_publn_id != "0"` text rule! `T30 [cell 43]`)
            npl_raw_df = query_in_chunks(
                patstat,
                pub_ids,
                lambda ch: (
                    db.query(
                        TLS211.appln_id.label("citing_appln_id"),
                        TLS212.citn_origin,
                        TLS214.npl_publn_id,
                        TLS214.npl_type,
                        TLS214.npl_doi,
                        TLS214.npl_publn_date,
                        TLS214.npl_biblio,
                    )
                    .join(TLS212, TLS212.pat_publn_id == TLS211.pat_publn_id)
                    .join(TLS214, TLS214.npl_publn_id == TLS212.cited_npl_publn_id)
                    .filter(TLS211.pat_publn_id.in_(ch), TLS212.cited_npl_publn_id != "0")
                    .distinct()
                ),
                chunk_size=2500,
            )
        else:
            back_df, fwd_df, npl_raw_df = pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

        ep_df.to_csv(ep_cache, index=False)
        back_df.to_csv(back_cache, index=False)
        fwd_df.to_csv(fwd_cache, index=False)
        npl_raw_df.to_csv(npl_cache, index=False)

    # Apply harmonized corporate `firm` mapping
    if not ep_df.empty:
        ep_df["firm"] = ep_df["psn_name"].fillna("UNKNOWN").map(lambda n: harmonize_name(n, method=method, groups_map=groups_map))

    # 1. Origin & Category Summary
    if not back_df.empty:
        back_df["x_or_y"] = back_df["letters"].fillna("").astype(str).str.contains("[XIY]", regex=True)
        orig_summary = (
            back_df.groupby("citn_origin", as_index=False)
            .agg(
                citation_rows=("cited_pat_publn_id", "count"),
                with_xi_or_y=("x_or_y", "sum"),
            )
            .sort_values("citation_rows", ascending=False)
        )
        orig_summary["share_pct"] = (100.0 * orig_summary["citation_rows"] / max(len(back_df), 1)).round(2)
    else:
        orig_summary = pd.DataFrame(columns=["citn_origin", "citation_rows", "with_xi_or_y", "share_pct"])

    # 2. Inter-Firm `APP` Network & Tchibo Anomaly Screen
    balance_df, flows_df, tchibo_df = build_inter_firm_citation_balance(
        ep_df,
        back_df,
        top_n=top_n,
        origins=origins,
        tchibo_min_in=tchibo_min,
        tchibo_max_out_ratio=tchibo_ratio,
    )

    # 3. Forward Citation Lag (`days_to_first_citation`, `T30 [cell 41]`)
    if not ep_df.empty and not fwd_df.empty:
        fwd_df["citing_date_dt"] = pd.to_datetime(fwd_df["citing_date"], errors="coerce")
        first_cit = fwd_df.groupby("cited_appln_id")["citing_date_dt"].min().rename("first_citation")
        lag_df = ep_df.drop_duplicates("appln_id").set_index("appln_id")[["appln_filing_date", "appln_filing_year"]].join(first_cit, how="left")
        lag_df["filing_dt"] = pd.to_datetime(lag_df["appln_filing_date"], errors="coerce")
        lag_df["days_to_first_citation"] = (lag_df["first_citation"] - lag_df["filing_dt"]).dt.days
        lag_df.loc[lag_df["days_to_first_citation"] < 0, "days_to_first_citation"] = np.nan
        fwd_lag_yr = (
            lag_df.groupby("appln_filing_year")
            .agg(
                ep_applications=("filing_dt", "size"),
                share_cited_pct=("first_citation", lambda s: round(100.0 * s.notna().mean(), 2)),
                mean_days_to_first=("days_to_first_citation", "mean"),
                median_days_to_first=("days_to_first_citation", "median"),
            )
            .reset_index()
            .round(1)
        )
    else:
        fwd_lag_yr = pd.DataFrame(columns=["appln_filing_year", "ep_applications", "share_cited_pct", "mean_days_to_first", "median_days_to_first"])

    # 4. NPL Science Linkages (`TLS214`)
    npl_parsed_df, npl_yr_df = extract_npl_years_and_lags(npl_raw_df, ep_df)

    orig_out = out_dir / "citn_origin_and_category_summary.csv"
    bal_out = out_dir / "inter_firm_app_citation_balance.csv"
    flw_out = out_dir / "inter_firm_app_flows.csv"
    tch_out = out_dir / "tchibo_anomaly_upstream_specialists.csv"
    fwd_out = out_dir / "forward_citation_lag_by_year.csv"
    npl_out = out_dir / "npl_science_lag_by_year.csv"

    orig_summary.to_csv(orig_out, index=False)
    balance_df.to_csv(bal_out, index=False)
    flows_df.to_csv(flw_out, index=False)
    tchibo_df.to_csv(tch_out, index=False)
    fwd_lag_yr.to_csv(fwd_out, index=False)
    npl_yr_df.to_csv(npl_out, index=False)

    fig3_rel = plot_firm_citation_balance(balance_df, out_dir / "fig_03_inter_firm_citation_balance.png")

    n_ep = int(ep_df["appln_id"].nunique()) if not ep_df.empty else 0
    n_npl_apps = int(npl_parsed_df["citing_appln_id"].nunique()) if not npl_parsed_df.empty else 0
    write_step_feedback_packet(
        STEP2_DIR,
        out_dir,
        run_id=f"STEP2-RUN03-{env}",
        script="step2_competitive_landscape/scripts/run_03_ep_citations_and_npl_science.py",
        env=env,
        parameters={
            "citing_office_control": "EP",
            "flow_origins": origins,
            "tchibo_min_cited_by_others": tchibo_min,
            "tchibo_max_out_to_in_ratio": tchibo_ratio,
        },
        metrics={
            "ep_sector_applications": n_ep,
            "deduplicated_backward_pairs": int(back_df.drop_duplicates(["citing_appln_id", "cited_pat_publn_id"]).shape[0]) if not back_df.empty else 0,
            "inter_firm_app_edges": int(flows_df["citations"].sum()) if not flows_df.empty else 0,
            "tchibo_anomaly_candidates": len(tchibo_df),
            "ep_share_citing_npl_pct": round(100.0 * n_npl_apps / max(n_ep, 1), 2),
        },
        artifacts=[
            str(orig_out.relative_to(PROJECT_ROOT)),
            str(bal_out.relative_to(PROJECT_ROOT)),
            str(flw_out.relative_to(PROJECT_ROOT)),
            str(tch_out.relative_to(PROJECT_ROOT)),
            str(fwd_out.relative_to(PROJECT_ROOT)),
            str(npl_out.relative_to(PROJECT_ROOT)),
            fig3_rel,
        ],
        tables=[
            ("Citation Origins & `X/I/Y` Category Counts (`EP` Citing Applications)", orig_summary, 10),
            ("Top Sector Firms: `APP` Citation Balance & Structural Role", balance_df, 20),
            ("Upstream Knowledge Sources ('Tchibo Anomaly' Candidates)", tchibo_df, 15),
            ("NPL Science Reliance & Median Lag by Year (`TLS214`)", npl_yr_df.tail(12), 12),
        ],
        decision_questions=[
            "Inspect `tchibo_anomaly_upstream_specialists.csv` for hidden actuator/sensor/control component suppliers.",
            "Verify whether self-citations dominate core hubs and check `npl_science_lag_by_year.csv` for science-push speed.",
            "Proceed to Step 2 Run 04 (`make step2-run04 ENV=PROD`) for JTH (1993) NUTS-3 Spatial Spillovers.",
        ],
        report_filename=f"run_03_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
