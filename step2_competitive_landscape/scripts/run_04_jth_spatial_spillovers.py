"""Step 2 — Run 04: JTH (1993) NUTS-3 Spatial Econometrics & Knowledge Spillovers (`T31`).

Implements (`31_knowledge_spillovers.ipynb`):
1. Loads Eurostat `NUTS 2021` GeoJSON layers in `EPSG:3035` (`nutsrg_0`, `nutsrg_2`, `nutsrg_3`)
   and computes `.representative_point()` coordinates in metres (`T31 [cell 5, 53]`).
2. Extracts inventors (`invt_seq_nr > 0`), parses NUTS hierarchy from string length (`len >= 4` / `len == 5`,
   bypassing the `nuts_level == 4` OECD REGPAT trap!), validates against `NUTS 2021`, and rescues
   missing `WO`/`US`/`DE` locations via **DOCDB Family Borrowing** (`inventors_of`, `T31 [cell 16]`).
3. Assigns modal inventor region per application (`min(invt_seq_nr)` tie-breaker) and compares
   Applicant HQ Country vs. Main Inventor `NUTS 2` Region (`T31 [cell 20-22]`).
4. Runs the **Jaffe-Trajtenberg-Henderson (1993) Localisation Test** across `ctry`, `nuts2`, `nuts3`
   (`applicant` vs. `examiner` vs. same-year `by chance`), BOTH with and without intra-firm self-citations (`[cell 57]`).
5. Computes Euclidean distance decay in `EPSG:3035` across 5 distance bands (`same NUTS 3` to `> 600 km`)
   and decomposes `going_out` vs. `coming_in` citation flows around the top European robotics hub.

Outputs (`step2_competitive_landscape/outputs/run_04_spatial_spillovers/<env>/`):
    - top_european_nuts2_hubs.csv
    - applicant_hq_vs_inventor_region.csv
    - jth_localisation_table.csv
    - epsg3035_distance_decay_bands.csv
    - main_hub_partner_flows.csv
    - fig_04_jth_localisation_and_decay.png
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
    compute_epsg3035_distance_decay,
    harmonize_name,
    locate_modal_inventor_regions,
    resolve_inventors_with_docdb_borrowing,
    run_jth_localisation_suite,
)


def load_nuts2021_points_and_ids(spatial_cfg: dict) -> tuple[set[str], set[str], pd.DataFrame, dict[str, str]]:
    """Load Eurostat `NUTS 2021` `EPSG:3035` layers (`nutsrg_2`, `nutsrg_3`) via `geopandas` (`T31 [cell 5]`)."""
    import geopandas as gpd

    geo_dir = PROJECT_ROOT / str(spatial_cfg.get("local_geo_dir", "data/nuts2021"))
    url_tpl = str(
        spatial_cfg.get(
            "eurostat_url_template",
            "https://raw.githubusercontent.com/eurostat/Nuts2json/master/pub/v2/2021/3035/10M/{layer}.json",
        )
    )
    crs = int(spatial_cfg.get("crs_epsg", 3035))

    def _read(layer_name: str):
        local_p = geo_dir / f"{layer_name}.json"
        src = str(local_p) if local_p.exists() else url_tpl.format(layer=layer_name)
        gdf = gpd.read_file(src).set_crs(crs, allow_override=True)
        return gdf.rename(columns={"id": "nuts_id", "na": "name"})

    nuts2 = _read("nutsrg_2")
    nuts3 = _read("nutsrg_3")
    pts3 = nuts3.set_index("nuts_id").representative_point()
    xy3 = pd.DataFrame({"x": pts3.x, "y": pts3.y}, index=pts3.index)
    nuts2_names = dict(zip(nuts2["nuts_id"], nuts2["name"]))
    return set(nuts2["nuts_id"]), set(nuts3["nuts_id"]), xy3, nuts2_names


def plot_jth_and_decay(jth_df: pd.DataFrame, decay_df: pd.DataFrame, out_path: Path) -> str:
    """Plot JTH Localisation (All vs. Excl. Self-Citations) & 5-Band `EPSG:3035` Distance Decay (`T31 [cell 50, 53]`)."""
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.0), gridspec_kw={"width_ratios": [1.05, 1.05, 1.15]})

    base_jth = jth_df[~jth_df["exclude_same_firm"]].reset_index(drop=True) if not jth_df.empty else pd.DataFrame()
    ext_jth = jth_df[jth_df["exclude_same_firm"]].reset_index(drop=True) if not jth_df.empty else pd.DataFrame()

    ymax_jth = 78.0
    if not jth_df.empty:
        max_pct = float(
            jth_df[["applicant_obs_pct", "examiner_obs_pct", "applicant_chance_pct"]].max().max()
        )
        ymax_jth = max(75.0, max_pct * 1.18)

    def _draw_jth_panel(ax, sub_df: pd.DataFrame, title: str, show_ylabel: bool = True) -> None:
        if sub_df.empty:
            return
        x = np.arange(len(sub_df))
        w = 0.26
        b_app = ax.bar(x - w, sub_df["applicant_obs_pct"], width=w, color=POLITO_COLORS["orange"], label="Applicant (APP)")
        ax.bar(x, sub_df["examiner_obs_pct"], width=w, color=POLITO_COLORS["blue"], label="Examiner (SEA/ISR)")
        ax.bar(x + w, sub_df["applicant_chance_pct"], width=w, color=POLITO_COLORS["grey"], label="By chance (Cohort)")
        for bar, val in zip(b_app, sub_df["applicant_obs_pct"]):
            v = float(val)
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                v + 1.4,
                f"{v:.1f}%",
                ha="center",
                va="bottom",
                fontsize=7.6,
                fontweight="bold",
                color="#8B3A00",
            )
        if "applicant_citations_used" in sub_df.columns:
            xlabels = [
                f"{str(lv).upper()}\n(n={int(n)})"
                for lv, n in zip(sub_df["level"], sub_df["applicant_citations_used"])
            ]
        else:
            xlabels = sub_df["level"].str.upper().tolist()
        ax.set_xticks(x)
        ax.set_xticklabels(xlabels, fontsize=8.5)
        ax.set_ylim(0, ymax_jth)
        if show_ylabel:
            ax.set_ylabel("Co-Located Citation Share (%)")
        ax.set_title(title, fontweight="bold")
        ax.legend(frameon=False, fontsize=7.8, loc="upper right")
        ax.grid(axis="y", alpha=0.25)

    _draw_jth_panel(axes[0], base_jth, "JTH Localisation: All APP Citations", show_ylabel=True)
    _draw_jth_panel(axes[1], ext_jth, "JTH Localisation: Excl. Self-Citations", show_ylabel=False)

    if not decay_df.empty:
        x2 = np.arange(len(decay_df))
        w2 = 0.36
        axes[2].bar(x2 - w2 / 2, decay_df["applicant_obs_pct"], width=w2, color=POLITO_COLORS["navy"], label="Observed (APP)")
        axes[2].bar(x2 + w2 / 2, decay_df["by_chance_pct"], width=w2, color=POLITO_COLORS["grey"], label="By chance (Cohort)")
        axes[2].set_xticks(x2)
        axes[2].set_xticklabels(decay_df["distance_band"], rotation=18, ha="right", fontsize=8.5)
        axes[2].set_ylabel("Share of Located EU Citations (%)")
        n_nuts3 = (
            int(base_jth.loc[base_jth["level"] == "nuts3", "applicant_citations_used"].iloc[0])
            if (not base_jth.empty and "applicant_citations_used" in base_jth.columns and (base_jth["level"] == "nuts3").any())
            else None
        )
        decay_title = (
            f"Distance Decay (EPSG:3035, All APP n={n_nuts3})"
            if n_nuts3 is not None
            else "Distance Decay Across 5 Bands (EPSG:3035)"
        )
        axes[2].set_title(decay_title, fontweight="bold")
        axes[2].legend(frameon=False, fontsize=7.8, loc="upper right")
        axes[2].grid(axis="y", alpha=0.25)

    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 2 Run 04: JTH (1993) NUTS-3 spatial spillovers.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--groups-map", default=str(DEFAULT_GROUPS_MAP), help="Path to config/groups_map.yaml.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute JTH & distance decay from cached CSVs.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    groups_map = load_groups_map(args.groups_map)

    s1, s2 = pipe_cfg["step1"], pipe_cfg["step2"]
    sp_cfg = s2["spatial"]
    year_min, last_complete = int(s1["year_min"]), int(s1["last_complete_year"])
    method = str(s2.get("name_cleaning_method", "cleanco"))
    bands = [float(b) for b in sp_cfg["distance_bands_km"]]
    band_labels = [str(lbl) for lbl in sp_cfg["distance_band_labels"]]
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP2_DIR, "run_04_spatial_spillovers", env=env)
    ep_cache = out_dir / "raw_ep_apps.csv"
    pairs_cache = out_dir / "raw_citation_pairs.csv"
    inv_sample_cache = out_dir / "raw_sample_fam_inventors.csv"
    inv_cited_cache = out_dir / "raw_cited_fam_inventors.csv"
    xy3_cache = out_dir / "nuts3_xy_3035.csv"
    n2_names_cache = out_dir / "nuts2_names.csv"

    if args.from_cache and ep_cache.exists() and pairs_cache.exists() and xy3_cache.exists():
        ep_df = pd.read_csv(ep_cache)
        pairs_df = pd.read_csv(pairs_cache)
        inv_sample_raw = pd.read_csv(inv_sample_cache)
        inv_cited_raw = pd.read_csv(inv_cited_cache) if inv_cited_cache.exists() else pd.DataFrame()
        xy3 = pd.read_csv(xy3_cache).set_index("nuts_id")
        n2_df = pd.read_csv(n2_names_cache)
        nuts2_names = dict(zip(n2_df["nuts_id"], n2_df["name"]))
        nuts2_ids, nuts3_ids = set(nuts2_names.keys()), set(xy3.index)
    else:
        print("[Step 2 Run 04] Loading Eurostat NUTS 2021 (`EPSG:3035`) & connecting to PATSTAT ...")
        nuts2_ids, nuts3_ids, xy3, nuts2_names = load_nuts2021_points_and_ids(sp_cfg)
        xy3.reset_index().to_csv(xy3_cache, index=False)
        pd.DataFrame({"nuts_id": list(nuts2_names.keys()), "name": list(nuts2_names.values())}).to_csv(n2_names_cache, index=False)

        patstat, db = connect_patstat(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()

        models = patstat_models()
        TLS201, TLS206, TLS207 = models["TLS201_APPLN"], models["TLS206_PERSON"], models["TLS207_PERS_APPLN"]
        TLS211, TLS212 = models["TLS211_PAT_PUBLN"], models["TLS212_CITATION"]

        ep_df = query_in_chunks(
            patstat,
            fam_ids,
            lambda ch: db.query(
                TLS201.appln_id,
                TLS201.docdb_family_id,
                TLS201.appln_auth,
                TLS201.appln_filing_year,
            ).filter(
                TLS201.appln_id < 900_000_000,
                TLS201.appln_auth == "EP",
                TLS201.appln_filing_year.between(year_min, last_complete),
                TLS201.ipr_type == "PI" if strict_pi else True,
                TLS201.docdb_family_id.in_(ch),
            ),
            chunk_size=2500,
        )
        ep_ids = ep_df["appln_id"].astype(int).tolist() if not ep_df.empty else []

        # Attach first applicant (`psn_name`, `person_ctry_code`)
        own_df = query_in_chunks(
            patstat,
            ep_ids,
            lambda ch: (
                db.query(TLS207.appln_id, TLS206.psn_name, TLS206.person_ctry_code, TLS207.applt_seq_nr)
                .join(TLS206, TLS206.person_id == TLS207.person_id)
                .filter(TLS207.appln_id.in_(ch), TLS207.applt_seq_nr > 0)
            ),
            chunk_size=2500,
        )
        if not own_df.empty:
            f_own = own_df.sort_values(["appln_id", "applt_seq_nr"]).drop_duplicates("appln_id")
            ep_df = ep_df.merge(f_own[["appln_id", "psn_name", "person_ctry_code"]], on="appln_id", how="left")
        else:
            ep_df["psn_name"] = "UNKNOWN"
            ep_df["person_ctry_code"] = ""

        def _fetch_fam_inventors(fams_list: list[int]) -> pd.DataFrame:
            return query_in_chunks(
                patstat,
                fams_list,
                lambda ch: (
                    db.query(
                        TLS201.docdb_family_id,
                        TLS201.appln_id.label("member_id"),
                        TLS207.invt_seq_nr,
                        TLS206.person_id,
                        TLS206.person_ctry_code,
                        TLS206.nuts,
                        TLS206.nuts_level,
                    )
                    .join(TLS207, TLS207.appln_id == TLS201.appln_id)
                    .join(TLS206, TLS206.person_id == TLS207.person_id)
                    .filter(TLS201.appln_id < 900_000_000, TLS207.invt_seq_nr > 0, TLS201.docdb_family_id.in_(ch))
                ),
                chunk_size=2500,
            )

        sample_fams = ep_df["docdb_family_id"].astype(int).unique().tolist() if not ep_df.empty else []
        inv_sample_raw = _fetch_fam_inventors(sample_fams)

        # Backward citations collapsed to `(appln_id, cited_appln_id)` pairs (`T31 [cell 30-32]`)
        pubs_df = query_in_chunks(
            patstat,
            ep_ids,
            lambda ch: db.query(TLS211.pat_publn_id, TLS211.appln_id).filter(TLS211.appln_id.in_(ch)),
            chunk_size=2500,
        )
        pub_ids = pubs_df["pat_publn_id"].astype(int).unique().tolist() if not pubs_df.empty else []
        cit_raw = query_in_chunks(
            patstat,
            pub_ids,
            lambda ch: (
                db.query(
                    TLS211.appln_id,
                    TLS212.cited_pat_publn_id,
                    TLS212.citn_origin,
                )
                .join(TLS212, TLS212.pat_publn_id == TLS211.pat_publn_id)
                .filter(TLS211.pat_publn_id.in_(ch), TLS212.cited_pat_publn_id > 0, TLS212.cited_pat_publn_id < 900_000_000)
            ),
            chunk_size=2500,
        )
        if not cit_raw.empty:
            c_pub_ids = cit_raw["cited_pat_publn_id"].astype(int).unique().tolist()
            c_apps = query_in_chunks(
                patstat,
                c_pub_ids,
                lambda ch: (
                    db.query(
                        TLS211.pat_publn_id.label("cited_pat_publn_id"),
                        TLS201.appln_id.label("cited_appln_id"),
                        TLS201.docdb_family_id.label("cited_family"),
                        TLS201.appln_auth.label("cited_auth"),
                        TLS201.appln_filing_year.label("cited_year"),
                    )
                    .join(TLS201, TLS201.appln_id == TLS211.appln_id)
                    .filter(TLS211.pat_publn_id.in_(ch), TLS201.appln_id < 900_000_000)
                ),
                chunk_size=2500,
            )
            cit = cit_raw.merge(c_apps, on="cited_pat_publn_id", how="inner")
            cit = cit.merge(
                ep_df[["appln_id", "docdb_family_id", "appln_filing_year"]].rename(
                    columns={"docdb_family_id": "citing_family", "appln_filing_year": "citing_year"}
                ),
                on="appln_id",
                how="inner",
            )
            cit = cit[(cit["citing_family"] != cit["cited_family"]) & (cit["cited_year"] < 9999)]
            pairs_df = (
                cit.groupby(["appln_id", "cited_appln_id", "cited_family", "cited_auth"], as_index=False)
                .agg(
                    citing_year=("citing_year", "first"),
                    cited_year=("cited_year", "first"),
                    by_applicant=("citn_origin", lambda s: (s.astype(str).str.strip() == "APP").any()),
                )
            )
            pairs_df["origin"] = np.where(pairs_df["by_applicant"], "applicant", "examiner")

            # Attach first applicant on cited applications for the `[cell 57]` self-citation exclusion check!
            cited_app_ids = pairs_df["cited_appln_id"].astype(int).unique().tolist()
            cited_own = query_in_chunks(
                patstat,
                cited_app_ids,
                lambda ch: (
                    db.query(TLS207.appln_id.label("cited_appln_id"), TLS206.psn_name.label("cited_psn_name"), TLS207.applt_seq_nr)
                    .join(TLS206, TLS206.person_id == TLS207.person_id)
                    .filter(TLS207.appln_id.in_(ch), TLS207.applt_seq_nr > 0)
                ),
                chunk_size=2500,
            )
            if not cited_own.empty:
                c_first = cited_own.sort_values(["cited_appln_id", "applt_seq_nr"]).drop_duplicates("cited_appln_id")
                pairs_df = pairs_df.merge(c_first[["cited_appln_id", "cited_psn_name"]], on="cited_appln_id", how="left")
            else:
                pairs_df["cited_psn_name"] = ""

            cited_fams = pairs_df["cited_family"].astype(int).unique().tolist()
            inv_cited_raw = _fetch_fam_inventors(cited_fams)
        else:
            pairs_df, inv_cited_raw = pd.DataFrame(), pd.DataFrame()

        ep_df.to_csv(ep_cache, index=False)
        pairs_df.to_csv(pairs_cache, index=False)
        inv_sample_raw.to_csv(inv_sample_cache, index=False)
        inv_cited_raw.to_csv(inv_cited_cache, index=False)

    # Resolve DOCDB family borrowing & modal regions (`T31 [cell 16, 20]`)
    inv_sample, sample_borrow_stats = resolve_inventors_with_docdb_borrowing(
        ep_df, inv_sample_raw, nuts2_ids, nuts3_ids
    )
    ep_loc = ep_df.set_index("appln_id").join(locate_modal_inventor_regions(inv_sample), how="left")
    ep_loc["firm"] = ep_loc["psn_name"].fillna("UNKNOWN").map(lambda n: harmonize_name(n, method=method, groups_map=groups_map))

    # Top European NUTS 2 hubs (`who_invents`, `T31 [cell 24-26]`)
    if not inv_sample.empty:
        inv_with_firm = inv_sample.merge(ep_loc.reset_index()[["appln_id", "firm"]], on="appln_id", how="left")
        hub_counts = (
            inv_with_firm.dropna(subset=["nuts2"])
            .drop_duplicates(["appln_id", "nuts2"])
            .groupby("nuts2", as_index=False)
            .agg(ep_applications=("appln_id", "nunique"))
            .sort_values("ep_applications", ascending=False)
        )
        hub_counts["region_name"] = hub_counts["nuts2"].map(nuts2_names).fillna("")
        top_firms_per_reg = (
            inv_with_firm.dropna(subset=["nuts2"])
            .drop_duplicates(["appln_id", "nuts2", "firm"])
            .groupby(["nuts2", "firm"])["appln_id"]
            .nunique()
            .reset_index()
            .sort_values(["nuts2", "appln_id"], ascending=[True, False])
            .groupby("nuts2")
            .head(3)
            .groupby("nuts2")
            .apply(lambda g: ", ".join(f"{r['firm']} ({r['appln_id']})" for _, r in g.iterrows()), include_groups=False)
        )
        hub_counts["main_applicants"] = hub_counts["nuts2"].map(top_firms_per_reg).fillna("")
    else:
        hub_counts = pd.DataFrame(columns=["nuts2", "region_name", "ep_applications", "main_applicants"])

    # Applicant HQ vs. Main Inventor NUTS 2 Region (`T31 [cell 22]`)
    hq_rows = []
    if not ep_loc.empty:
        for firm, grp in ep_loc.groupby("firm"):
            if firm == "UNKNOWN" or len(grp) < 2:
                continue
            applt_ctry = grp["person_ctry_code"].fillna("").str.strip().replace("", np.nan).dropna()
            modal_hq = applt_ctry.value_counts().index[0] if not applt_ctry.empty else ""
            n2_s = grp["nuts2"].dropna()
            main_n2 = n2_s.value_counts().index[0] if not n2_s.empty else ""
            n2_share = round(100.0 * (n2_s == main_n2).mean(), 1) if main_n2 else np.nan
            hq_rows.append(
                {
                    "firm": firm,
                    "ep_applications": len(grp),
                    "applicant_hq_ctry": modal_hq,
                    "main_inventor_nuts2": f"{main_n2} {nuts2_names.get(main_n2, '')}".strip(),
                    "share_in_main_nuts2_pct": n2_share,
                }
            )
    hq_vs_inv_df = pd.DataFrame(hq_rows).sort_values("ep_applications", ascending=False).head(20) if hq_rows else pd.DataFrame()

    # Locate cited applications & run JTH + Distance Decay
    if not pairs_df.empty and not inv_cited_raw.empty:
        cited_app_fam = pairs_df[["cited_appln_id", "cited_family", "cited_auth"]].drop_duplicates().rename(
            columns={"cited_appln_id": "appln_id", "cited_family": "docdb_family_id", "cited_auth": "appln_auth"}
        )
        inv_cited, cited_borrow_stats = resolve_inventors_with_docdb_borrowing(
            cited_app_fam, inv_cited_raw, nuts2_ids, nuts3_ids
        )
        cited_loc = locate_modal_inventor_regions(inv_cited)

        cites_df = (
            pairs_df.join(ep_loc[["ctry", "nuts2", "nuts3", "firm"]].add_suffix("_citing"), on="appln_id")
            .join(cited_loc[["ctry", "nuts2", "nuts3"]].add_suffix("_cited"), on="cited_appln_id")
        )
        cites_df["firm_cited"] = cites_df["cited_psn_name"].fillna("").map(
            lambda n: harmonize_name(n, method=method, groups_map=groups_map) if str(n).strip() else np.nan
        )

        jth_all = run_jth_localisation_suite(cites_df, ep_loc, exclude_same_firm=False)
        jth_ext = run_jth_localisation_suite(cites_df, ep_loc, exclude_same_firm=True)
        jth_df = pd.concat([jth_all, jth_ext], ignore_index=True)

        decay_df, decay_stats = compute_epsg3035_distance_decay(
            cites_df, ep_loc, xy3, bands=bands, band_labels=band_labels, exclude_same_firm=False
        )

        # Main Hub `going_out` vs. `coming_in` (`T31 [cell 42]`)
        if not hub_counts.empty:
            main_hub = str(hub_counts["nuts2"].iloc[0])
            app_n2 = cites_df[(cites_df["origin"] == "applicant") & cites_df["nuts2_citing"].notna() & cites_df["nuts2_cited"].notna()]
            out_flows = app_n2[(app_n2["nuts2_cited"] == main_hub) & (app_n2["nuts2_citing"] != main_hub)].groupby("nuts2_citing").size()
            in_flows = app_n2[(app_n2["nuts2_citing"] == main_hub) & (app_n2["nuts2_cited"] != main_hub)].groupby("nuts2_cited").size()
            hub_flows_df = pd.DataFrame({"knowledge_going_out": out_flows, "knowledge_coming_in": in_flows}).fillna(0).astype(int)
            hub_flows_df["total_exchange"] = hub_flows_df["knowledge_going_out"] + hub_flows_df["knowledge_coming_in"]
            hub_flows_df = hub_flows_df.sort_values("total_exchange", ascending=False).reset_index().rename(columns={"index": "partner_nuts2"})
            hub_flows_df["partner_name"] = hub_flows_df["partner_nuts2"].map(nuts2_names).fillna("")
            hub_flows_df["focal_hub"] = main_hub
        else:
            hub_flows_df = pd.DataFrame()
    else:
        cited_borrow_stats = {"borrowed_applications": 0}
        jth_df, decay_df, hub_flows_df = pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
        decay_stats = {"n_located_nuts3_applicant_cites": 0, "median_distance_km": None}

    hub_out = out_dir / "top_european_nuts2_hubs.csv"
    hq_out = out_dir / "applicant_hq_vs_inventor_region.csv"
    jth_out = out_dir / "jth_localisation_table.csv"
    dec_out = out_dir / "epsg3035_distance_decay_bands.csv"
    flw_out = out_dir / "main_hub_partner_flows.csv"

    hub_counts.to_csv(hub_out, index=False)
    hq_vs_inv_df.to_csv(hq_out, index=False)
    jth_df.to_csv(jth_out, index=False)
    decay_df.to_csv(dec_out, index=False)
    hub_flows_df.to_csv(flw_out, index=False)

    fig4_rel = plot_jth_and_decay(jth_df, decay_df, out_dir / "fig_04_jth_localisation_and_decay.png")

    write_step_feedback_packet(
        STEP2_DIR,
        out_dir,
        run_id=f"STEP2-RUN04-{env}",
        script="step2_competitive_landscape/scripts/run_04_jth_spatial_spillovers.py",
        env=env,
        parameters={"nuts_year": 2021, "crs_epsg": 3035, "distance_bands_km": bands},
        metrics={
            "sample_apps_borrowed_nuts": sample_borrow_stats["borrowed_applications"],
            "cited_apps_borrowed_nuts": cited_borrow_stats.get("borrowed_applications", 0),
            "regpat_nuts_level4_rows_retained": sample_borrow_stats.get("regpat_nuts_level4_rows_retained", 0),
            **decay_stats,
        },
        artifacts=[
            str(hub_out.relative_to(PROJECT_ROOT)),
            str(hq_out.relative_to(PROJECT_ROOT)),
            str(jth_out.relative_to(PROJECT_ROOT)),
            str(dec_out.relative_to(PROJECT_ROOT)),
            str(flw_out.relative_to(PROJECT_ROOT)),
            fig4_rel,
        ],
        tables=[
            ("Top 15 European Robotics Inventor Hubs (`NUTS 2`)", hub_counts.head(15), 15),
            ("Applicant HQ Country vs. Main Inventor `NUTS 2` Region", hq_vs_inv_df.head(15), 15),
            ("JTH (1993) Localisation Test (All vs. Excluding Intra-Firm Self-Citations)", jth_df, 10),
            ("`EPSG:3035` Distance Decay Across 5 Bands (`APP` Citations)", decay_df, 10),
            ("Main European Hub Inflows & Outflows", hub_flows_df.head(12), 12),
        ],
        decision_questions=[
            "Compare `jth_localisation_table.csv` with vs. without intra-firm self-citations (`exclude_same_firm=True`).",
            "Identify the top European robotics hubs where Electrolux AB (HQ in Sweden / R&D in Italy & Europe) has geographic proximity.",
            "Sign off Gate 2 in `PROGRESS_BOARD.md` and proceed to Step 3 (`make step3-run01 ENV=PROD`).",
        ],
        report_filename=f"run_04_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
