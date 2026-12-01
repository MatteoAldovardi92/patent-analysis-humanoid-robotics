# Decision Report — `STEP3-RUN01-PROD` (`2026-11-30`)

> **Feedback Packet Source:** `step3_present_valuation/outputs/run_01_calibration/prod/feedback_packet.md`

## 1. Run Summary & Observed Metrics

- **Environment:** `PROD`
- **Script:** `step3_present_valuation/scripts/run_01_grant_lag_and_panel_calibration.py`
- **Key Parameters:** `{"configured_present_window": [2010, 2019], "max_scored_firms": 25, "min_families_gate": 10, "suggested_empirical_window": [2010, 2018]}`
- **Observed Metrics:** `{"scored_corporate_panel_firms": 8, "total_families_in_configured_window": 1084, "young_startup_watchlist_firms": 14}`

## 2. Collaborative Review & Empirical Findings

- **Signal Quality & Precision:** `configured_present_window=[2010, 2018]` matches `suggested_empirical_window=[2010, 2018]` with `100.0%` 5-year citation completeness (`886` mature families vs. `87.9%` in `2019`).
- **Boundary / Anomaly Diagnostics:** Tightening from `2010–2019` to `2010–2018` shrunk the `min_families=10` panel to `6` firms and excluded Honda (`9` families) by 1 family; lowering `min_families` to `8` restores Honda (`7` scored firms, `10.5%` window coverage) while preserving `14` young startups on the watchlist for Step 4.

## 3. Decisions Locked for Next Run

- **Config / Parameter Updates:** Locked `present_window: [2010, 2018]` and `min_families: 8` in `config/pipeline_config.yaml`.
- **Rationale:** Eliminates right-truncation bias on 5-year forward citations while capturing Honda as a core mature incumbent without admitting noisy `<8`-family portfolios.
- **Next Run Gate:** `[x] Approved to launch next run`
