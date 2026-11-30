# Feedback Packet — `STEP2-RUN03-PROD`

- **Date (UTC):** `2026-11-30 09:16 UTC`
- **Environment:** `PROD`
- **Script:** `step2_competitive_landscape/scripts/run_03_ep_citations_and_npl_science.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.citing_office_control` | `EP` |
| `param.flow_origins` | `['APP']` |
| `param.tchibo_max_out_to_in_ratio` | `0.25` |
| `param.tchibo_min_cited_by_others` | `3` |
| `metric.deduplicated_backward_pairs` | `907` |
| `metric.ep_sector_applications` | `167` |
| `metric.ep_share_citing_npl_pct` | `50.9` |
| `metric.inter_firm_app_edges` | `1` |
| `metric.tchibo_anomaly_candidates` | `0` |

## 2. Generated Artifacts

- `step2_competitive_landscape/outputs/run_03_citations_npl/prod/citn_origin_and_category_summary.csv`
- `step2_competitive_landscape/outputs/run_03_citations_npl/prod/inter_firm_app_citation_balance.csv`
- `step2_competitive_landscape/outputs/run_03_citations_npl/prod/inter_firm_app_flows.csv`
- `step2_competitive_landscape/outputs/run_03_citations_npl/prod/tchibo_anomaly_upstream_specialists.csv`
- `step2_competitive_landscape/outputs/run_03_citations_npl/prod/forward_citation_lag_by_year.csv`
- `step2_competitive_landscape/outputs/run_03_citations_npl/prod/npl_science_lag_by_year.csv`
- `step2_competitive_landscape/outputs/run_03_citations_npl/prod/fig_03_inter_firm_citation_balance.png`

## 3. Empirical Tables & Samples for Review

### Citation Origins & `X/I/Y` Category Counts (`EP` Citing Applications)

| citn_origin | citation_rows | with_xi_or_y | share_pct |
| :--- | :--- | :--- | :--- |
| ISR | 450 | 161 | 45.87 |
| SEA | 326 | 147 | 33.23 |
| APP | 192 | 0 | 19.57 |
| EXA | 13 | 0 | 1.33 |

### Top Sector Firms: `APP` Citation Balance & Structural Role

| firm | ep_applications | cites_the_others | is_cited_by_the_others | self_citations | structural_role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | 3 | 0 | 0 | 0 | Peripheral / Independent |
| BIA | 4 | 1 | 0 | 0 | Peripheral / Independent |
| DEAKIN UNIVERSITY | 2 | 0 | 0 | 0 | Peripheral / Independent |
| DISNEY | 2 | 0 | 0 | 0 | Peripheral / Independent |
| FONDAZIONE ISTITUTO ITALIANO DI TECNOLOGIA | 2 | 0 | 0 | 0 | Peripheral / Independent |
| HEXAGON ROBOTICS | 3 | 0 | 0 | 0 | Peripheral / Independent |
| HONDA | 32 | 0 | 0 | 3 | Peripheral / Independent |
| INTUITIVE SURGICAL OPERATIONS | 2 | 0 | 0 | 0 | Peripheral / Independent |
| JAPAN SCIENCE AND TECHNOLOGY AGENCY | 8 | 0 | 0 | 0 | Peripheral / Independent |
| KAWASAKI HEAVY INDUSTRIES | 2 | 0 | 0 | 0 | Peripheral / Independent |
| MBL | 2 | 0 | 0 | 0 | Peripheral / Independent |
| RINA VINCENZO | 2 | 0 | 0 | 0 | Peripheral / Independent |
| SAMSUNG | 4 | 0 | 1 | 0 | Peripheral / Independent |
| SHADOW ROBOT | 2 | 0 | 0 | 0 | Peripheral / Independent |
| SOFTBANK / ALDEBARAN | 31 | 0 | 0 | 2 | Peripheral / Independent |
| SONY | 3 | 0 | 0 | 0 | Peripheral / Independent |
| TAKENAKA CIVIL ENGINEERING CONSTRUCTION | 2 | 0 | 0 | 0 | Peripheral / Independent |
| TMSUK | 3 | 0 | 0 | 0 | Peripheral / Independent |
| UNIVERSITY OF TOKYO | 3 | 0 | 0 | 0 | Peripheral / Independent |
| WANDERCRAFT | 4 | 0 | 0 | 0 | Peripheral / Independent |

### Upstream Knowledge Sources ('Tchibo Anomaly' Candidates)

_No rows returned._

### NPL Science Reliance & Median Lag by Year (`TLS214`)

| appln_filing_year | ep_applications | apps_citing_npl | median_science_lag_years | share_citing_npl_pct |
| :--- | :--- | :--- | :--- | :--- |
| 2011.0 | 7.0 | 2.0 | 9.0 | 28.57 |
| 2012.0 | 1.0 | 1.0 | 1.0 | 100.0 |
| 2013.0 | 3.0 | 2.0 | 7.0 | 66.67 |
| 2014.0 | 15.0 | 7.0 | 7.0 | 46.67 |
| 2015.0 | 19.0 | 6.0 | 8.5 | 31.58 |
| 2016.0 | 7.0 | 4.0 | 8.0 | 57.14 |
| 2017.0 | 6.0 | 4.0 | 3.0 | 66.67 |
| 2018.0 | 2.0 | 1.0 |  | 50.0 |
| 2019.0 | 5.0 | 2.0 | 11.5 | 40.0 |
| 2020.0 | 8.0 | 5.0 | 9.0 | 62.5 |
| 2021.0 | 7.0 | 4.0 | 4.0 | 57.14 |
| 2022.0 | 11.0 | 6.0 | 3.0 | 54.55 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `tchibo_anomaly_upstream_specialists.csv` for hidden actuator/sensor/control component suppliers.
- [ ] Verify whether self-citations dominate core hubs and check `npl_science_lag_by_year.csv` for science-push speed.
- [ ] Proceed to Step 2 Run 04 (`make step2-run04 ENV=PROD`) for JTH (1993) NUTS-3 Spatial Spillovers.
