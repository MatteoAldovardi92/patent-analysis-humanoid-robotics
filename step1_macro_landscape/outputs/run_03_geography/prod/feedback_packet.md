# Feedback Packet — `STEP1-RUN03-PROD`

- **Date (UTC):** `2026-12-13 11:08 UTC`
- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_03_geography_markets_vs_origin.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.ip5_offices` | `['CN', 'EP', 'JP', 'KR', 'US']` |
| `param.last_complete_year` | `2022` |
| `metric.applicant_borrowed_located_share` | `0.2534` |
| `metric.applicant_raw_located_share` | `0.2534` |
| `metric.applicant_rescued_appln_rows` | `530` |
| `metric.applicant_total_families` | `4025` |
| `metric.inventor_borrowed_located_share` | `0.2398` |
| `metric.inventor_raw_located_share` | `0.2398` |
| `metric.inventor_rescued_appln_rows` | `651` |
| `metric.inventor_total_families` | `4025` |
| `metric.ip5_combined_appln_share_pct` | `78.11` |

## 2. Generated Artifacts

- `step1_macro_landscape/outputs/run_03_geography/prod/office_protection_shares_ip5.csv`
- `step1_macro_landscape/outputs/run_03_geography/prod/country_fractional_raw_vs_borrowed.csv`
- `step1_macro_landscape/outputs/run_03_geography/prod/missing_country_by_office_audit.csv`
- `step1_macro_landscape/outputs/run_03_geography/prod/fig_05_ip5_offices_and_origins.png`

## 3. Empirical Tables & Samples for Review

### Target Markets: IP5 + WO Filing Shares (`appln_id` vs. Overlapping Families)

| office_bucket | applications | appln_share_pct | families_overlapping |
| :--- | :--- | :--- | :--- |
| CN | 1465 | 37.08 | 1450 |
| JP | 575 | 14.55 | 558 |
| Other | 538 | 13.62 | 254 |
| US | 500 | 12.66 | 464 |
| WO | 327 | 8.28 | 335 |
| KR | 323 | 8.18 | 309 |
| EP | 223 | 5.64 | 198 |

### Top 15 Countries: Applicant HQ vs. Inventor Origin (Raw vs. DOCDB Borrowed)

| ctry | applicant_raw_share_pct | applicant_borrowed_share_pct | inventor_raw_share_pct | inventor_borrowed_share_pct | inventor_borrowing_delta_pp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| CN | 20.56 | 20.56 | 21.57 | 21.57 | 0.0 |
| KR | 23.51 | 23.51 | 21.46 | 21.46 | 0.0 |
| JP | 19.6 | 19.6 | 19.54 | 19.54 | 0.0 |
| US | 13.85 | 13.85 | 14.63 | 14.63 | 0.0 |
| FR | 6.18 | 6.18 | 5.82 | 5.82 | 0.0 |
| PL | 1.82 | 1.82 | 2.03 | 2.03 | 0.0 |
| IT | 1.91 | 1.91 | 1.91 | 1.91 | 0.0 |
| GB | 1.61 | 1.61 | 1.74 | 1.74 | 0.0 |
| TW | 1.58 | 1.58 | 1.52 | 1.52 | 0.0 |
| RU | 1.21 | 1.21 | 1.42 | 1.42 | 0.0 |
| DE | 1.32 | 1.32 | 1.33 | 1.33 | 0.0 |
| AU | 0.61 | 0.61 | 0.66 | 0.66 | 0.0 |
| TR | 0.48 | 0.48 | 0.51 | 0.51 | 0.0 |
| MX | 0.48 | 0.48 | 0.51 | 0.51 | 0.0 |
| ES | 0.61 | 0.61 | 0.49 | 0.49 | 0.0 |

### Missing `person_ctry_code` Audit by Office (`T10 [cell 64]`)

| appln_auth | role | person_rows | missing_ctry_pct |
| :--- | :--- | :--- | :--- |
| CN | inventor | 12690 | 98.5 |
| CN | applicant | 3234 | 97.46 |
| US | inventor | 2108 | 0.0 |
| JP | inventor | 1389 | 100.0 |
| WO | inventor | 1361 | 2.2 |
| US | applicant | 1230 | 0.81 |
| KR | inventor | 844 | 33.53 |
| WO | applicant | 829 | 1.33 |
| EP | inventor | 761 | 0.0 |
| JP | applicant | 589 | 100.0 |
| DE | inventor | 355 | 0.0 |
| KR | applicant | 332 | 1.81 |
| EP | applicant | 283 | 0.0 |
| AU | inventor | 191 | 100.0 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `missing_country_by_office_audit.csv` to quantify domestic CN/JP missingness and DOCDB borrowing recovery.
- [ ] Compare IP5 filing market shares against R&D origin shares to spot domestic-only vs. globalized ecosystems.
- [ ] Proceed to Step 1 Run 04 (`make step1-run04 ENV=PROD`) for EPAB full-text extraction & BERTopic trajectories.
