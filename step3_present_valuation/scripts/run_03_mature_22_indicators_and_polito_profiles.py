"""Step 3 — Run 03: Mature 22 Patent Quality Indicators & PoliTo-Leonardo Profiles (`Lecture 22`).

Evaluates individual inventions inside the mature `present_window` cohort (where both *ex ante*
attributes and *ex post* legal/citation/renewal outcomes have materialized), implementing:
1. **Technological Indicators ($T_1 \\dots T_9$)**: Inventors (`TLS207`), distinct CPC4 scope,
   backward citations, `TLS214` NPL science links, 5-year cohort-normalized forward citations (`fwd5_norm`),
   Top 1% breakthrough flag, OECD bias-corrected **Generality** ($\\frac{N_p}{N_p-1}(1 - \\sum s_{pj}^2)$ across
   forward-citing CPC4s), and **Originality** ($\\frac{N_i}{N_i-1}(1 - \\sum s_{ik}^2)$ across cited CPC4s).
2. **Legal Indicators ($L_1 \\dots L_7$)**: Grant status, cross-office `family_success`, `TLS215` `X|I`
   blocking status, Search Report `X/Y` vulnerability, Independent **Claim 1 Word Length** (`shorter = broader`
   under the All-Elements Rule), total claims, **SMOG**, and **Coleman-Liau Index (`CLI`)** (`EPAB.claims`).
3. **Economic Indicators ($E_1 \\dots E_6$)**: Maximum renewal year (`TLS231.fee_renewal_year`), validated
   EPC states (`ep_states`), national office breadth, `{CN, EP, JP, US}` quadrilateral flag, `DOCDB` family
   size, PCT route, and deduplicated corporate co-applicants after `GROUPS` consolidation.
4. **PoliTo-Leonardo Sub-Score Preservation**: Computes $(S_{\\text{Tech}}, S_{\\text{Legal}}, S_{\\text{Econ}}) \\in [0, 100]$
   and classifies seminal patents into **Legal Fortresses** vs. **R&D Pioneers** vs. **Commercial Blockbusters**
   (**Gate 3 Closed**).

Outputs (`step3_present_valuation/outputs/run_03_mature_profiles/<env>/`):
    - mature_22_indicators_and_polito_profiles.csv
    - top_50_seminal_patents_fortress_vs_pioneer.csv
    - firm_mature_polito_subscore_profiles.csv
    - fig_03_polito_subscores_and_claim1_breadth.png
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
    parse_claims_structure,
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
    compute_polito_leonardo_subscores,
)


CLAIM_INDICATOR_COLS = ("n_claims", "claim_1_words", "claim_1_breadth_inv", "smog_index", "coleman_liau_index")


def _extract_claim_indicators_from_epab(
    epab_df: pd.DataFrame, valid_fams: list[int]
) -> tuple[pd.DataFrame, int, pd.DataFrame]:
    """Compute legal claim indicators preferring XML-intact `epab_claims_raw` over stripped `epab_claims`.

    Also returns a compact validation-examples DataFrame (family ID, parse source, claim count,
    Claim 1 word count, and truncated Claim 1 snippet) for QA auditability.
    """
    if epab_df.empty or "docdb_family_id" not in epab_df.columns:
        return pd.DataFrame(), 0, pd.DataFrame()
    sub = epab_df[epab_df["docdb_family_id"].isin(valid_fams)].copy()
    if sub.empty:
        return pd.DataFrame(), 0, pd.DataFrame()

    has_raw = "epab_claims_raw" in sub.columns
    has_flat = "epab_claims" in sub.columns
    if not has_raw and not has_flat:
        return pd.DataFrame(), 0, pd.DataFrame()

    claim_rows: list[dict[str, object]] = []
    val_rows: list[dict[str, object]] = []
    ep_with_claims = 0
    for _, r in sub.iterrows():
        fam_id = int(r["docdb_family_id"])
        raw_val = r.get("epab_claims_raw", "") if has_raw else ""
        flat_val = r.get("epab_claims", "") if has_flat else ""
        raw_ok = pd.notna(raw_val) and bool(str(raw_val).strip())
        flat_ok = pd.notna(flat_val) and bool(str(flat_val).strip())
        if raw_ok or flat_ok:
            ep_with_claims += 1
        parse_src = "epab_claims_raw" if raw_ok else "epab_claims_flat"
        chosen_payload = raw_val if raw_ok else flat_val
        cm = compute_legal_claim_indicators(raw_val, language="EN") if raw_ok else None
        if cm is None or (cm.get("claim_1_words") is None and flat_ok):
            cm_flat = compute_legal_claim_indicators(flat_val, language="EN") if flat_ok else None
            if cm is None or (cm_flat is not None and cm_flat.get("claim_1_words") is not None):
                cm = cm_flat
                parse_src = "epab_claims_flat"
                chosen_payload = flat_val
            elif cm_flat is not None and pd.isna(cm.get("smog_index")) and pd.notna(cm_flat.get("smog_index")):
                cm = cm_flat
                parse_src = "epab_claims_flat"
                chosen_payload = flat_val
        if cm is not None:
            claim_rows.append({"docdb_family_id": fam_id, **cm})
            if cm.get("claim_1_words") is not None:
                parsed_dbg = parse_claims_structure(chosen_payload, language="EN")
                snippet = str(parsed_dbg.get("claim_1_text", ""))[:220].replace("\n", " ").strip()
                val_rows.append(
                    {
                        "docdb_family_id": fam_id,
                        "parse_source": parse_src,
                        "n_claims": cm.get("n_claims"),
                        "claim_1_words": cm.get("claim_1_words"),
                        "claim_1_snippet": snippet,
                    }
                )
    val_df = pd.DataFrame(val_rows).drop_duplicates("docdb_family_id") if val_rows else pd.DataFrame()
    return pd.DataFrame(claim_rows), ep_with_claims, val_df


def plot_polito_profiles_and_claims(
    patent_df: pd.DataFrame, out_path: Path, *, n_ep_claims: int | None = None
) -> str:
    """Plot PoliTo-Leonardo `S_Tech` vs. `S_Legal` Archetypes & Independent Claim 1 Word-Count Distribution."""
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))

    if not patent_df.empty and {"S_Tech", "S_Legal", "patent_archetype"}.issubset(patent_df.columns):
        arch_colors = {
            "Legal Fortress": POLITO_COLORS["navy"],
            "R&D Pioneer": POLITO_COLORS["orange"],
            "Commercial Blockbuster": POLITO_COLORS["teal"],
            "Balanced Core": POLITO_COLORS["grey"],
        }
        for arch, grp in patent_df.groupby("patent_archetype"):
            axes[0].scatter(
                grp["S_Tech"],
                grp["S_Legal"],
                s=34,
                alpha=0.72,
                color=arch_colors.get(arch, POLITO_COLORS["blue"]),
                label=f"{arch} (n={len(grp)})",
            )
        axes[0].plot([0, 100], [0, 100], ls="--", lw=1.0, color=POLITO_COLORS["grey"])
        axes[0].set_xlabel("Technological Quality Sub-Score S_Tech [0-100]")
        axes[0].set_ylabel("Legal Scope & Survival Sub-Score S_Legal [0-100]")
        axes[0].set_title("PoliTo-Leonardo Profiles: Legal Fortresses vs. R&D Pioneers", fontweight="bold")
        axes[0].legend(frameon=False, fontsize=8, loc="lower right")
        axes[0].grid(alpha=0.25)

    c1 = patent_df["claim_1_words"].dropna() if "claim_1_words" in patent_df.columns else pd.Series(dtype=float)
    if not c1.empty:
        from matplotlib.ticker import MaxNLocator

        bins = min(25, max(8, len(c1) * 3))
        axes[1].hist(c1.clip(upper=400), bins=bins, color=POLITO_COLORS["navy"], alpha=0.85, edgecolor="white")
        axes[1].axvline(c1.median(), color=POLITO_COLORS["orange"], ls="--", lw=1.8, label=f"Median = {c1.median():.0f} words (n={len(c1)})")
        axes[1].yaxis.set_major_locator(MaxNLocator(integer=True))
        axes[1].set_ylim(0, max(1.28, float(axes[1].get_ylim()[1]) * 1.22))
        axes[1].set_xlabel("Independent Claim 1 Word Length (Textual Breadth Proxy)")
        axes[1].set_ylabel("Mature EP Patent Families")
        if n_ep_claims and n_ep_claims > 0:
            ep_pct = 100.0 * len(c1) / n_ep_claims
            glob_pct = 100.0 * len(c1) / max(len(patent_df), 1)
            c1_title = f"Legal Breadth: Claim 1 (n={len(c1)}/{n_ep_claims} EP = {ep_pct:.0f}%, {glob_pct:.1f}% global)"
        else:
            c1_title = f"Legal Breadth: Claim 1 Word Length (Verified n={len(c1)})"
        axes[1].set_title(c1_title, fontweight="bold")
        axes[1].legend(frameon=False, fontsize=8.5, loc="upper right")
        axes[1].grid(alpha=0.25)

    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 3 Run 03: Mature 22 Indicators & PoliTo-Leonardo Profiles.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="TIP environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--groups-map", default=str(DEFAULT_GROUPS_MAP), help="Path to config/groups_map.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute PoliTo profiles from cached CSVs.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    groups_map = load_groups_map(args.groups_map)

    s2, s3 = pipe_cfg["step2"], pipe_cfg["step3"]
    name_method = str(s2.get("name_cleaning_method", "cleanco"))
    win = tuple(int(x) for x in s3["present_window"])
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP3_DIR, "run_03_mature_profiles", env=env)
    r2_dir = ensure_step_run_dir(STEP3_DIR, "run_02_present_score", env=env)
    pat_raw_cache = out_dir / "raw_mature_patent_indicators.csv"
    owners_cache = out_dir / "raw_mature_owners.csv"

    s1_epab_csv = ensure_step_run_dir(STEP1_DIR, "run_04_epab_bertopic", env=env) / "epab_en_corpus.csv"
    ep_mature_claims_n = 0
    claim_val_df = pd.DataFrame()

    if args.from_cache and pat_raw_cache.exists() and owners_cache.exists():
        patent_df = pd.read_csv(pat_raw_cache)
        owners_df = pd.read_csv(owners_cache)
        if s1_epab_csv.exists():
            epab_df = pd.read_csv(s1_epab_csv)
            valid_fams = patent_df["docdb_family_id"].astype(int).tolist()
            claims_ind_df, ep_mature_claims_n, claim_val_df = _extract_claim_indicators_from_epab(epab_df, valid_fams)
            if not claims_ind_df.empty:
                patent_df = patent_df.drop(columns=[c for c in CLAIM_INDICATOR_COLS if c in patent_df.columns])
                patent_df = patent_df.merge(
                    claims_ind_df.drop_duplicates("docdb_family_id"), on="docdb_family_id", how="left"
                )
                patent_df.to_csv(pat_raw_cache, index=False)
    else:
        print(f"[Step 3 Run 03] Connecting to PATSTAT & EPAB ({env}) for mature 22-indicator profiles ...")
        patstat, db = connect_patstat(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()

        and_, case, distinct, func, _, _, _ = sa_primitives()
        models = patstat_models()
        TLS201, TLS206, TLS207 = models["TLS201_APPLN"], models["TLS206_PERSON"], models["TLS207_PERS_APPLN"]
        TLS211, TLS212, TLS215 = models["TLS211_PAT_PUBLN"], models["TLS212_CITATION"], models["TLS215_CITN_CATEG"]
        TLS224, TLS228, TLS231 = models["TLS224_APPLN_CPC"], models["TLS228_DOCDB_FAM_CITN"], models["TLS231_INPADOC_LEGAL_EVENT"]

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
        base_fams = base_fams[base_fams["priority_year"].between(win[0], win[1])].reset_index(drop=True)
        valid_fams = base_fams["docdb_family_id"].astype(int).tolist()

        # Inventors & owners (`TLS207`, never `nb_inventors`/`nb_applicants`)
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

        # CPC4 breadth & modal CPC4
        fam_cpc = query_in_chunks(
            patstat,
            valid_fams,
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
        n_cpc4_s = fam_cpc.groupby("docdb_family_id")["cpc4"].nunique() if not fam_cpc.empty else pd.Series(dtype=int)
        modal_cpc4 = (
            fam_cpc.groupby("docdb_family_id")["cpc4"].agg(lambda s: s.value_counts().index[0])
            if not fam_cpc.empty
            else pd.Series(dtype=str)
        )

        # Backward citations -> OECD Originality ($T_8$), NPL count ($T_4$), Search Report X/Y ($L_3$)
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
            ).filter(TLS212.pat_publn_id.in_(ch)),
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

        # Forward-citation Generality ($T_7$, HJT bias-corrected across citing families' CPC4s)
        fcit_pairs = query_in_chunks(
            patstat,
            valid_fams,
            lambda ch: db.query(
                TLS228.cited_docdb_family_id.label("docdb_family_id"),
                TLS228.docdb_family_id.label("citing_family"),
            ).filter(TLS228.cited_docdb_family_id.in_(ch), TLS228.docdb_family_id != TLS228.cited_docdb_family_id),
            chunk_size=2500,
        )
        if not fcit_pairs.empty:
            citing_fids = fcit_pairs["citing_family"].astype(int).unique().tolist()
            citing_cpc4 = query_in_chunks(
                patstat,
                citing_fids,
                lambda ch: (
                    db.query(
                        TLS201.docdb_family_id.label("citing_family"),
                        func.substr(func.replace(TLS224.cpc_class_symbol, " ", ""), 1, 4).label("cpc4"),
                    )
                    .join(TLS224, TLS224.appln_id == TLS201.appln_id)
                    .filter(TLS201.appln_id < 900_000_000, TLS201.docdb_family_id.in_(ch))
                    .distinct()
                ),
                chunk_size=2500,
            )
            gen_in = fcit_pairs.drop_duplicates().merge(citing_cpc4, on="citing_family", how="inner")
            gen_s = compute_bias_corrected_herfindahl_diversity(gen_in, id_col="docdb_family_id", class_col="cpc4")
        else:
            gen_s = pd.Series(dtype=float)

        # Maximum renewal year (`TLS231.fee_renewal_year`, $E_1$)
        ren_df = query_in_chunks(
            patstat,
            valid_fams,
            lambda ch: (
                db.query(
                    TLS201.docdb_family_id,
                    func.max(TLS231.fee_renewal_year).label("max_renewal_year"),
                )
                .join(TLS231, TLS231.appln_id == TLS201.appln_id)
                .filter(TLS201.appln_id < 900_000_000, TLS231.fee_renewal_year > 0, TLS201.docdb_family_id.in_(ch))
                .group_by(TLS201.docdb_family_id)
            ),
            chunk_size=2500,
        )
        ren_s = ren_df.set_index("docdb_family_id")["max_renewal_year"] if not ren_df.empty else pd.Series(dtype=float)

        # EPAB Claims (`Step 1 Run 04` cache reuse if available, else live `EPABClient`)
        if s1_epab_csv.exists():
            epab_df = pd.read_csv(s1_epab_csv)
        else:
            epab = connect_epab(env=env)
            epab_df = fetch_epab_cohort_corpus(epab, patstat, db, valid_fams, strict_pi=strict_pi)

        claims_ind_df, ep_mature_claims_n, claim_val_df = _extract_claim_indicators_from_epab(epab_df, valid_fams)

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
        patent_df["generality"] = patent_df["docdb_family_id"].map(gen_s).fillna(0.0)
        patent_df["has_xy_search"] = patent_df["docdb_family_id"].map(xy_s).fillna(0).astype(int)
        patent_df["no_xy_vulnerability"] = 1 - patent_df["has_xy_search"]
        patent_df["max_renewal_year"] = patent_df["docdb_family_id"].map(ren_s).fillna(0.0)

        if not claims_ind_df.empty:
            patent_df = patent_df.merge(claims_ind_df.drop_duplicates("docdb_family_id"), on="docdb_family_id", how="left")
        else:
            for col in ("n_claims", "claim_1_words", "claim_1_breadth_inv", "smog_index", "coleman_liau_index"):
                patent_df[col] = np.nan

        patent_df.to_csv(pat_raw_cache, index=False)
        owners_df.to_csv(owners_cache, index=False)

    # Merge Run 02 mature family metrics (`fwd5_norm`, `blocking`, `family_success`, `national_offices`, `quadrilateral`, `ep_states`) if available
    r2_fam_csv = r2_dir / "mature_window_family_metrics.csv"
    if r2_fam_csv.is_file():
        r2_fams = pd.read_csv(r2_fam_csv)
        keep_r2 = [
            c
            for c in ("docdb_family_id", "fwd3_norm", "fwd5_norm", "fwd7_norm", "xi_count", "blocking", "family_success", "national_offices", "quadrilateral", "ep_states")
            if c in r2_fams.columns and c not in patent_df.columns or c == "docdb_family_id"
        ]
        patent_df = patent_df.merge(r2_fams[keep_r2].drop_duplicates("docdb_family_id"), on="docdb_family_id", how="left")

    if "fwd5_norm" in patent_df.columns and patent_df["fwd5_norm"].notna().any():
        q99 = patent_df.groupby("priority_year")["fwd5_norm"].transform(lambda s: s.quantile(0.99))
        patent_df["top1pct_breakthrough"] = ((patent_df["fwd5_norm"] >= q99) & (patent_df["fwd5_norm"] > 0)).astype(int)
    else:
        patent_df["top1pct_breakthrough"] = 0

    # Deduplicated co-applicant count AFTER `GROUPS` consolidation (`Lecture 22` Subsidiary NER Guard!)
    owners_df["firm_all"] = owners_df["psn_name"].map(lambda n: harmonize_name(n, method=name_method, groups_map=groups_map))
    co_app_s = owners_df.groupby("docdb_family_id")["firm_all"].nunique()
    patent_df["n_co_applicants"] = patent_df["docdb_family_id"].map(co_app_s).fillna(1).astype(int)

    patent_scored_df = compute_polito_leonardo_subscores(patent_df)
    seminal_df = patent_scored_df.sort_values("PoliTo_Composite", ascending=False).head(50).copy()

    # Attach primary corporate owner label to seminal patents & aggregate firm-level PoliTo profiles
    comp_owners = filter_corporate_owners(owners_df, method=name_method, groups_map=groups_map)
    primary_firm = comp_owners.groupby("docdb_family_id")["firm"].first()
    seminal_df.insert(1, "primary_firm", seminal_df["docdb_family_id"].map(primary_firm).fillna("UNIVERSITY / INDIVIDUAL"))

    ff_comp = comp_owners.merge(patent_scored_df, on="docdb_family_id", how="inner")
    firm_profiles_df = (
        ff_comp.groupby("firm", as_index=False)
        .agg(
            mature_families=("docdb_family_id", "nunique"),
            S_Tech_mean=("S_Tech", "mean"),
            S_Legal_mean=("S_Legal", "mean"),
            S_Econ_mean=("S_Econ", "mean"),
            PoliTo_Composite_mean=("PoliTo_Composite", "mean"),
            fortress_share=("patent_archetype", lambda s: float((s == "Legal Fortress").mean())),
            pioneer_share=("patent_archetype", lambda s: float((s == "R&D Pioneer").mean())),
        )
        .sort_values(["mature_families", "PoliTo_Composite_mean"], ascending=[False, False])
        .round(3)
    )

    pat_out = out_dir / "mature_22_indicators_and_polito_profiles.csv"
    sem_out = out_dir / "top_50_seminal_patents_fortress_vs_pioneer.csv"
    fprof_out = out_dir / "firm_mature_polito_subscore_profiles.csv"
    cval_out = out_dir / "claim1_xml_validation_examples.csv"

    patent_scored_df.to_csv(pat_out, index=False)
    seminal_df.to_csv(sem_out, index=False)
    firm_profiles_df.to_csv(fprof_out, index=False)
    if not claim_val_df.empty:
        claim_val_df.sort_values("claim_1_words").to_csv(cval_out, index=False)

    fig3_rel = plot_polito_profiles_and_claims(
        patent_scored_df,
        out_dir / "fig_03_polito_subscores_and_claim1_breadth.png",
        n_ep_claims=ep_mature_claims_n if ep_mature_claims_n > 0 else None,
    )

    c1_valid = int(patent_scored_df["claim_1_words"].notna().sum())
    c1_cov_pct = round(100.0 * c1_valid / max(len(patent_scored_df), 1), 2)
    c1_ep_cov_pct = round(100.0 * c1_valid / ep_mature_claims_n, 2) if ep_mature_claims_n > 0 else None
    c1_med = float(patent_scored_df["claim_1_words"].dropna().median()) if c1_valid > 0 else None
    arch_counts = patent_scored_df["patent_archetype"].value_counts().to_dict()

    write_step_feedback_packet(
        STEP3_DIR,
        out_dir,
        run_id=f"STEP3-RUN03-{env}",
        script="step3_present_valuation/scripts/run_03_mature_22_indicators_and_polito_profiles.py",
        env=env,
        parameters={"present_window": list(win)},
        metrics={
            "mature_patents_profiled": len(patent_scored_df),
            "ep_mature_families_with_claims": ep_mature_claims_n,
            "claim_1_valid_families": c1_valid,
            "claim_1_ep_coverage_pct": c1_ep_cov_pct,
            "claim_1_coverage_pct": c1_cov_pct,
            "median_claim_1_words": round(c1_med, 1) if c1_med is not None else None,
            "legal_fortress_patents": int(arch_counts.get("Legal Fortress", 0)),
            "rd_pioneer_patents": int(arch_counts.get("R&D Pioneer", 0)),
            "commercial_blockbuster_patents": int(arch_counts.get("Commercial Blockbuster", 0)),
        },
        artifacts=[
            str(pat_out.relative_to(PROJECT_ROOT)),
            str(sem_out.relative_to(PROJECT_ROOT)),
            str(fprof_out.relative_to(PROJECT_ROOT)),
            fig3_rel,
        ],
        tables=[
            (
                "Top 15 Seminal Mature Patents: PoliTo-Leonardo `(S_Tech, S_Legal, S_Econ)` & Archetype",
                seminal_df[
                    [
                        "docdb_family_id",
                        "primary_firm",
                        "priority_year",
                        "cpc4",
                        "S_Tech",
                        "S_Legal",
                        "S_Econ",
                        "PoliTo_Composite",
                        "patent_archetype",
                        "claim_1_words",
                    ]
                ].head(15),
                15,
            ),
            ("Top 20 Corporate Portfolios on Mature PoliTo Sub-Scores", firm_profiles_df.head(20), 20),
            *(
                [("Representative EP Claim 1 XML Extraction Examples (Sample)", claim_val_df.sort_values("claim_1_words").head(10), 10)]
                if not claim_val_df.empty
                else []
            ),
        ],
        decision_questions=[
            "Inspect `top_50_seminal_patents_fortress_vs_pioneer.csv` to separate Legal Fortresses (FTO barriers) from R&D Pioneers (technical foundations).",
            "Confirm Step 3 Present Valuation (`Gate 3`) is complete before launching Step 4 (`make step4-run01 ENV=PROD`) for Ex-Ante Future Scoring.",
        ],
        report_filename=f"run_03_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
