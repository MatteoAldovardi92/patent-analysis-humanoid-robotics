"""Step 3 — Run 03: 22 Quality Indicators, Claim-1 Breadth & *Ex Ante* Future Score (Lectures 22 & 29).

Implements:
1. **Legal Text Indicators (`EPAB.claims`)**: Independent Claim 1 word length (`shorter = broader`
   under the All-Elements Rule), total claims count, **SMOG** readability, and **Coleman-Liau Index (`CLI`)**.
2. **Technological & Economic Indicators**:
   - **Novelty in Recombination (`NR`)**: Queries **all of PATSTAT** (never just the sector subset,
     preventing reference-set bias per Lecture 29!) to find the global first appearance year of every
     unordered CPC main-group pair `(cpc_a, cpc_b)` observed in our cohort.
   - **OECD Bias-Corrected Originality** ($\\frac{N_i}{N_i-1}(1 - \\sum s_{ij}^2)$) across backward-cited CPC4s.
   - **Closeness to Science** (`TLS214_NPL_PUBLN` citations).
   - **PoliTo-Leonardo Sub-Score Profiles** $(S_{\\text{Tech}}, S_{\\text{Legal}}, S_{\\text{Econ}})$ (`[0, 100]`).
3. **Rule-Based Company Future Scorecard (*Completeness of Vision*, $X$-axis)**:
   Evaluates recent filings (`future_window`, strictly *ex ante* features with **Zero Leakage**!) across
   both established players and young startups (`>= min_recent_families`).

Outputs (`step3_valuation_and_quadrant/outputs/run_03_future_score/<env>/`):
    - patent_level_quality_and_polito_subscores.csv
    - top_50_seminal_patents_profile.csv
    - company_future_scorecard.csv
    - fig_03_future_score_and_claim1_breadth.png
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_GROUPS_MAP,
    DEFAULT_PIPELINE_CONFIG,
    DEFAULT_SECTOR_CONFIG,
    POLITO_COLORS,
    STEP1_DIR,
    STEP3_DIR,
    ensure_step_run_dir,
    load_groups_map,
    load_pipeline_config,
    load_sector_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.common.tip_helpers import (
    connect_epab,
    connect_patstat,
    patstat_models,
    query_in_chunks,
    resolve_sector_cohort,
    sa_primitives,
)
from src.step1.macro_metrics import fetch_epab_cohort_corpus
from src.step2.competitive_metrics import harmonize_name
from src.step3.valuation_metrics import (
    compute_bias_corrected_herfindahl_diversity,
    compute_company_future_scorecard,
    compute_legal_claim_indicators,
    compute_polito_leonardo_subscores,
    extract_family_cpc_main_group_pairs,
    flag_novel_recombinations,
)


def plot_future_and_claims(future_df: pd.DataFrame, patent_df: pd.DataFrame, out_path: Path) -> str:
    """Plot Top-20 Company Future Scores & Independent Claim 1 Word-Count Distribution."""
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))

    if not future_df.empty:
        sub = future_df.head(20).iloc[::-1]
        axes[0].barh(sub["firm"].astype(str).str[:28], sub["future_score_primary"], color=POLITO_COLORS["teal"])
        axes[0].set_xlabel("Rule-Based Future Score (*Completeness of Vision*)")
        axes[0].set_title("Top 20 Firms on *Ex Ante* Future Score", fontweight="bold")
        axes[0].grid(axis="x", alpha=0.25)

    c1 = patent_df["claim_1_words"].dropna() if "claim_1_words" in patent_df.columns else pd.Series(dtype=float)
    if not c1.empty:
        axes[1].hist(c1.clip(upper=400), bins=25, color=POLITO_COLORS["navy"], alpha=0.85, edgecolor="white")
        axes[1].axvline(c1.median(), color=POLITO_COLORS["orange"], ls="--", lw=1.8, label=f"Median = {c1.median():.0f} words")
        axes[1].set_xlabel("Independent Claim 1 Word Length (Shorter = Broader Scope)")
        axes[1].set_ylabel("EP Patent Families")
        axes[1].set_title("Legal Breadth: Claim 1 Word Length (`EPAB.claims`)", fontweight="bold")
        axes[1].legend(frameon=False, fontsize=8.5)
        axes[1].grid(alpha=0.25)

    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 3 Run 03: 22 Indicators, Claim 1 breadth & Future Score.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="TIP environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--groups-map", default=str(DEFAULT_GROUPS_MAP), help="Path to config/groups_map.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute Future Score from cached patent CSVs.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    groups_map = load_groups_map(args.groups_map)

    s1, s2, s3 = pipe_cfg["step1"], pipe_cfg["step2"], pipe_cfg["step3"]
    year_min, year_max = int(s1["year_min"]), int(s1["year_max"])
    name_method = str(s2.get("name_cleaning_method", "cleanco"))
    fut_win = tuple(int(x) for x in s3["future_window"])
    pri_win = tuple(int(x) for x in s3["future_prior_window"])
    min_rec = 1 if env == "TEST" else int(s3.get("min_recent_families", 5))
    burn_in = int(s3.get("recomb_burn_in_year", 2005))
    fut_weights = {str(k): float(v) for k, v in s3["future_weights"].items()}
    prim_method = str(s3.get("primary_aggregation_method", "rrf"))
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP3_DIR, "run_03_future_score", env=env)
    pat_raw_cache = out_dir / "raw_patent_features.csv"
    owners_cache = out_dir / "raw_all_company_owners.csv"

    if args.from_cache and pat_raw_cache.exists() and owners_cache.exists():
        patent_df = pd.read_csv(pat_raw_cache)
        owners_df = pd.read_csv(owners_cache)
    else:
        print(f"[Step 3 Run 03] Connecting to PATSTAT & EPAB ({env}) for ex-ante quality & Future Score ...")
        patstat, db = connect_patstat(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()

        and_, case, distinct, func, _, _, _ = sa_primitives()
        models = patstat_models()
        TLS201, TLS206, TLS207 = models["TLS201_APPLN"], models["TLS206_PERSON"], models["TLS207_PERS_APPLN"]
        TLS211, TLS212, TLS215 = models["TLS211_PAT_PUBLN"], models["TLS212_CITATION"], models["TLS215_CITN_CATEG"]
        TLS224 = models["TLS224_APPLN_CPC"]

        is_pct = and_(TLS201.appln_auth == "WO", TLS201.appln_kind.like("W%"))
        base_fams = query_in_chunks(
            patstat,
            fam_ids,
            lambda ch: (
                db.query(
                    TLS201.docdb_family_id,
                    func.min(TLS201.earliest_filing_year).label("priority_year"),
                    func.max(TLS201.docdb_family_size).label("docdb_family_size"),
                    func.max(case((is_pct, 1), else_=0)).label("is_pct"),
                    func.max(case((TLS201.granted == "Y", 1), else_=0)).label("is_granted"),
                )
                .filter(
                    TLS201.appln_id < 900_000_000,
                    TLS201.earliest_filing_year < 9999,
                    TLS201.ipr_type == "PI" if strict_pi else True,
                    TLS201.docdb_family_id.in_(ch),
                )
                .group_by(TLS201.docdb_family_id)
            ),
            chunk_size=2500,
        )
        base_fams = base_fams[base_fams["priority_year"].between(year_min, year_max)].reset_index(drop=True)
        valid_fams = base_fams["docdb_family_id"].astype(int).tolist()

        # Inventors & Corporate Owners (counted from `TLS207`, never `TLS201.nb_inventors`!)
        inv_cnt = query_in_chunks(
            patstat,
            valid_fams,
            lambda ch: (
                db.query(
                    TLS201.docdb_family_id,
                    func.count(distinct(TLS207.person_id)).label("n_inventors"),
                )
                .join(TLS207, TLS207.appln_id == TLS201.appln_id)
                .filter(TLS201.appln_id < 900_000_000, TLS207.invt_seq_nr > 0, TLS201.docdb_family_id.in_(ch))
                .group_by(TLS201.docdb_family_id)
            ),
            chunk_size=2500,
        )
        owners_df = query_in_chunks(
            patstat,
            valid_fams,
            lambda ch: (
                db.query(TLS201.docdb_family_id, TLS206.psn_name, TLS206.psn_sector)
                .join(TLS207, TLS207.appln_id == TLS201.appln_id)
                .join(TLS206, TLS206.person_id == TLS207.person_id)
                .filter(TLS201.appln_id < 900_000_000, TLS207.applt_seq_nr > 0, TLS201.docdb_family_id.in_(ch))
                .distinct()
            ),
            chunk_size=2500,
        )

        # CPC symbols -> `n_cpc4`, modal `cpc4`, and Global PATSTAT Recombination Novelty (`NR`)
        fam_cpc = query_in_chunks(
            patstat,
            valid_fams,
            lambda ch: (
                db.query(TLS201.docdb_family_id, TLS224.cpc_class_symbol)
                .join(TLS224, TLS201.appln_id == TLS224.appln_id)
                .filter(TLS201.appln_id < 900_000_000, TLS201.docdb_family_id.in_(ch))
                .distinct()
            ),
            chunk_size=2500,
        )
        fam_cpc = fam_cpc.merge(base_fams[["docdb_family_id", "priority_year"]], on="docdb_family_id", how="inner")
        fam_cpc["cpc4"] = fam_cpc["cpc_class_symbol"].astype(str).str.replace(" ", "", regex=False).str[:4]
        n_cpc4_s = fam_cpc.groupby("docdb_family_id")["cpc4"].nunique()
        modal_cpc4 = fam_cpc.groupby("docdb_family_id")["cpc4"].agg(lambda s: s.value_counts().index[0])

        # Global PATSTAT first year for observed CPC main-group pairs (`Lecture 29` Reference-Set Guard!)
        pairs_df = extract_family_cpc_main_group_pairs(fam_cpc)
        unique_pairs = pairs_df[["cpc_a", "cpc_b"]].drop_duplicates()
        if not unique_pairs.empty:
            CPC_A = models["TLS224_APPLN_CPC"]
            _, _, _, _, _, or_, aliased = sa_primitives()
            CPC_B = aliased(CPC_A)
            mg_a = func.substr(
                func.replace(CPC_A.cpc_class_symbol, " ", ""),
                1,
                func.strpos(func.replace(CPC_A.cpc_class_symbol, " ", ""), "/") - 1
                if hasattr(func, "strpos")
                else 8,
            )
            # Clean portable BigQuery/SQL check: query pairs in small batches via prefix `.like(mg + "/%")`
            pair_list = list(unique_pairs.itertuples(index=False, name=None))
            global_rows = []
            for p_start in range(0, len(pair_list), 40):
                p_batch = pair_list[p_start : p_start + 40]
                clauses = [
                    and_(
                        func.replace(CPC_A.cpc_class_symbol, " ", "").like(f"{a}/%"),
                        func.replace(CPC_B.cpc_class_symbol, " ", "").like(f"{b}/%"),
                    )
                    for a, b in p_batch
                ]
                # Query minimum earliest_filing_year per matched application's main groups
                for a, b in p_batch:
                    q_pair = (
                        db.query(func.min(TLS201.earliest_filing_year).label("min_yr"))
                        .select_from(TLS201)
                        .join(CPC_A, CPC_A.appln_id == TLS201.appln_id)
                        .join(CPC_B, CPC_B.appln_id == TLS201.appln_id)
                        .filter(
                            TLS201.appln_id < 900_000_000,
                            TLS201.earliest_filing_year.between(1900, year_max),
                            func.replace(CPC_A.cpc_class_symbol, " ", "").like(f"{a}/%"),
                            func.replace(CPC_B.cpc_class_symbol, " ", "").like(f"{b}/%"),
                        )
                    )
                    res_df = patstat.df(q_pair)
                    min_y = res_df["min_yr"].iloc[0] if not res_df.empty else None
                    global_rows.append({"cpc_a": a, "cpc_b": b, "global_first_year": min_y})
                _ = clauses
            global_first_df = pd.DataFrame(global_rows)
            novel_s = flag_novel_recombinations(pairs_df, global_first_df, burn_in_year=burn_in)
        else:
            novel_s = pd.Series(dtype=int)

        # Backward citations -> OECD Originality + NPL count + Search Report X/Y flag
        pubs_df = query_in_chunks(
            patstat,
            valid_fams,
            lambda ch: (
                db.query(TLS201.docdb_family_id, TLS211.pat_publn_id)
                .join(TLS211, TLS211.appln_id == TLS201.appln_id)
                .filter(TLS201.appln_id < 900_000_000, TLS201.docdb_family_id.in_(ch))
            ),
            chunk_size=2500,
        )
        pub_ids = pubs_df["pat_publn_id"].astype(int).unique().tolist() if not pubs_df.empty else []
        pub_to_fam = pubs_df.set_index("pat_publn_id")["docdb_family_id"]

        cit_rows = query_in_chunks(
            patstat,
            pub_ids,
            lambda ch: db.query(
                TLS212.pat_publn_id,
                TLS212.citn_replenished,
                TLS212.citn_id,
                TLS212.cited_pat_publn_id,
                TLS212.cited_npl_publn_id,
            ).filter(TLS212.pat_publn_id.in_(ch)),
            chunk_size=2500,
        )
        if not cit_rows.empty:
            cit_rows["docdb_family_id"] = cit_rows["pat_publn_id"].map(pub_to_fam)
            npl_sub = cit_rows[~cit_rows["cited_npl_publn_id"].fillna("0").astype(str).str.strip().isin(["", "0"])]
            npl_cnt_s = npl_sub.groupby("docdb_family_id")["cited_npl_publn_id"].nunique()

            pat_sub = cit_rows[(cit_rows["cited_pat_publn_id"] > 0) & (cit_rows["cited_pat_publn_id"] < 900_000_000)]
            c_pubs = pat_sub["cited_pat_publn_id"].astype(int).unique().tolist()
            cited_cpc4 = query_in_chunks(
                patstat,
                c_pubs,
                lambda ch: (
                    db.query(
                        TLS211.pat_publn_id.label("cited_pat_publn_id"),
                        func.substr(func.replace(TLS224.cpc_class_symbol, " ", ""), 1, 4).label("cpc4"),
                    )
                    .join(TLS224, TLS224.appln_id == TLS211.appln_id)
                    .filter(TLS211.pat_publn_id.in_(ch))
                ),
                chunk_size=2500,
            )
            orig_pairs = pat_sub[["docdb_family_id", "cited_pat_publn_id"]].drop_duplicates().merge(
                cited_cpc4, on="cited_pat_publn_id", how="inner"
            )
            orig_s = compute_bias_corrected_herfindahl_diversity(orig_pairs, id_col="docdb_family_id", class_col="cpc4")

            categ_back = query_in_chunks(
                patstat,
                pub_ids,
                lambda ch: db.query(TLS215.pat_publn_id, TLS215.citn_categ).filter(TLS215.pat_publn_id.in_(ch)),
                chunk_size=2500,
            )
            if not categ_back.empty:
                categ_back["docdb_family_id"] = categ_back["pat_publn_id"].map(pub_to_fam)
                categ_back["is_xy"] = categ_back["citn_categ"].fillna("").str.contains("[XIY]", regex=True).astype(int)
                xy_s = categ_back.groupby("docdb_family_id")["is_xy"].max()
            else:
                xy_s = pd.Series(dtype=int)
        else:
            npl_cnt_s, orig_s, xy_s = pd.Series(dtype=int), pd.Series(dtype=float), pd.Series(dtype=int)

        # EPAB Claims (`Step 1 Run 04` cache reuse if available, else live `EPABClient`!)
        s1_epab_csv = ensure_step_run_dir(STEP1_DIR, "run_04_epab_bertopic", env=env) / "epab_en_corpus.csv"
        if s1_epab_csv.exists():
            epab_df = pd.read_csv(s1_epab_csv)
        else:
            epab = connect_epab(env=env)
            epab_df = fetch_epab_cohort_corpus(epab, patstat, db, valid_fams, strict_pi=strict_pi)

        claim_rows = []
        if not epab_df.empty and "epab_claims" in epab_df.columns:
            for _, r in epab_df.iterrows():
                cm = compute_legal_claim_indicators(r.get("epab_claims", ""), language="EN")
                claim_rows.append({"docdb_family_id": int(r["docdb_family_id"]), **cm})
        claims_ind_df = pd.DataFrame(claim_rows)

        # Assemble patent-level table
        patent_df = base_fams.copy()
        patent_df["cpc4"] = patent_df["docdb_family_id"].map(modal_cpc4).fillna("B25J")
        patent_df["n_cpc4"] = patent_df["docdb_family_id"].map(n_cpc4_s).fillna(1).astype(int)
        patent_df["n_inventors"] = patent_df["docdb_family_id"].map(inv_cnt.set_index("docdb_family_id")["n_inventors"] if not inv_cnt.empty else pd.Series(dtype=int)).fillna(1).astype(int)
        patent_df["novel_recomb"] = patent_df["docdb_family_id"].map(novel_s).fillna(0).astype(int)
        patent_df["originality"] = patent_df["docdb_family_id"].map(orig_s).fillna(0.0)
        patent_df["n_npl_cites"] = patent_df["docdb_family_id"].map(npl_cnt_s).fillna(0).astype(int)
        patent_df["has_xy_search"] = patent_df["docdb_family_id"].map(xy_s).fillna(0).astype(int)
        patent_df["no_xy_vulnerability"] = 1 - patent_df["has_xy_search"]

        if not claims_ind_df.empty:
            patent_df = patent_df.merge(claims_ind_df.drop_duplicates("docdb_family_id"), on="docdb_family_id", how="left")
        else:
            for col in ("n_claims", "claim_1_words", "claim_1_breadth_inv", "smog_index", "coleman_liau_index"):
                patent_df[col] = pd.NA

        patent_df.to_csv(pat_raw_cache, index=False)
        owners_df.to_csv(owners_cache, index=False)

    # Deduplicated co-applicant count AFTER `GROUPS` consolidation (`Step 2` Subsidiary Co-Applicant Guard!)
    owners_df["firm_all"] = owners_df["psn_name"].map(lambda n: harmonize_name(n, method=name_method, groups_map=groups_map))
    co_app_s = owners_df.groupby("docdb_family_id")["firm_all"].nunique()
    patent_df["n_co_applicants"] = patent_df["docdb_family_id"].map(co_app_s).fillna(1).astype(int)

    # Compute PoliTo-Leonardo $(S_Tech, S_Legal, S_Econ)$ sub-scores
    patent_scored_df = compute_polito_leonardo_subscores(patent_df)

    # Identify hot CPC4 subfields empirically (`future_window` vs. `prior_window` acceleration)
    rec_c = patent_scored_df[patent_scored_df["priority_year"].between(fut_win[0], fut_win[1])].groupby("cpc4")["docdb_family_id"].nunique()
    pri_c = patent_scored_df[patent_scored_df["priority_year"].between(pri_win[0], pri_win[1])].groupby("cpc4")["docdb_family_id"].nunique()
    growth_c = ((rec_c + 1.0) / (pri_c.reindex(rec_c.index).fillna(0.0) + 1.0)).sort_values(ascending=False)
    hot_cpc4 = growth_c[rec_c >= max(int(rec_c.median()), 2)].head(3).index.tolist() or rec_c.head(2).index.tolist()

    comp_owners = owners_df[owners_df["psn_sector"].fillna("").astype(str).str.upper().str.contains("COMPANY")].copy()
    comp_owners["firm"] = comp_owners["psn_name"].map(lambda n: harmonize_name(n, method=name_method, groups_map=groups_map))
    fam_firm_all = comp_owners[["docdb_family_id", "firm"]].drop_duplicates()

    future_df = compute_company_future_scorecard(
        patent_scored_df,
        fam_firm_all,
        future_window=(fut_win[0], fut_win[1]),
        prior_window=(pri_win[0], pri_win[1]),
        hot_subfields=hot_cpc4,
        future_weights=fut_weights,
        min_recent_families=min_rec,
        method=prim_method,
    )

    seminal_df = patent_scored_df.sort_values("PoliTo_Composite", ascending=False).head(50)

    pat_out = out_dir / "patent_level_quality_and_polito_subscores.csv"
    sem_out = out_dir / "top_50_seminal_patents_profile.csv"
    fut_out = out_dir / "company_future_scorecard.csv"

    patent_scored_df.to_csv(pat_out, index=False)
    seminal_df.to_csv(sem_out, index=False)
    future_df.to_csv(fut_out, index=False)

    fig3_rel = plot_future_and_claims(future_df, patent_scored_df, out_dir / "fig_03_future_score_and_claim1_breadth.png")

    c1_med = float(patent_scored_df["claim_1_words"].dropna().median()) if patent_scored_df["claim_1_words"].notna().any() else None
    write_step_feedback_packet(
        STEP3_DIR,
        out_dir,
        run_id=f"STEP3-RUN03-{env}",
        script="step3_valuation_and_quadrant/scripts/run_03_quality_indicators_and_future_score.py",
        env=env,
        parameters={
            "future_window": list(fut_win),
            "prior_window": list(pri_win),
            "min_recent_families": min_rec,
            "hot_cpc4_subfields": hot_cpc4,
            "future_weights": fut_weights,
        },
        metrics={
            "patents_scored": len(patent_scored_df),
            "novel_recomb_families": int(patent_scored_df["novel_recomb"].sum()),
            "median_claim_1_words": round(c1_med, 1) if c1_med is not None else None,
            "firms_scored_on_future": len(future_df),
        },
        artifacts=[
            str(pat_out.relative_to(PROJECT_ROOT)),
            str(sem_out.relative_to(PROJECT_ROOT)),
            str(fut_out.relative_to(PROJECT_ROOT)),
            fig3_rel,
        ],
        tables=[
            ("Company Rule-Based Future Scorecard (*Completeness of Vision*, Top 25)", future_df.head(25), 25),
            ("Top 15 Seminal Patents: PoliTo-Leonardo `(S_Tech, S_Legal, S_Econ)` Sub-Scores", seminal_df[["docdb_family_id", "priority_year", "cpc4", "S_Tech", "S_Legal", "S_Econ", "PoliTo_Composite", "claim_1_words"]].head(15), 15),
        ],
        decision_questions=[
            "Verify that young robotics startups with strong novelty/subfield momentum rank competitively on `future_score_primary`.",
            "Inspect `top_50_seminal_patents_profile.csv` to distinguish Legal Fortresses (high `S_Legal`) from R&D Pioneers (high `S_Tech`).",
            "Proceed to Step 3 Run 04 (`make step3-run04 ENV=PROD`) to assemble the 2D Magic Quadrant & sub-score heatmaps.",
        ],
        report_filename=f"run_03_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
