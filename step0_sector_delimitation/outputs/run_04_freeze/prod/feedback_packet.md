# Feedback Packet — `STEP0-RUN04-PROD`

- **Date (UTC):** `2026-11-26 20:44 UTC`
- **Environment:** `PROD`
- **Script:** `step0_sector_delimitation/scripts/run_04_residual_audit_and_freeze.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.residual_labeled` | `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/semantic_residual_labeled_matteo.csv` |
| `param.strategy` | `v12_only` |
| `metric.broad_ci_high` | `0.7262` |
| `metric.broad_ci_low` | `0.392` |
| `metric.broad_precision` | `0.5667` |
| `metric.freeze_strategy` | `v12_only` |
| `metric.master_families` | `3801` |
| `metric.n_borderline` | `16` |
| `metric.n_core` | `1` |
| `metric.n_labelled` | `30` |
| `metric.n_no` | `13` |
| `metric.semantic_residual_added` | `0` |
| `metric.strict_ci_high` | `0.1667` |
| `metric.strict_ci_low` | `0.0059` |
| `metric.strict_precision` | `0.0333` |
| `metric.v12_families` | `3801` |

## 2. Generated Artifacts

- `step0_sector_delimitation/outputs/frozen/prod/step0_master_families.csv`

## 3. Empirical Tables & Samples for Review

### Frozen Master Cohort Composition

| source_block | families |
| :--- | :--- |
| query_v12 | 3801 |

## 4. Decision Checklist Before Next Run

- [ ] Confirm final Step 0 master cohort size and residual precision Wilson CI.
- [ ] Sign off Gate 0 in PROGRESS_BOARD.md and transition to Step 1.
