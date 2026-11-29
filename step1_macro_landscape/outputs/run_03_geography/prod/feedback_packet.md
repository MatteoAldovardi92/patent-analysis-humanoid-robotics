# Feedback Packet — `STEP1-RUN03-PROD`

- **Date (UTC):** `2026-11-29 15:27 UTC`
- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_03_geography_markets_vs_origin.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.ip5_offices` | `['CN', 'EP', 'JP', 'KR', 'US']` |
| `param.last_complete_year` | `2022` |
| `metric.applicant_borrowed_located_share` | `0.2353` |
| `metric.applicant_raw_located_share` | `0.2353` |
| `metric.applicant_rescued_appln_rows` | `439` |
| `metric.applicant_total_families` | `3791` |
| `metric.inventor_borrowed_located_share` | `0.2221` |
| `metric.inventor_raw_located_share` | `0.2221` |
| `metric.inventor_rescued_appln_rows` | `556` |
| `metric.inventor_total_families` | `3791` |
| `metric.ip5_combined_appln_share_pct` | `77.59` |

## 2. Generated Artifacts

- `step1_macro_landscape/outputs/run_03_geography/prod/office_protection_shares_ip5.csv`
- `step1_macro_landscape/outputs/run_03_geography/prod/country_fractional_raw_vs_borrowed.csv`
- `step1_macro_landscape/outputs/run_03_geography/prod/missing_country_by_office_audit.csv`
- `step1_macro_landscape/outputs/run_03_geography/prod/fig_05_ip5_offices_and_origins.png`

## 3. Empirical Tables & Samples for Review

### Target Markets: IP5 + WO Filing Shares (`appln_id` vs. Overlapping Families)

| office_bucket | applications | appln_share_pct | families_overlapping |
| :--- | :--- | :--- | :--- |
| CN | 1379 | 40.12 | 1367 |
| Other | 498 | 14.49 | 227 |
| JP | 459 | 13.35 | 455 |
| US | 399 | 11.61 | 371 |
| WO | 272 | 7.91 | 283 |
| KR | 263 | 7.65 | 258 |
| EP | 167 | 4.86 | 163 |

### Top 15 Countries: Applicant HQ vs. Inventor Origin (Raw vs. DOCDB Borrowed)

| ctry | applicant_raw_share_pct | applicant_borrowed_share_pct | inventor_raw_share_pct | inventor_borrowed_share_pct | inventor_borrowing_delta_pp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| CN | 20.65 | 20.65 | 21.71 | 21.71 | 0.0 |
| KR | 23.09 | 23.09 | 20.99 | 20.99 | 0.0 |
| JP | 16.16 | 16.16 | 16.14 | 16.14 | 0.0 |
| US | 14.55 | 14.55 | 15.41 | 15.41 | 0.0 |
| FR | 7.18 | 7.18 | 6.73 | 6.73 | 0.0 |
| PL | 2.11 | 2.11 | 2.36 | 2.36 | 0.0 |
| IT | 2.22 | 2.22 | 2.23 | 2.23 | 0.0 |
| TW | 1.83 | 1.83 | 1.77 | 1.77 | 0.0 |
| GB | 1.59 | 1.59 | 1.77 | 1.77 | 0.0 |
| RU | 1.41 | 1.41 | 1.65 | 1.65 | 0.0 |
| DE | 1.54 | 1.54 | 1.55 | 1.55 | 0.0 |
| AU | 0.7 | 0.7 | 0.76 | 0.76 | 0.0 |
| MX | 0.56 | 0.56 | 0.59 | 0.59 | 0.0 |
| TR | 0.56 | 0.56 | 0.59 | 0.59 | 0.0 |
| ES | 0.7 | 0.7 | 0.57 | 0.57 | 0.0 |

### Missing `person_ctry_code` Audit by Office (`T10 [cell 64]`)

| appln_auth | role | person_rows | missing_ctry_pct |
| :--- | :--- | :--- | :--- |
| CN | inventor | 12195 | 98.65 |
| CN | applicant | 3120 | 97.66 |
| US | inventor | 1732 | 0.0 |
| JP | inventor | 1165 | 100.0 |
| WO | inventor | 1127 | 2.57 |
| US | applicant | 1005 | 1.0 |
| KR | inventor | 724 | 35.36 |
| WO | applicant | 656 | 1.52 |
| EP | inventor | 571 | 0.0 |
| JP | applicant | 478 | 100.0 |
| KR | applicant | 290 | 1.38 |
| DE | inventor | 262 | 0.0 |
| EP | applicant | 214 | 0.0 |
| AU | inventor | 188 | 100.0 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `missing_country_by_office_audit.csv` to quantify domestic CN/JP missingness and DOCDB borrowing recovery.
- [ ] Compare IP5 filing market shares against R&D origin shares to spot domestic-only vs. globalized ecosystems.
- [ ] Proceed to Step 1 Run 04 (`make step1-run04 ENV=PROD`) for EPAB full-text extraction & BERTopic trajectories.
