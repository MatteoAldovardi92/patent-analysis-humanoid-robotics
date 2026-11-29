# Step 1: Macro-Technological Landscape, Sector Dynamics & EPAB Dynamic NLP

**Status:** `IMPLEMENTED` (Gate 0 `DONE` with `3,801` frozen families; ready to execute `Run 01` $\to$ `Run 04`)  
**Shared Library:** [`src/step1/macro_metrics.py`](../src/step1/macro_metrics.py) & [`config/pipeline_config.yaml`](../config/pipeline_config.yaml)  
**Primary Grounding:** [`step1_macro_landscape_and_epab_nlp.md`](../knowledge_lake_matteo_aldovardi/03_step_guides/step1_macro_landscape_and_epab_nlp.md) (`T02`, `T10`, `T20`, `T21`)

---

## 1. Sequential Intermediate Runs (`Run 01` $\to$ `Run 04`)

Every script produces intermediate CSVs, PNG charts, `run_manifest.json`, `feedback_packet.md`, and a draft report in `reports/` so we can evaluate each stage together before advancing:

| Stage | Script | Environment | Key Outputs & Collaborative Gate |
| :--- | :--- | :---: | :--- |
| **Run 01** | [`scripts/run_01_temporal_dynamics_and_baseline.py`](scripts/run_01_temporal_dynamics_and_baseline.py) | PATSTAT `TEST` $\to$ `PROD` | Dual-unit (`docdb_family_id` & `appln_id`) annual volume, cumulative % growth & CAGR vs. global PATSTAT `PI` baseline, `scope_profile` (`WO` + `W%` PCT share, mature grant rate), and citation skewness. **Gate:** Lock `last_complete_year` in [`config/pipeline_config.yaml`](../config/pipeline_config.yaml). |
| **Run 02** | [`scripts/run_02_technology_mix_and_maturity.py`](scripts/run_02_technology_mix_and_maturity.py) | PATSTAT `TEST` $\to$ `PROD` | Equal-split fractional `CPC4` ($1/K$) with official `CPCTitleList` titles, rescaled `TLS230`/`TLS901` WIPO 35-field & 5-sector mix (`w / w_total`), `SRTA`, WIPO/IPOS **Innovation Maturity Matrix** ($R$ vs. $\log_{10}\sum w_i$), and Electrolux 5-Pillar (`H1`/`H2`) coverage. **Gate:** Confirm Hot vs. Emerging subfields. |
| **Run 03** | [`scripts/run_03_geography_markets_vs_origin.py`](scripts/run_03_geography_markets_vs_origin.py) | PATSTAT `TEST` $\to$ `PROD` | Application-level IP5 + `WO` destination shares (`sum = 100%`) vs. overlapping family counts, fractional `applicant` & `inventor` country shares (`func.trim`), missing-country audit, and **DOCDB Family Borrowing** sensitivity. **Gate:** Quantify `CN`/`JP` domestic missingness recovery. |
| **Run 04** | [`scripts/run_04_epab_fulltext_and_bertopic.py`](scripts/run_04_epab_fulltext_and_bertopic.py) | EPAB + PATSTAT `PROD` | Streams English EP full text via `EPABClient` (handling `B1` missing abstract & caching `claims` for Step 3), fits reproducible `BERTopic` (`graziasveva93/sbert-adapt-ub`, `UMAP(random_state=42)`, `HDBSCAN`, no `min_df`), and plots `pd.crosstab` topic evolution (`Topic -1` excluded). **Gate:** Tune `sector_stop_words` / `min_cluster_size` (`CACHE=1`). |
| **Run 05** | [`scripts/run_05_maps_and_visual_atlas.py`](scripts/run_05_maps_and_visual_atlas.py) | Offline (cached `Run 02–04`) | Generates side-by-side **World Geographical Choropleth Heatmaps** (Target Filing Markets vs. Internationally Visible R&D Origin, Natural Earth 110m via `geopandas`), `T02` / Lecture 12 `100%` stacked temporal trends (`CPC4`, `IP5`, origin countries), and a **2D UMAP Semantic Density Heatmap** from `Run 04` embeddings. **Gate:** Close **Gate 1**. |

---

## 2. Quick Commands

```bash
make step1-run01 ENV=TEST
make step1-run01 ENV=PROD
make step1-run02 ENV=PROD
make step1-run03 ENV=PROD
make step1-run04 ENV=PROD INCLUDE_PATSTAT=1
make step1-run05 ENV=PROD

# Re-run BERTopic offline after tuning stop words or cluster size in config/pipeline_config.yaml:
make step1-run04 ENV=PROD CACHE=1
make step1-run05 ENV=PROD
```
