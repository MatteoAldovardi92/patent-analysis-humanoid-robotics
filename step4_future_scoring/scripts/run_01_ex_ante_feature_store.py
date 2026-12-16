"""Step 4 — Run 01: Strict $t_0$ *Ex Ante* Feature Store & Set-Based Global Recombination (`Lecture 29`).

Implements:
1. **Strict Zero-Leakage Partitioning**: Separates $t_0$ *ex ante* observables (`ex_ante_patent_features_t0.csv`,
   validated via `assert_zero_leakage`) from historical *ex post* citation targets (`historical_ex_post_targets.csv`,
   used strictly on pre-2020 cohorts in Run 02 econometrics and Run 03 supervised ML).
2. **Early Family Size Guard (`t_0` vs. Post-PCT Leakage)**: Measures `early_family_size_t0` strictly over
   applications filed in $[t_0, t_0 + 1]$ (12-month Paris priority window), never multi-year national extensions!
3. **Single-Pass Set-Based Global PATSTAT Recombination Novelty (`NR`)**: Computes global first-appearance
   priority years across **all of PATSTAT** at the `DOCDB` family level in **one set-based BigQuery SQL pass**
   (eliminating both reference-set bias and $O(|P|)$ serial query stalls).
4. **Pre-$t_0$ Semantic Text Novelty & Legal Claims**: Computes $1 - \\overline{\\cos}_{\\text{top-5}}$ on `sbert-adapt-ub`
   embeddings strictly against prior years $< t_0$, plus `EPAB` Claim 1 word-length breadth, SMOG, and CLI.

Outputs (`step4_future_scoring/outputs/run_01_ex_ante_features/<env>/`):
    - ex_ante_patent_features_t0.csv
    - historical_ex_post_targets.csv
    - company_owners_harmonized.csv
    - hot_subfield_acceleration_table.csv
    - fig_01_ex_ante_novelty_and_subfield_surge.png
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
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
    STEP1_DIR,
    STEP4_DIR,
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
from src.step2.competitive_metrics import filter_corporate_owners, harmonize_name
from src.step3.valuation_metrics import (
    compute_bias_corrected_herfindahl_diversity,
    compute_legal_claim_indicators,
    forward_citations_with_completeness,
    normalise_by_cohort,
)
from src.step4.future_scoring import (
    assert_zero_leakage,
    compute_pre_t0_semantic_novelty,
    extract_family_cpc_main_group_pairs,
    flag_novel_recombinations,
    query_global_cpc_pair_first_years_setbased,
)

EX_ANTE_FEATURE_COLUMNS = [
    "n_inventors",
    "n_co_applicants",
    "early_family_size_t0",
    "is_pct",
    "n_cpc4",
    "n_backward_pat_cites",
    "n_npl_cites",
    "originality",
    "novel_recomb",
    "no_xy_vulnerability",
    "semantic_novelty_t0",
    "n_claims",
    "claim_1_words",
    "claim_1_breadth_inv",
    "smog_index",
    "coleman_liau_index",
]


def plot_ex_ante_trends_and_subfields(
    ex_ante_df: pd.DataFrame,
    subfield_df: pd.DataFrame,
    burn_in_year: int,
    out_path: Path,
) -> str:
    """Plot annual *ex ante* Novelty/Science trajectories & Hot Subfield Acceleration (`Lecture 29`)."""
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))

    if not ex_ante_df.empty:
        sub_yr = ex_ante_df[ex_ante_df["priority_year"] >= burn_in_year].copy()
        if not sub_yr.empty:
            yr_agg = (
                sub_yr.groupby("priority_year", as_index=False)
                .agg(
                    novel_recomb_pct=("novel_recomb", lambda s: 100.0 * float(s.mean())),
                    npl_science_pct=("n_npl_cites", lambda s: 100.0 * float((s > 0).mean())),
                )
                .sort_values("priority_year")
            )
            axes[0].plot(
                yr_agg["priority_year"],
                yr_agg["novel_recomb_pct"],
                marker="o",
                lw=2.0,
                color=POLITO_COLORS["orange"],
                label="Novel CPC Pair Recombination NR (%)",
            )
            axes[0].plot(
                yr_agg["priority_year"],
                yr_agg["npl_science_pct"],
                marker="s",
                ls="--",
                lw=1.9,
                color=POLITO_COLORS["navy"],
                label="Citing Scientific NPL at t0 (%)",
            )
            axes[0].xaxis.set_major_locator(MaxNLocator(integer=True))
            axes[0].set_xlabel("Priority Year (t0)")
            axes[0].set_ylabel("Share of Cohort Families (%)")
            axes[0].set_title("Ex Ante Recombinant Novelty & Science Push Over Time", fontweight="bold")
            axes[0].legend(frameon=False, fontsize=8.5)
            axes[0].grid(alpha=0.25)

    if not subfield_df.empty:
        top_sub = subfield_df.head(10).iloc[::-1]
        axes[1].barh(top_sub["cpc4"], top_sub["growth_ratio"], color=POLITO_COLORS["teal"])
        axes[1].axvline(1.0, color=POLITO_COLORS["grey"], ls="--", lw=1.1)
        axes[1].set_xlabel("Filing Growth Ratio (Future Window / Prior Window)")
        axes[1].set_title("Fastest-Accelerating CPC4 Subfields (Hot Subfields)", fontweight="bold")
        axes[1].grid(axis="x", alpha=0.25)

    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 4 Run 01: Ex-ante t0 feature store & single-pass NR.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="TIP environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--groups-map", default=str(DEFAULT_GROUPS_MAP), help="Path to config/groups_map.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute derived features from cached raw extracts.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    groups_map = load_groups_map(args.groups_map)

    s1, s2, s3, s4 = pipe_cfg["step1"], pipe_cfg["step2"], pipe_cfg["step3"], pipe_cfg["step4"]
    year_min, year_max = int(s1["year_min"]), int(s1["year_max"])
    name_method = str(s2.get("name_cleaning_method", "cleanco"))
    last_cit_yr = int(s3.get("last_citation_year", 2025))
    cohort_keys = [str(k) for k in s3.get("cohort_keys", ["cpc4", "priority_year"])]
    fut_win = tuple(int(x) for x in s4["future_window"])
    pri_win = tuple(int(x) for x in s4["future_prior_window"])
    burn_in = int(s4.get("recomb_burn_in_year", 2005))
    top_q = float(s4.get("predictive_ml", {}).get("target_top_quantile", 0.80))
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP4_DIR, "run_01_ex_ante_features", env=env)
    raw_pat_cache = out_dir / "raw_t0_base_features.csv"
    raw_targets_cache = out_dir / "raw_fcit_pairs.csv"
    raw_owners_cache = out_dir / "raw_owners.csv"

    if args.from_cache and raw_pat_cache.exists() and raw_owners_cache.exists():
        patent_df = pd.read_csv(raw_pat_cache)
        fcit_df = pd.read_csv(raw_targets_cache) if raw_targets_cache.exists() else pd.DataFrame()
        owners_df = pd.read_csv(raw_owners_cache)
    else:
        print(f"[Step 4 Run 01] Connecting to PATSTAT & EPAB ({env}) for strict t0 ex-ante extraction ...")
        patstat, db = connect_patstat(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()

        and_, case, distinct, func, _, _, _ = sa_primitives()
        models = patstat_models()
        TLS201, TLS206, TLS207 = models["TLS201_APPLN"], models["TLS206_PERSON"], models["TLS207_PERS_APPLN"]
        TLS211, TLS212, TLS215 = models["TLS211_PAT_PUBLN"], models["TLS212_CITATION"], models["TLS215_CITN_CATEG"]
        TLS224, TLS228 = models["TLS224_APPLN_CPC"], models["TLS228_DOCDB_FAM_CITN"]

        # Application-level filing years to compute strict early_family_size_t0 ([t0, t0+1]) without post-PCT leakage!
        apps_df = query_in_chunks(
            patstat,
            fam_ids,
            lambda ch: db.query(
                TLS201.appln_id,
                TLS201.docdb_family_id,
                TLS201.appln_auth,
                TLS201.appln_kind,
                TLS201.appln_filing_year,
                TLS201.earliest_filing_year,
                TLS201.earliest_publn_year,
            ).filter(
                TLS201.appln_id < 900_000_000,
                TLS201.earliest_filing_year < 9999,
                TLS201.ipr_type == "PI" if strict_pi else True,
                TLS201.docdb_family_id.in_(ch),
            ),
            chunk_size=2500,
        )
        fam_t0 = apps_df.groupby("docdb_family_id")["earliest_filing_year"].min()
        valid_pub = apps_df[apps_df["earliest_publn_year"] < 9999]
        fam_pub = valid_pub.groupby("docdb_family_id")["earliest_publn_year"].min()

        apps_df["t0"] = apps_df["docdb_family_id"].map(fam_t0)
        apps_df["is_early_t0"] = (apps_df["appln_filing_year"] <= apps_df["t0"] + 1).astype(int)
        apps_df["is_pct_row"] = (
            (apps_df["appln_auth"].fillna("").str.strip() == "WO")
            & apps_df["appln_kind"].fillna("").str.strip().str.startswith("W")
        ).astype(int)

        base_fams = pd.DataFrame({"docdb_family_id": fam_t0.index, "priority_year": fam_t0.values})
        base_fams["first_publn_year"] = base_fams["docdb_family_id"].map(fam_pub)
        early_sz = apps_df[apps_df["is_early_t0"] == 1].groupby("docdb_family_id")["appln_id"].nunique()
        pct_flag = apps_df.groupby("docdb_family_id")["is_pct_row"].max()
        ep_flag = (apps_df["appln_auth"].fillna("").str.strip() == "EP").groupby(apps_df["docdb_family_id"]).max().astype(int)
        base_fams["early_family_size_t0"] = base_fams["docdb_family_id"].map(early_sz).fillna(1).astype(int)
        base_fams["is_pct"] = base_fams["docdb_family_id"].map(pct_flag).fillna(0).astype(int)
        base_fams["has_ep_app"] = base_fams["docdb_family_id"].map(ep_flag).fillna(0).astype(int)
        base_fams = base_fams[base_fams["priority_year"].between(year_min, year_max)].reset_index(drop=True)
        valid_fams = base_fams["docdb_family_id"].astype(int).tolist()

        # Inventors & owners (`TLS207`)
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

        # CPC symbols & SINGLE-PASS Set-Based Global PATSTAT Recombination Novelty (`NR`)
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
        n_cpc4_s = fam_cpc.groupby("docdb_family_id")["cpc4"].nunique() if not fam_cpc.empty else pd.Series(dtype=int)
        modal_cpc4 = (
            fam_cpc.groupby("docdb_family_id")["cpc4"].agg(lambda s: s.value_counts().index[0])
            if not fam_cpc.empty
            else pd.Series(dtype=str)
        )

        pairs_df = extract_family_cpc_main_group_pairs(fam_cpc)
        if not pairs_df.empty:
            observed_mgs = sorted(set(pairs_df["cpc_a"]).union(set(pairs_df["cpc_b"])))
            print(
                f"[Step 4 Run 01] Running single-pass BigQuery NR check across {len(observed_mgs)} CPC main groups "
                f"({len(pairs_df[['cpc_a', 'cpc_b']].drop_duplicates())} unique pairs) ..."
            )
            global_first_df = query_global_cpc_pair_first_years_setbased(patstat, observed_mgs, year_max=year_max)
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
        pub_to_fam = pubs_df.set_index("pat_publn_id")["docdb_family_id"] if not pubs_df.empty else pd.Series(dtype=int)

        cit_rows = query_in_chunks(
            patstat,
            pub_ids,
            lambda ch: db.query(
                TLS212.pat_publn_id,
                TLS212.cited_pat_publn_id,
                TLS212.cited_npl_publn_id,
            ).filter(
                TLS212.pat_publn_id.in_(ch),
                # Strict t0 zero-leakage guard: exclude post-publication examination/opposition citations (`33-2026-12-01`)
                ~TLS212.citn_origin.in_(["EXA", "OPP", "3RD"]),
            ),
            chunk_size=2500,
        )
        if not cit_rows.empty:
            cit_rows["docdb_family_id"] = cit_rows["pat_publn_id"].map(pub_to_fam)
            npl_sub = cit_rows[~cit_rows["cited_npl_publn_id"].fillna("0").astype(str).str.strip().isin(["", "0"])]
            npl_cnt_s = npl_sub.groupby("docdb_family_id")["cited_npl_publn_id"].nunique()

            pat_sub = cit_rows[(cit_rows["cited_pat_publn_id"] > 0) & (cit_rows["cited_pat_publn_id"] < 900_000_000)]
            n_back_s = pat_sub.groupby("docdb_family_id")["cited_pat_publn_id"].nunique()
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
            npl_cnt_s, n_back_s, orig_s, xy_s = (
                pd.Series(dtype=int),
                pd.Series(dtype=int),
                pd.Series(dtype=float),
                pd.Series(dtype=int),
            )

        # Segregated Historical Ex-Post Forward Citations (`TLS228`, strictly for historical y targets!)
        fcit_raw = query_in_chunks(
            patstat,
            valid_fams,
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
                base_fams[["docdb_family_id", "first_publn_year"]].rename(columns={"docdb_family_id": "cited_family"}),
                on="cited_family",
                how="inner",
            )
            fcit_df["lag"] = fcit_df["citing_publn_year"] - fcit_df["first_publn_year"]
        else:
            fcit_df = pd.DataFrame()

        # EPAB Claims (`Step 1 Run 04` cache reuse if available)
        s1_dir = ensure_step_run_dir(STEP1_DIR, "run_04_epab_bertopic", env=env)
        s1_epab_csv = s1_dir / "epab_en_corpus.csv"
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

        patent_df = base_fams.copy()
        patent_df["cpc4"] = patent_df["docdb_family_id"].map(modal_cpc4).fillna("B25J")
        patent_df["n_cpc4"] = patent_df["docdb_family_id"].map(n_cpc4_s).fillna(1).astype(int)
        patent_df["n_inventors"] = (
            patent_df["docdb_family_id"]
            .map(inv_cnt.set_index("docdb_family_id")["n_inventors"] if not inv_cnt.empty else pd.Series(dtype=int))
            .fillna(1)
            .astype(int)
        )
        patent_df["n_backward_pat_cites"] = patent_df["docdb_family_id"].map(n_back_s).fillna(0).astype(int)
        patent_df["n_npl_cites"] = patent_df["docdb_family_id"].map(npl_cnt_s).fillna(0).astype(int)
        patent_df["originality"] = patent_df["docdb_family_id"].map(orig_s).fillna(0.0)
        patent_df["novel_recomb"] = patent_df["docdb_family_id"].map(novel_s).fillna(0).astype(int)
        # Mask non-EP families to NaN so missing EP search reports are neutral rather than falsely coded as 0.0
        ep_mask = patent_df["has_ep_app"] == 1
        patent_df["has_xy_search"] = np.where(
            ep_mask,
            patent_df["docdb_family_id"].map(xy_s).fillna(0.0),
            np.nan,
        )
        patent_df["no_xy_vulnerability"] = np.where(
            ep_mask,
            1.0 - patent_df["has_xy_search"],
            np.nan,
        )

        if not claims_ind_df.empty:
            patent_df = patent_df.merge(claims_ind_df.drop_duplicates("docdb_family_id"), on="docdb_family_id", how="left")
        else:
            for col in ("n_claims", "claim_1_words", "claim_1_breadth_inv", "smog_index", "coleman_liau_index"):
                patent_df[col] = np.nan

        patent_df.to_csv(raw_pat_cache, index=False)
        fcit_df.to_csv(raw_targets_cache, index=False)
        owners_df.to_csv(raw_owners_cache, index=False)

    # Pre-t0 Semantic Text Novelty from cached Step 1 `sbert-adapt-ub` embeddings (if available)
    s1_dir = ensure_step_run_dir(STEP1_DIR, "run_04_epab_bertopic", env=env)
    s1_epab_csv = s1_dir / "epab_en_corpus.csv"
    s1_emb_npy = s1_dir / "X_epab_sbert.npy"
    if s1_epab_csv.is_file() and s1_emb_npy.is_file():
        ep_corp = pd.read_csv(s1_epab_csv)
        X_sbert = np.load(s1_emb_npy)
        if len(ep_corp) == len(X_sbert) and "docdb_family_id" in ep_corp.columns:
            sem_nov_s = compute_pre_t0_semantic_novelty(
                patent_df[["docdb_family_id", "priority_year"]],
                ep_corp["docdb_family_id"].astype(int).tolist(),
                X_sbert,
                top_k_neighbors=5,
            )
            patent_df["semantic_novelty_t0"] = patent_df["docdb_family_id"].map(sem_nov_s)
        else:
            patent_df["semantic_novelty_t0"] = np.nan
    else:
        patent_df["semantic_novelty_t0"] = np.nan

    # Deduplicated co-applicant count AFTER `GROUPS` consolidation
    owners_df["firm_all"] = owners_df["psn_name"].map(lambda n: harmonize_name(n, method=name_method, groups_map=groups_map))
    co_app_s = owners_df.groupby("docdb_family_id")["firm_all"].nunique()
    patent_df["n_co_applicants"] = patent_df["docdb_family_id"].map(co_app_s).fillna(1).astype(int)

    # Enforce strict Zero-Leakage validation on exported t0 feature table!
    meta_cols = ["docdb_family_id", "priority_year", "cpc4"]
    if "has_ep_app" in patent_df.columns:
        meta_cols.append("has_ep_app")
    t0_cols = meta_cols + ["has_xy_search"] + EX_ANTE_FEATURE_COLUMNS
    ex_ante_out_df = patent_df[t0_cols].copy()
    assert_zero_leakage(ex_ante_out_df, EX_ANTE_FEATURE_COLUMNS)

    # Build segregated historical ex-post target table (`fwd3_norm`, `fwd5_norm`, binary breakthroughs)
    targets_df = patent_df[["docdb_family_id", "priority_year", "first_publn_year", "cpc4"]].copy()
    targets_df["fwd3_norm"] = normalise_by_cohort(
        forward_citations_with_completeness(targets_df, fcit_df, w=3, last_year=last_cit_yr), targets_df, cohort_keys
    )
    targets_df["fwd5_norm"] = normalise_by_cohort(
        forward_citations_with_completeness(targets_df, fcit_df, w=5, last_year=last_cit_yr), targets_df, cohort_keys
    )
    for w_tag, col in (("3yr", "fwd3_norm"), ("5yr", "fwd5_norm")):
        q_s = targets_df.groupby("priority_year")[col].transform(lambda s: s.quantile(top_q))
        targets_df[f"y_breakthrough_{w_tag}"] = np.where(
            targets_df[col].notna(),
            ((targets_df[col] >= q_s) & (targets_df[col] > 0)).astype(float),
            np.nan,
        )

    # Empirical Hot CPC4 Subfield Acceleration (`future_window` vs. `prior_window`)
    rec_c = ex_ante_out_df[ex_ante_out_df["priority_year"].between(fut_win[0], fut_win[1])].groupby("cpc4")["docdb_family_id"].nunique()
    pri_c = ex_ante_out_df[ex_ante_out_df["priority_year"].between(pri_win[0], pri_win[1])].groupby("cpc4")["docdb_family_id"].nunique()
    all_c = sorted(set(rec_c.index).union(set(pri_c.index)))
    sub_rows = []
    for c in all_c:
        rn, pn = int(rec_c.get(c, 0)), int(pri_c.get(c, 0))
        sub_rows.append(
            {
                "cpc4": c,
                "families_prior_window": pn,
                "families_future_window": rn,
                "growth_ratio": round((rn + 1.0) / (pn + 1.0), 3),
            }
        )
    subfield_df = pd.DataFrame(sub_rows).sort_values(["growth_ratio", "families_future_window"], ascending=[False, False]).reset_index(drop=True)

    comp_harm_df = filter_corporate_owners(owners_df, method=name_method, groups_map=groups_map)

    ex_ante_path = out_dir / "ex_ante_patent_features_t0.csv"
    targets_path = out_dir / "historical_ex_post_targets.csv"
    owners_path = out_dir / "company_owners_harmonized.csv"
    sub_path = out_dir / "hot_subfield_acceleration_table.csv"

    ex_ante_out_df.to_csv(ex_ante_path, index=False)
    targets_df.to_csv(targets_path, index=False)
    comp_harm_df.to_csv(owners_path, index=False)
    subfield_df.to_csv(sub_path, index=False)

    fig1_rel = plot_ex_ante_trends_and_subfields(
        ex_ante_out_df, subfield_df[subfield_df["families_future_window"] >= 3], burn_in, out_dir / "fig_01_ex_ante_novelty_and_subfield_surge.png"
    )

    write_step_feedback_packet(
        STEP4_DIR,
        out_dir,
        run_id=f"STEP4-RUN01-{env}",
        script="step4_future_scoring/scripts/run_01_ex_ante_feature_store.py",
        env=env,
        parameters={
            "future_window": list(fut_win),
            "prior_window": list(pri_win),
            "recomb_burn_in_year": burn_in,
            "zero_leakage_verified": True,
        },
        metrics={
            "families_extracted": len(ex_ante_out_df),
            "recent_future_window_families": int(ex_ante_out_df["priority_year"].between(fut_win[0], fut_win[1]).sum()),
            "novel_recomb_families": int(ex_ante_out_df["novel_recomb"].sum()),
            "semantic_novelty_populated": int(ex_ante_out_df["semantic_novelty_t0"].notna().sum()),
        },
        artifacts=[
            str(ex_ante_path.relative_to(PROJECT_ROOT)),
            str(targets_path.relative_to(PROJECT_ROOT)),
            str(owners_path.relative_to(PROJECT_ROOT)),
            str(sub_path.relative_to(PROJECT_ROOT)),
            fig1_rel,
        ],
        tables=[
            ("Fastest-Accelerating CPC4 Subfields (`Future` vs `Prior` Window)", subfield_df.head(15), 15),
        ],
        decision_questions=[
            "Confirm `novel_recomb` (`NR`) executed in single-pass BigQuery SQL and inspect top-growing `cpc4` subfields.",
            "Proceed to Step 4 Run 02 (`make step4-run02 ENV=PROD`) for Family A: Econometric Models & Rule-Based Future Scorecard.",
        ],
        report_filename=f"run_01_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
