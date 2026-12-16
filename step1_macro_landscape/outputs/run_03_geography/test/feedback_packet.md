# Feedback Packet — `STEP1-RUN03-TEST`

- **Date (UTC):** `2026-11-29 15:26 UTC`
- **Environment:** `TEST`
- **Script:** `step1_macro_landscape/scripts/run_03_geography_markets_vs_origin.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.ip5_offices` | `['CN', 'EP', 'JP', 'KR', 'US']` |
| `param.last_complete_year` | `2022` |
| `metric.applicant_borrowed_located_share` | `0.3846` |
| `metric.applicant_raw_located_share` | `0.3846` |
| `metric.applicant_rescued_appln_rows` | `0` |
| `metric.applicant_total_families` | `13` |
| `metric.inventor_borrowed_located_share` | `0.3846` |
| `metric.inventor_raw_located_share` | `0.3846` |
| `metric.inventor_rescued_appln_rows` | `0` |
| `metric.inventor_total_families` | `13` |
| `metric.ip5_combined_appln_share_pct` | `100.0` |

## 2. Generated Artifacts

- `step1_macro_landscape/outputs/run_03_geography/test/office_protection_shares_ip5.csv`
- `step1_macro_landscape/outputs/run_03_geography/test/country_fractional_raw_vs_borrowed.csv`
- `step1_macro_landscape/outputs/run_03_geography/test/missing_country_by_office_audit.csv`
- `step1_macro_landscape/outputs/run_03_geography/test/fig_05_ip5_offices_and_origins.png`

## 3. Empirical Tables & Samples for Review

### Target Markets: IP5 + WO Filing Shares (`appln_id` vs. Overlapping Families)

| office_bucket | applications | appln_share_pct | families_overlapping |
| :--- | :--- | :--- | :--- |
| CN | 7 | 50.0 | 7 |
| US | 6 | 42.86 | 5 |
| JP | 1 | 7.14 | 1 |

### Top 15 Countries: Applicant HQ vs. Inventor Origin (Raw vs. DOCDB Borrowed)

| ctry | applicant_raw_share_pct | applicant_borrowed_share_pct | inventor_raw_share_pct | inventor_borrowed_share_pct | inventor_borrowing_delta_pp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| JP | 40.0 | 40.0 | 40.0 | 40.0 | 0.0 |
| CN | 20.0 | 20.0 | 20.0 | 20.0 | 0.0 |
| US | 20.0 | 20.0 | 20.0 | 20.0 | 0.0 |
| GB | 13.33 | 13.33 | 10.0 | 10.0 | 0.0 |
| DE | 6.67 | 6.67 | 10.0 | 10.0 | 0.0 |

### Missing `person_ctry_code` Audit by Office (`T10 [cell 64]`)

| appln_auth | role | person_rows | missing_ctry_pct |
| :--- | :--- | :--- | :--- |
| CN | inventor | 32 | 100.0 |
| US | inventor | 17 | 0.0 |
| US | applicant | 10 | 0.0 |
| CN | applicant | 7 | 100.0 |
| JP | inventor | 1 | 100.0 |
| JP | applicant | 1 | 100.0 |

## 4. Decision Checklist Before Next Run

- [ ] Inspect `missing_country_by_office_audit.csv` to quantify domestic CN/JP missingness and DOCDB borrowing recovery.
- [ ] Compare IP5 filing market shares against R&D origin shares to spot domestic-only vs. globalized ecosystems.
- [ ] Proceed to Step 1 Run 04 (`make step1-run04 ENV=PROD`) for EPAB full-text extraction & BERTopic trajectories.
