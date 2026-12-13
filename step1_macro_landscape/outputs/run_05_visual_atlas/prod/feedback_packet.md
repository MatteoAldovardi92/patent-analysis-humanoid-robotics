# Feedback Packet — `STEP1-RUN05-PROD`

- **Date (UTC):** `2026-12-13 10:22 UTC`
- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_05_maps_and_visual_atlas.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.last_complete_year` | `2022` |
| `param.world_geojson` | `/home/jovyan/lost+found/patent-analysis-humanoid-robotics/data/world_geo/ne_110m_admin_0_countries.geojson` |
| `param.year_min` | `2000` |
| `metric.countries_in_world_table` | `49` |
| `metric.ep_supranational_share_pct` | `5.64` |
| `metric.umap_documents_mapped` | `4025` |
| `metric.umap_projection_method` | `UMAP, cosine` |
| `metric.used_world_choropleth_polygons` | `True` |
| `metric.wo_supranational_share_pct` | `8.28` |

## 2. Generated Artifacts

- `step1_macro_landscape/outputs/run_05_visual_atlas/prod/world_markets_vs_origin_table.csv`
- `step1_macro_landscape/outputs/run_05_visual_atlas/prod/cpc4_annual_shares_100pct.csv`
- `step1_macro_landscape/outputs/run_05_visual_atlas/prod/ip5_annual_shares_100pct.csv`
- `step1_macro_landscape/outputs/run_05_visual_atlas/prod/fig_07_world_choropleth_markets_vs_origin.png`
- `step1_macro_landscape/outputs/run_05_visual_atlas/prod/fig_08_temporal_stacked_cpc4_and_geo.png`
- `step1_macro_landscape/outputs/run_05_visual_atlas/prod/umap_2d_coordinates.csv`
- `step1_macro_landscape/outputs/run_05_visual_atlas/prod/fig_09_umap_semantic_density_heatmap.png`

## 3. Empirical Tables & Samples for Review

### Top 15 Countries: Target Filing Markets vs. R&D Origin (ISO-2)

| iso2 | market_applications | market_share_pct | applicant_borrowed_share_pct | inventor_borrowed_share_pct |
| :--- | :--- | :--- | :--- | :--- |
| CN | 1465 | 37.079 | 20.56 | 21.57 |
| JP | 575 | 14.553 | 19.6 | 19.54 |
| US | 500 | 12.655 | 13.85 | 14.63 |
| KR | 323 | 8.175 | 23.51 | 21.46 |
| DE | 92 | 2.329 | 1.32 | 1.33 |
| AU | 59 | 1.493 | 0.61 | 0.66 |
| CA | 47 | 1.19 | 0.36 | 0.38 |
| ES | 39 | 0.987 | 0.61 | 0.49 |
| FR | 37 | 0.936 | 6.18 | 5.82 |
| RU | 35 | 0.886 | 1.21 | 1.42 |
| BR | 28 | 0.709 | 0.36 | 0.38 |
| SG | 27 | 0.683 | 0.24 | 0.19 |
| TW | 26 | 0.658 | 1.58 | 1.52 |
| MX | 24 | 0.607 | 0.48 | 0.51 |
| NZ | 19 | 0.481 | 0.12 | 0.13 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `fig_07_world_choropleth_markets_vs_origin.png` to confirm France, Japan, China, Korea, and the US render cleanly.
- [ ] Review `fig_08_temporal_stacked_cpc4_and_geo.png` for longitudinal shifts in CPC4 mix and IP5 filing offices (`2000-2022`).
- [ ] Review `fig_09_umap_semantic_density_heatmap.png` for semantic concentration peaks and white-space pockets before closing Gate 1.
