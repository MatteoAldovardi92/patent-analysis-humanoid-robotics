# Feedback Packet — `STEP1-RUN05-PROD`

- **Date (UTC):** `2026-11-30 08:44 UTC`
- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_05_maps_and_visual_atlas.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.last_complete_year` | `2022` |
| `param.world_geojson` | `/home/jovyan/lost+found/patent-analysis-humanoid-robotics/data/world_geo/ne_110m_admin_0_countries.geojson` |
| `param.year_min` | `2000` |
| `metric.countries_in_world_table` | `46` |
| `metric.ep_supranational_share_pct` | `4.86` |
| `metric.umap_documents_mapped` | `3767` |
| `metric.umap_projection_method` | `UMAP, cosine` |
| `metric.used_world_choropleth_polygons` | `True` |
| `metric.wo_supranational_share_pct` | `7.91` |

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
| CN | 1379 | 40.122 | 20.65 | 21.71 |
| JP | 459 | 13.355 | 16.16 | 16.14 |
| US | 399 | 11.609 | 14.55 | 15.41 |
| KR | 263 | 7.652 | 23.09 | 20.99 |
| DE | 59 | 1.717 | 1.54 | 1.55 |
| AU | 58 | 1.688 | 0.7 | 0.76 |
| CA | 45 | 1.309 | 0.42 | 0.44 |
| ES | 39 | 1.135 | 0.7 | 0.57 |
| FR | 37 | 1.077 | 7.18 | 6.73 |
| RU | 35 | 1.018 | 1.41 | 1.65 |
| BR | 28 | 0.815 | 0.42 | 0.44 |
| SG | 27 | 0.786 | 0.28 | 0.22 |
| TW | 25 | 0.727 | 1.83 | 1.77 |
| MX | 24 | 0.698 | 0.56 | 0.59 |
| NZ | 19 | 0.553 | 0.14 | 0.15 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `fig_07_world_choropleth_markets_vs_origin.png` to confirm France, Japan, China, Korea, and the US render cleanly.
- [ ] Review `fig_08_temporal_stacked_cpc4_and_geo.png` for longitudinal shifts in CPC4 mix and IP5 filing offices (`2000-2022`).
- [ ] Review `fig_09_umap_semantic_density_heatmap.png` for semantic concentration peaks and white-space pockets before closing Gate 1.
