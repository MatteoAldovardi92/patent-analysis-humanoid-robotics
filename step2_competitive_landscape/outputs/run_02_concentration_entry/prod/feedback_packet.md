# Feedback Packet — `STEP2-RUN02-PROD`

- **Date (UTC):** `2026-11-30 09:16 UTC`
- **Environment:** `PROD`
- **Script:** `step2_competitive_landscape/scripts/run_02_concentration_and_entry_exit.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.disappearance_mask_years` | `3` |
| `param.groups_rules` | `20` |
| `param.rolling_window` | `3` |
| `param.split_year_incumbent` | `2016` |
| `metric.corporate_firms_complete` | `379` |
| `metric.firm_1_over_HH` | `42.295` |
| `metric.firm_CR4_pct` | `25.349` |
| `metric.firm_Gini` | `0.5447` |
| `metric.firm_HH` | `0.02364` |
| `metric.firm_Lotka_L` | `-1.1037` |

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
| corporate_firms_only | 869 | 379 | 931 | 2.8252 | 25.349 | 35.553 | 0.02364 | 42.295 | -1.1037 | 0.0 | 0.5447 |
| all_applicants | 2090 | 1245 | 2884 | 2.4886 | 11.269 | 16.886 | 0.00577 | 173.201 | -1.4378 | 0.0 | 0.5099 |

### Top 20 Players: Incumbents vs. Entrants (`de alio` vs `de novo`)

| applicant | type | ctry | families_complete | families_since_2016 | first_year_in_sector | first_patent_ever | status | entrant_archetype |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TSINGHUA UNIVERSITY | university | CN | 99 | 13 | 2001 | 1985 | incumbent | de_alio_diversifier |
| UBTECH ROBOTICS | firm | CN | 86 | 86 | 2016 | 2015 | entrant | de_novo_startup |
| HONDA | firm | JP | 76 | 2 | 2000 | 1950 | incumbent | de_alio_diversifier |
| BEIJING INSTITUTE OF TECHNOLOGY | university | CN | 64 | 44 | 2005 | 1988 | incumbent | de_alio_diversifier |
| HARBIN INSTITUTE OF TECHNOLOGY | university | CN | 47 | 28 | 2004 | 1985 | incumbent | de_alio_diversifier |
| CHANGZHOU UNIVERSITY | university |  | 41 | 31 | 2015 | 2010 | incumbent | de_alio_diversifier |
| SOFTBANK / ALDEBARAN | firm | FR | 40 | 8 | 2008 | 2006 | incumbent | de_alio_diversifier |
| TOYOTA | firm | JP | 34 | 2 | 2002 | 1959 | incumbent | de_alio_diversifier |
| SAMSUNG | firm | KR | 32 | 0 | 2001 | 1969 | incumbent | de_alio_diversifier |
| ZHEJIANG UNIVERSITY | university | CN | 28 | 19 | 2009 | 1985 | incumbent | de_alio_diversifier |
| JIAXING UNIVERSITY | university |  | 26 | 26 | 2017 | 2004 | entrant | de_alio_diversifier |
| KAWADA INDUSTRIES | firm | JP | 25 | 2 | 2002 | 1966 | incumbent | de_alio_diversifier |
| ZHEJIANG LAB | unknown | CN | 24 | 24 | 2019 | 2019 | entrant | de_novo_startup |
| SHANGHAI UNIVERSITY | university |  | 23 | 12 | 2009 | 1986 | incumbent | de_alio_diversifier |
| ADVANCED TELECOMMUNICATION RESEARCH INSTITUTE INTERNATIONAL | firm | JP | 20 | 3 | 2002 | 1993 | incumbent | de_alio_diversifier |
| BEIJING UNIVERSITY OF TECHNOLOGY | university | CN | 19 | 17 | 2011 | 1985 | incumbent | de_alio_diversifier |
| JAPAN SCIENCE AND TECHNOLOGY AGENCY | government / non-profit | JP | 19 | 0 | 2001 | 1981 | incumbent | de_alio_diversifier |
| KAWASAKI HEAVY INDUSTRIES | firm | JP | 18 | 14 | 2002 | 1954 | incumbent | de_alio_diversifier |
| SONY | firm | JP | 18 | 1 | 2000 | 1949 | incumbent | de_alio_diversifier |
| SOUTH CHINA UNIVERSITY OF TECHNOLOGY | university |  | 17 | 14 | 2008 | 1985 | incumbent | de_alio_diversifier |

### Yearly Entry & Exit Dynamics (Post Burn-In)

| year | active_applicants | new_to_the_sector | new_to_patenting_de_novo | new_de_alio_diversifiers | leaving | rate_of_disappearance_pct | entrants_share_of_families_pct |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2009.0 | 110.0 | 80.0 | 26.0 | 54.0 | 83.0 | 75.45 | 57.32 |
| 2010.0 | 82.0 | 51.0 | 15.0 | 36.0 | 56.0 | 68.29 | 45.45 |
| 2011.0 | 57.0 | 39.0 | 8.0 | 31.0 | 36.0 | 63.16 | 49.09 |
| 2012.0 | 61.0 | 37.0 | 13.0 | 24.0 | 37.0 | 60.66 | 50.0 |
| 2013.0 | 55.0 | 39.0 | 7.0 | 32.0 | 31.0 | 56.36 | 53.85 |
| 2014.0 | 66.0 | 47.0 | 12.0 | 35.0 | 44.0 | 66.67 | 59.6 |
| 2015.0 | 64.0 | 42.0 | 12.0 | 30.0 | 40.0 | 62.5 | 51.65 |
| 2016.0 | 121.0 | 93.0 | 30.0 | 63.0 | 86.0 | 71.07 | 60.39 |
| 2017.0 | 113.0 | 77.0 | 30.0 | 47.0 | 79.0 | 69.91 | 55.56 |
| 2018.0 | 108.0 | 67.0 | 19.0 | 48.0 | 77.0 | 71.3 | 50.0 |
| 2019.0 | 122.0 | 84.0 | 24.0 | 60.0 | 87.0 | 71.31 | 45.96 |
| 2020.0 | 121.0 | 89.0 | 29.0 | 60.0 | 92.0 |  | 55.31 |
| 2021.0 | 132.0 | 96.0 | 42.0 | 54.0 | 108.0 |  | 51.7 |
| 2022.0 | 107.0 | 61.0 | 17.0 | 44.0 | 107.0 |  | 40.72 |

### 5-Year CPC Subfield Growth (`PAST` vs `RECENT`)

| subfield | families_2013_2017 | families_2018_2022 | growth_pct | above_median_size |
| :--- | :--- | :--- | :--- | :--- |
| B25J9/16 | 106 | 285 | 168.87 | True |
| B62D57/032 | 123 | 242 | 96.75 | True |
| B25J11/00 | 81 | 168 | 107.41 | True |
| B25J19/00 | 38 | 82 | 115.79 | True |
| B25J9/10 | 30 | 77 | 156.67 | True |
| B25J15/0009 | 36 | 73 | 102.78 | True |
| B25J17/02 | 32 | 66 | 106.25 | True |
| B25J19/02 | 38 | 57 | 50.0 | True |
| B25J17/00 | 36 | 53 | 47.22 | True |
| B25J13/08 | 26 | 53 | 103.85 | True |
| B25J9/0006 | 39 | 50 | 28.21 | True |
| B25J9/00 | 36 | 43 | 19.44 | True |
| B25J9/12 | 23 | 40 | 73.91 | True |
| B25J18/00 | 8 | 36 | 350.0 | True |
| B25J5/00 | 20 | 34 | 70.0 | True |

## 4. Decision Checklist Before Next Run

- [ ] Assess whether `HH`, `1/HH`, and entry rates indicate a Fluid or Transitional Abernathy-Utterback phase.
- [ ] Note any Political/Economic/Technological entry shocks in `yearly_entry_and_exit_series.csv` for Step 4 PEST.
- [ ] Proceed to Step 2 Run 03 (`make step2-run03 ENV=PROD`) for EP Citation Networks, Tchibo Screen & NPL Science.
