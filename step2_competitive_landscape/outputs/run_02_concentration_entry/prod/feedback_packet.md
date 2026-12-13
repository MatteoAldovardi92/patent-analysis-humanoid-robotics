# Feedback Packet — `STEP2-RUN02-PROD`

- **Date (UTC):** `2026-12-13 14:07 UTC`
- **Environment:** `PROD`
- **Script:** `step2_competitive_landscape/scripts/run_02_concentration_and_entry_exit.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.disappearance_mask_years` | `3` |
| `param.groups_rules` | `20` |
| `param.rolling_window` | `3` |
| `param.split_year_incumbent` | `2016` |
| `metric.corporate_firms_complete` | `468` |
| `metric.firm_1_over_HH` | `40.152` |
| `metric.firm_CR4_pct` | `26.813` |
| `metric.firm_Gini` | `0.5644` |
| `metric.firm_HH` | `0.02491` |
| `metric.firm_Lotka_L` | `-1.0622` |

## 2. Generated Artifacts

- `step2_competitive_landscape/outputs/run_02_concentration_entry/prod/sector_six_concentration_measures.csv`
- `step2_competitive_landscape/outputs/run_02_concentration_entry/prod/rolling_concentration_windows.csv`
- `step2_competitive_landscape/outputs/run_02_concentration_entry/prod/country_concentration_and_2d.csv`
- `step2_competitive_landscape/outputs/run_02_concentration_entry/prod/kendall_tau_concordance.csv`
- `step2_competitive_landscape/outputs/run_02_concentration_entry/prod/top_incumbents_and_entrants.csv`
- `step2_competitive_landscape/outputs/run_02_concentration_entry/prod/yearly_entry_and_exit_series.csv`
- `step2_competitive_landscape/outputs/run_02_concentration_entry/prod/two_period_subfield_growth.csv`
- `step2_competitive_landscape/outputs/run_02_concentration_entry/prod/fig_01_lorenz_and_rolling_hh.png`
- `step2_competitive_landscape/outputs/run_02_concentration_entry/prod/fig_02_entry_exit_and_subfields.png`

## 3. Empirical Tables & Samples for Review

### Six Inventive Concentration Measures (`T11 [cell 43]`)

| scope | distinct_families | firms | patents_sum_over_firms | CV | CR4_pct | CR8_pct | HH | numbers_equivalent_1_HH | Lotka_L | Lotka_pvalue | Gini |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| corporate_firms_only | 1096 | 468 | 1186 | 3.2678 | 26.813 | 37.774 | 0.02491 | 40.152 | -1.0622 | 0.0 | 0.5644 |
| all_applicants | 2296 | 1324 | 3250 | 2.6661 | 11.446 | 17.692 | 0.00612 | 163.405 | -1.37 | 0.0 | 0.5322 |

### Top 20 Players: Incumbents vs. Entrants (`de alio` vs `de novo`)

| applicant | type | ctry | families_complete | families_since_2016 | first_year_in_sector | first_patent_ever | status | entrant_archetype |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| UBTECH ROBOTICS | firm | CN | 105 | 105 | 2016 | 2015 | entrant | de_novo_startup |
| HONDA | firm | JP | 102 | 4 | 2000 | 1950 | incumbent | de_alio_diversifier |
| TSINGHUA UNIVERSITY | university | CN | 100 | 14 | 2001 | 1985 | incumbent | de_alio_diversifier |
| BEIJING INSTITUTE OF TECHNOLOGY | university | CN | 65 | 45 | 2005 | 1988 | incumbent | de_alio_diversifier |
| TOYOTA | firm | JP | 62 | 4 | 2002 | 1959 | incumbent | de_alio_diversifier |
| SAMSUNG | firm | KR | 49 | 1 | 2001 | 1969 | incumbent | de_alio_diversifier |
| HARBIN INSTITUTE OF TECHNOLOGY | university | CN | 47 | 28 | 2004 | 1985 | incumbent | de_alio_diversifier |
| SONY | firm | JP | 45 | 5 | 2000 | 1949 | incumbent | de_alio_diversifier |
| CHANGZHOU UNIVERSITY | university |  | 41 | 31 | 2015 | 2010 | incumbent | de_alio_diversifier |
| SOFTBANK / ALDEBARAN | firm | FR | 40 | 8 | 2008 | 2006 | incumbent | de_alio_diversifier |
| ZHEJIANG UNIVERSITY | university | CN | 30 | 20 | 2009 | 1985 | incumbent | de_alio_diversifier |
| JIAXING UNIVERSITY | university |  | 26 | 26 | 2017 | 2004 | entrant | de_alio_diversifier |
| KAWADA INDUSTRIES | firm | JP | 25 | 2 | 2002 | 1966 | incumbent | de_alio_diversifier |
| ZHEJIANG LAB | government / non-profit | CN | 24 | 24 | 2019 | 2019 | entrant | de_novo_startup |
| SHANGHAI UNIVERSITY | university |  | 23 | 12 | 2009 | 1986 | incumbent | de_alio_diversifier |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | firm | JP | 20 | 3 | 2002 | 1993 | incumbent | de_alio_diversifier |
| JAPAN SCIENCE AND TECHNOLOGY AGENCY | government / non-profit | JP | 20 | 0 | 2001 | 1981 | incumbent | de_alio_diversifier |
| BEIJING UNIVERSITY OF TECHNOLOGY | university | CN | 19 | 17 | 2011 | 1985 | incumbent | de_alio_diversifier |
| YAMAGUCHI JINICHI | individual | JP | 18 | 0 | 2000 | 1999 | incumbent | de_novo_startup |
| KAWASAKI HEAVY INDUSTRIES | firm | JP | 18 | 14 | 2002 | 1954 | incumbent | de_alio_diversifier |

### Yearly Entry & Exit Dynamics (Post Burn-In)

| year | active_applicants | new_to_the_sector | new_to_patenting_de_novo | new_de_alio_diversifiers | leaving | rate_of_disappearance_pct | entrants_share_of_families_pct |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2009.0 | 115.0 | 82.0 | 26.0 | 56.0 | 84.0 | 73.04 | 56.32 |
| 2010.0 | 87.0 | 53.0 | 16.0 | 37.0 | 58.0 | 66.67 | 48.28 |
| 2011.0 | 64.0 | 42.0 | 10.0 | 32.0 | 39.0 | 60.94 | 45.45 |
| 2012.0 | 66.0 | 39.0 | 13.0 | 26.0 | 40.0 | 60.61 | 46.88 |
| 2013.0 | 60.0 | 41.0 | 8.0 | 33.0 | 34.0 | 56.67 | 50.0 |
| 2014.0 | 67.0 | 46.0 | 12.0 | 34.0 | 41.0 | 61.19 | 56.44 |
| 2015.0 | 67.0 | 42.0 | 12.0 | 30.0 | 41.0 | 61.19 | 48.98 |
| 2016.0 | 133.0 | 101.0 | 32.0 | 69.0 | 96.0 | 72.18 | 61.21 |
| 2017.0 | 120.0 | 78.0 | 32.0 | 46.0 | 82.0 | 68.33 | 53.75 |
| 2018.0 | 113.0 | 70.0 | 21.0 | 49.0 | 79.0 | 69.91 | 50.0 |
| 2019.0 | 126.0 | 87.0 | 26.0 | 61.0 | 90.0 | 71.43 | 44.76 |
| 2020.0 | 126.0 | 92.0 | 32.0 | 60.0 | 95.0 |  | 53.06 |
| 2021.0 | 139.0 | 101.0 | 44.0 | 57.0 | 113.0 |  | 51.6 |
| 2022.0 | 115.0 | 67.0 | 18.0 | 49.0 | 115.0 |  | 41.01 |

### 5-Year CPC Subfield Growth (`PAST` vs `RECENT`)

| subfield | families_2013_2017 | families_2018_2022 | growth_pct | above_median_size |
| :--- | :--- | :--- | :--- | :--- |
| B25J9/16 | 115 | 318 | 176.52 | True |
| B62D57/032 | 140 | 286 | 104.29 | True |
| B25J11/00 | 83 | 176 | 112.05 | True |
| B25J19/00 | 39 | 84 | 115.38 | True |
| B25J9/10 | 34 | 79 | 132.35 | True |
| B25J15/0009 | 37 | 73 | 97.3 | True |
| B25J17/02 | 33 | 67 | 103.03 | True |
| B25J19/02 | 39 | 62 | 58.97 | True |
| B25J13/08 | 32 | 61 | 90.62 | True |
| B25J17/00 | 38 | 55 | 44.74 | True |
| B25J9/0006 | 44 | 51 | 15.91 | True |
| B25J9/00 | 40 | 46 | 15.0 | True |
| B25J5/00 | 22 | 43 | 95.45 | True |
| B25J9/12 | 23 | 42 | 82.61 | True |
| B25J18/00 | 8 | 36 | 350.0 | True |

## 4. Decision Checklist Before Next Run

- [ ] Assess whether `HH`, `1/HH`, and entry rates indicate a Fluid or Transitional Abernathy-Utterback phase.
- [ ] Note any Political/Economic/Technological entry shocks in `yearly_entry_and_exit_series.csv` for Step 5 PEST.
- [ ] Proceed to Step 2 Run 03 (`make step2-run03 ENV=PROD`) for EP Citation Networks, Tchibo Screen & NPL Science.
