# Step 2: Competitive Landscape, Citation Networks & Spatial Spillovers

**Status:** `IMPLEMENTED` (Ready to execute after **Step 1 Gate 1**; `Run 01` gold benchmark runnable offline immediately)  
**Shared Library:** [`src/step2/competitive_metrics.py`](../src/step2/competitive_metrics.py), [`config/pipeline_config.yaml`](../config/pipeline_config.yaml) & [`config/groups_map.yaml`](../config/groups_map.yaml)  
**Primary Grounding:** [`step2_competitive_landscape_citations_and_spillovers.md`](../knowledge_lake_matteo_aldovardi/03_step_guides/step2_competitive_landscape_citations_and_spillovers.md) (`T10`, `T11`, `T30`, `T31`)

---

## 1. Sequential Intermediate Runs (`Run 01` $\to$ `Run 04`)

| Stage | Script | Environment | Key Outputs & Collaborative Gate |
| :--- | :--- | :---: | :--- |
| **Run 01** | [`scripts/run_01_applicant_harmonization.py`](scripts/run_01_applicant_harmonization.py) | Local (`--offline-gold-only`) & PATSTAT `PROD` | Benchmarks `dictionary` vs. `cleanco` + `groups_map.yaml` on `PATSTAT_500_label_datav4.csv` (Pairwise $P/R/F_1$ & V-measure), extracts applicants (`applt_seq_nr > 0`), tabulates `psn_sector`, and exports top 200 assignees + merged variant audit. **Gate:** Populate verified parent $\to$ regex rules in [`config/groups_map.yaml`](../config/groups_map.yaml) and re-verify (`CACHE=1`). |
| **Run 02** | [`scripts/run_02_concentration_and_entry_exit.py`](scripts/run_02_concentration_and_entry_exit.py) | PATSTAT `PROD` | All 6 Liston-Heyes & Pilkington metrics ($CR_4$, $CR_8$, $HH$, $1/HH$, $CV$, Gini, Lotka $L$), rolling `WINDOW` consolidation, Kendall $\tau_b$ & 2D country map, chunked global `first_patent_year` (*de alio* vs. *de novo* entry + masked disappearance rate), and 5-year subfield growth. **Gate:** Diagnose lifecycle concentration & PEST entry shocks. |
| **Run 03** | [`scripts/run_03_ep_citations_and_npl_science.py`](scripts/run_03_ep_citations_and_npl_science.py) | PATSTAT `PROD` | `EP`-controlled citation bridge (`TLS201` $\to$ `TLS211` $\to$ `TLS212`), 3-key `TLS215` $X/I/Y/A$ deduplication, `APP` inter-firm graph, **"Tchibo Anomaly"** upstream component specialist screen, forward citation lags, and `TLS214` NPL (`cited_npl_publn_id != "0"`) science lag $\Delta t_{\text{science}}$. **Gate:** Flag upstream component gatekeepers for Step 3–4. |
| **Run 04** | [`scripts/run_04_jth_spatial_spillovers.py`](scripts/run_04_jth_spatial_spillovers.py) | PATSTAT `PROD` + `geopandas` | Modal inventor `NUTS 3` (`invt_seq_nr > 0`, DOCDB family borrowing, `NUTS 2021` string-length check preserving `nuts_level = 4` REGPAT), HQ vs. R&D region audit, JTH (1993) same-year cohort test (with & without self-citations), and `EPSG:3035` 5-band distance decay + hub flows. **Gate:** Close **Gate 2**. |

---

## 2. Quick Commands

```bash
# Offline gold-standard benchmark (runs locally in ~1s):
make step2-run01-gold

# Live PATSTAT PROD sequence:
make step2-run01 ENV=PROD
# -> Review top_200_assignees_for_groups_review.csv, edit config/groups_map.yaml, then re-audit:
make step2-run01 ENV=PROD CACHE=1
make step2-run02 ENV=PROD
make step2-run03 ENV=PROD
make step2-run04 ENV=PROD
```
