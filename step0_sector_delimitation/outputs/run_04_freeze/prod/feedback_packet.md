# Feedback Packet — `STEP0-RUN04-PROD`

- **Date (UTC):** `2026-12-13 09:36 UTC`
- **Environment:** `PROD`
- **Script:** `step0_sector_delimitation/scripts/run_04_residual_audit_and_freeze.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.delta_labeled` | `step0_sector_delimitation/outputs/run_01_query_v12/prod/delta_v20_labeled_matteo.csv` |
| `param.gold_labeled` | `step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo_v2_texts.csv` |
| `param.query_version` | `v2.0` |
| `param.residual_labeled` | `` |
| `param.strategy` | `v20_only` |
| `metric.delta_broad_ci_high` | `0.8582` |
| `metric.delta_broad_ci_low` | `0.5555` |
| `metric.delta_broad_precision` | `0.7333` |
| `metric.delta_n_borderline` | `11` |
| `metric.delta_n_core` | `11` |
| `metric.delta_n_labelled` | `30` |
| `metric.delta_n_no` | `8` |
| `metric.delta_strict_ci_high` | `0.5449` |
| `metric.delta_strict_ci_low` | `0.2187` |
| `metric.delta_strict_precision` | `0.3667` |
| `metric.freeze_strategy` | `v20_only` |
| `metric.gold_broad_ci_high` | `0.9519` |
| `metric.gold_broad_ci_low` | `0.8377` |
| `metric.gold_broad_precision` | `0.91` |
| `metric.gold_n_borderline` | `63` |
| `metric.gold_n_core` | `28` |
| `metric.gold_n_labelled` | `100` |
| `metric.gold_n_no` | `9` |
| `metric.gold_strict_ci_high` | `0.3749` |
| `metric.gold_strict_ci_low` | `0.2014` |
| `metric.gold_strict_precision` | `0.28` |
| `metric.master_families` | `4036` |
| `metric.query_version` | `v2.0` |
| `metric.semantic_residual_added` | `0` |
| `metric.stratified_broad_ci_high` | `0.9533` |
| `metric.stratified_broad_ci_low` | `0.8461` |
| `metric.stratified_broad_precision` | `0.8997` |
| `metric.stratified_population_N` | `4036` |
| `metric.stratified_strict_ci_high` | `0.3685` |
| `metric.stratified_strict_ci_low` | `0.2016` |
| `metric.stratified_strict_precision` | `0.285` |
| `metric.v12_baseline_families` | `3801` |
| `metric.v20_delta_families` | `235` |

## 2. Generated Artifacts

- `step0_sector_delimitation/outputs/frozen/prod/step0_master_families.csv`

## 3. Empirical Tables & Samples for Review

### Frozen Master Cohort Composition

| source_block | families |
| :--- | :--- |
| query_v12_baseline | 3801 |
| query_v20_delta | 235 |

## 4. Decision Checklist Before Next Run

- [ ] Confirm final Step 0 V2 master cohort size, stratified precision, and residual Wilson CI vs. frozen V1 (3,801 families).
- [ ] Sign off Gate 0 V2 in PROGRESS_BOARD.md before deciding whether to cascade into Steps 1–5.
