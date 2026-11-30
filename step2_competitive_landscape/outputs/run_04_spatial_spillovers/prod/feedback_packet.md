# Feedback Packet — `STEP2-RUN04-PROD`

- **Date (UTC):** `2026-11-30 09:10 UTC`
- **Environment:** `PROD`
- **Script:** `step2_competitive_landscape/scripts/run_04_jth_spatial_spillovers.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.crs_epsg` | `3035` |
| `param.distance_bands_km` | `[-1.0, 1.0, 100.0, 300.0, 600.0, 10000.0]` |
| `param.nuts_year` | `2021` |
| `metric.cited_apps_borrowed_nuts` | `43` |
| `metric.median_distance_km` | `11.1` |
| `metric.n_located_nuts3_applicant_cites` | `27` |
| `metric.regpat_nuts_level4_rows_retained` | `0` |
| `metric.sample_apps_borrowed_nuts` | `0` |
| `metric.within_100km_chance_pct` | `56.32` |
| `metric.within_100km_obs_pct` | `66.67` |

## 2. Generated Artifacts

- `step2_competitive_landscape/outputs/run_04_spatial_spillovers/prod/top_european_nuts2_hubs.csv`
- `step2_competitive_landscape/outputs/run_04_spatial_spillovers/prod/applicant_hq_vs_inventor_region.csv`
- `step2_competitive_landscape/outputs/run_04_spatial_spillovers/prod/jth_localisation_table.csv`
- `step2_competitive_landscape/outputs/run_04_spatial_spillovers/prod/epsg3035_distance_decay_bands.csv`
- `step2_competitive_landscape/outputs/run_04_spatial_spillovers/prod/main_hub_partner_flows.csv`
- `step2_competitive_landscape/outputs/run_04_spatial_spillovers/prod/fig_04_jth_localisation_and_decay.png`

## 3. Empirical Tables & Samples for Review

### Top 15 European Robotics Inventor Hubs (`NUTS 2`)

| nuts2 | ep_applications | region_name | main_applicants |
| :--- | :--- | :--- | :--- |
| FR10 | 36 | Ile-de-France | SOFTBANK / ALDEBARAN (31), BIA (4), CEA COMMISSARIAT A L ENERGIE ATOMIQUE (1) |
| UKI4 | 2 | Inner London — East | SHADOW ROBOT (2) |
| UKH2 | 2 | Bedfordshire and Hertfordshire | SHADOW ROBOT (2) |
| DE71 | 1 | Darmstadt | HONDA (1) |
| ES22 | 1 | Comunidad Foral de Navarra | LOXIN 2002 (1) |
| DE21 | 1 | Oberbayern | BRAINLAB (1) |
| DE13 | 1 | Freiburg | ALBERT LUDWIGS UNIVERSITAET FREIBURG (1) |
| ITC4 | 1 | Lombardia | IBANEZ VIGNOLO CARLOS ALBERTO (1) |
| ITC3 | 1 | Liguria | FONDAZIONE ISTITUTO ITALIANO DI TECNOLOGIA (1) |
| ITF3 | 1 | Campania | RINA VINCENZO (1) |
| ITF5 | 1 | Basilicata | RINA VINCENZO (1) |
| PL21 | 1 | Małopolskie | DELPHI TECHNOLOGIES (1) |
| PL22 | 1 | Śląskie | DELPHI TECHNOLOGIES (1) |
| ITH3 | 1 | Veneto | BBZ (1) |
| ITI1 | 1 | Toscana | BONO STEFANO (1) |

### Applicant HQ Country vs. Main Inventor `NUTS 2` Region

| firm | ep_applications | applicant_hq_ctry | main_inventor_nuts2 | share_in_main_nuts2_pct |
| :--- | :--- | :--- | :--- | :--- |
| HONDA | 32 | JP | DE71 Darmstadt | 100.0 |
| SOFTBANK / ALDEBARAN | 31 | FR | FR10 Ile-de-France | 100.0 |
| JAPAN SCIENCE AND TECHNOLOGY AGENCY | 8 | JP |  |  |
| SAMSUNG | 4 | KR |  |  |
| WANDERCRAFT | 4 | FR |  |  |
| BIA | 4 | FR | FR10 Ile-de-France | 100.0 |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 3 | JP |  |  |
| SONY | 3 | JP |  |  |
| TMSUK | 3 | JP |  |  |
| UNIVERSITY OF TOKYO | 3 | JP |  |  |
| HEXAGON ROBOTICS | 3 | CH |  |  |
| DISNEY | 2 | US |  |  |
| FONDAZIONE ISTITUTO ITALIANO DI TECNOLOGIA | 2 | IT | ITC3 Liguria | 100.0 |
| DEAKIN UNIVERSITY | 2 | AU |  |  |
| KAWASAKI HEAVY INDUSTRIES | 2 | JP |  |  |

### JTH (1993) Localisation Test (All vs. Excluding Intra-Firm Self-Citations)

| level | exclude_same_firm | applicant_obs_pct | applicant_chance_pct | applicant_lift_ratio | examiner_obs_pct | examiner_chance_pct | applicant_citations_used | examiner_citations_used |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| ctry | False | 45.67 | 29.9 | 1.53 | 36.21 | 28.06 | 127 | 464 |
| nuts2 | False | 66.67 | 56.32 | 1.18 | 22.22 | 18.86 | 27 | 18 |
| nuts3 | False | 37.04 | 34.43 | 1.08 | 16.67 | 12.39 | 27 | 18 |
| ctry | True | 14.81 | 11.86 | 1.25 | 26.57 | 19.8 | 81 | 399 |
| nuts2 | True | 0.0 | 8.55 | 0.0 | 17.65 | 14.93 | 9 | 17 |
| nuts3 | True | 0.0 | 0.85 | 0.0 | 17.65 | 13.12 | 9 | 17 |

### `EPSG:3035` Distance Decay Across 5 Bands (`APP` Citations)

| distance_band | applicant_obs_pct | by_chance_pct | lift_ratio |
| :--- | :--- | :--- | :--- |
| same NUTS 3 | 37.04 | 34.43 | 1.08 |
| < 100 km | 29.63 | 21.89 | 1.35 |
| 100-300 km | 3.7 | 3.99 | 0.93 |
| 300-600 km | 7.41 | 16.54 | 0.45 |
| > 600 km | 22.22 | 23.14 | 0.96 |

### Main European Hub Inflows & Outflows

| partner_nuts2 | knowledge_going_out | knowledge_coming_in | total_exchange | partner_name | focal_hub |
| :--- | :--- | :--- | :--- | :--- | :--- |
| PT17 | 1 | 0 | 1 | Área Metropolitana de Lisboa | FR10 |

## 4. Decision Checklist Before Next Run

- [ ] Compare `jth_localisation_table.csv` with vs. without intra-firm self-citations (`exclude_same_firm=True`).
- [ ] Identify the top European robotics hubs where Electrolux AB (HQ in Sweden / R&D in Italy & Europe) has geographic proximity.
- [ ] Sign off Gate 2 in `PROGRESS_BOARD.md` and proceed to Step 3 (`make step3-run01 ENV=PROD`).
