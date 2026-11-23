# Feedback Packet — `STEP0-RUN00`

- **Date (UTC):** `2026-11-23 14:22 UTC`
- **Environment:** `LOCAL`
- **Script:** `step0_sector_delimitation/scripts/run_00_build_cpc_taxonomy.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.cpc_zip` | `/tmp/CPCTitleList202608.zip` |
| `param.sector_config` | `/home/jovyan/lost+found/patent-analysis-humanoid-robotics/config/sector.yaml` |
| `metric.dictionary_symbols` | `254314` |
| `metric.missing_symbols` | `0` |
| `metric.verified_candidate_symbols` | `2` |
| `metric.verified_main_groups` | `2` |

## 2. Generated Artifacts

- `config/cpc_taxonomy_verified.yaml`
- `step0_sector_delimitation/outputs/run_00_cpc_taxonomy/cpc_verification_report.csv`

## 3. Empirical Tables & Samples for Review

### Verified Query v1.2 CPC Prefixes

| scheme_role | symbol | live_level | official_title |
| :--- | :--- | :--- | :--- |
| query_v12_prefix | B25J |  | MANIPULATORS; CHAMBERS PROVIDED WITH MANIPULATION DEVICES ({manipulators specially adap... |
| query_v12_prefix | B62D57/032 | 2 | with alternately or sequentially lifted supporting base and legs; with alternately or s... |

## 4. Decision Checklist Before Next Run

- [ ] Confirm Query v1.2 class prefixes (B25J, B62D57/032) match official CPC 2026-08 definitions.
- [ ] Proceed to Run 01 (`run_01_query_v12_extraction.py --env TEST` -> `--env PROD`) on EPO TIP.
