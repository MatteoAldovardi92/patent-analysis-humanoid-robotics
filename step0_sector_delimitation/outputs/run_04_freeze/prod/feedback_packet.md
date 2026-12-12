# Feedback Packet — `STEP0-RUN04-PROD`

- **Date (UTC):** `2026-12-12 20:52 UTC`
- **Environment:** `PROD`
- **Script:** `step0_sector_delimitation/scripts/run_04_residual_audit_and_freeze.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.delta_labeled` | `step0_sector_delimitation/outputs/run_01_query_v12/prod/delta_v20_labeled.csv` |
| `param.gold_labeled` | `step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo_v2_texts.csv` |
| `param.query_version` | `v2.0` |
| `param.residual_labeled` | `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/semantic_residual_v2_labeled.csv` |
| `param.strategy` | `v20_only` |
| `metric.broad_ci_high` | `0.7813` |
| `metric.broad_ci_low` | `0.4551` |
| `metric.broad_precision` | `0.6333` |
| `metric.delta_broad_ci_high` | `0.8821` |
| `metric.delta_broad_ci_low` | `0.5907` |
| `metric.delta_broad_precision` | `0.7667` |
| `metric.delta_n_borderline` | `13` |
| `metric.delta_n_core` | `10` |
| `metric.delta_n_labelled` | `30` |
| `metric.delta_n_no` | `7` |
| `metric.delta_strict_ci_high` | `0.5122` |
| `metric.delta_strict_ci_low` | `0.1923` |
| `metric.delta_strict_precision` | `0.3333` |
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
| `metric.n_borderline` | `16` |
| `metric.n_core` | `3` |
| `metric.n_labelled` | `30` |
| `metric.n_no` | `11` |
| `metric.query_version` | `v2.0` |
| `metric.semantic_residual_added` | `0` |
| `metric.stratified_broad_ci_high` | `0.9552` |
| `metric.stratified_broad_ci_low` | `0.8481` |
| `metric.stratified_broad_precision` | `0.9017` |
| `metric.stratified_population_N` | `4036` |
| `metric.stratified_strict_ci_high` | `0.3666` |
| `metric.stratified_strict_ci_low` | `0.1996` |
| `metric.stratified_strict_precision` | `0.2831` |
| `metric.strict_ci_high` | `0.2562` |
| `metric.strict_ci_low` | `0.0346` |
| `metric.strict_precision` | `0.1` |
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
