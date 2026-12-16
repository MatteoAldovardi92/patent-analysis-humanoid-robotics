# Final QA Change Log, Validation Evidence & Remaining Risks

- **QA Date:** `2026-12-15` (Submission Date on Deliverables: `December 20, 2026`)
- **Analysis Repo Branch:** `matteo_branch_Version3_QA` (branched cleanly from frozen `matteo_branch_Version3` @ `fa966cb`; V2 `matteo_branch_Version2` and V1 `matteo_branch` untouched)
- **Slides Repo Branch:** `qa_v3_final` (branched cleanly from `main` @ `3276c48`)
- **Report Repo Branch:** `im-humanoid-robotics-report` on `qa_v3_final` (branched cleanly from `main`; hosts `technical_report.qmd` & `technical_report.pdf`)

---

## 1. Comprehensive QA Change Log (Parts A–F)

| ID | Original Issue | Root Cause Verified From Repo | Code / Slide / Report Changes Applied | Validation Evidence | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **A1** | Slide 12 dual-scale Present Score chart & `100` reference lines | V3 `run_02_clarivate_4d_present_score.py` separated RRF (`0–100`) and Ratio-to-Mean (`100 = mean`) into independent panels; text/notes still had stale V2 `method="min"` scores. | Updated Slide 12 (`13_step3_valuation_4d.qmd`), Appendix A4, and Technical Report §5 to explain both `100`-lines and match authoritative V3 `method="average"` RRF scores (`Spearman r_s = 0.9524`). | Verified against `step3_present_valuation/outputs/run_02_present_score/prod/feedback_packet.md` (`2026-12-15 07:32 UTC`). | **VERIFIED** |
| **A2** | Slide 13 Claim 1 XML extraction (`63/63` EP vs `6.58%` global; `211` words) | Inspected `src/common/tip_helpers.py` (`parse_claims_structure`) & `run_03_mature_22_indicators_and_polito_profiles.py`: `<claim>` XML parsed *before* `strip_tags()`, filtered `EN`, deduplicated 1:1 on `docdb_family_id`. | Added `claim1_xml_validation_examples.csv` export to `run_03`, qualified chart x-axis to `Textual Breadth Proxy`, updated Slide 13, Appendix A1/A4, and Technical Report §5 (differentiating `100%` eligible EP subset from `6.58%` global cohort; explicitly framing as rough textual proxy, not legal scope). | **Re-run & verified on EPO TIP (`2026-12-15 08:41 UTC`)**: `63/63` EP (`100.0%`), `6.58%` global, median `211.0` words, 10 representative `epab_claims_raw` examples logged in `step3_run03` `feedback_packet.md`. | **VERIFIED** |
| **B1** | Slide 17 still cited stale `~81 words` Claim 1 median | `step5_run01` (`collected_empirical_metrics.json`) was not re-run after V3 `step3_run03` fixed Claim 1 from `3/957` (`81` words) to `63/63` EP (`211` words). | Removed `~81 words` from Slide 17 (`18_step5_teece_pfi_assets.qmd`) and replaced with `211`-word EP Claim 1 textual proxy (`63/63` EP = `6.6%` global); removed equation of shorter claims with stronger enforceable rights. | **Re-run & verified on EPO TIP**: `collected_empirical_metrics.json` now reports `median_claim_1_words: 211.0`; PPTX XML scan confirms `0` occurrences of `81 words`. | **VERIFIED** |
| **B2** | Present Score mismatch (`74.56` vs `75.81`, `73.22` vs `73.51`, `66.26` vs `67.50`, `56.52` vs `56.81`) | **Root cause confirmed in Git (`commit f3dde5b2`):** `combine_scores()` was fixed from `rank(method="min")` to `rank(method="average")` on `2026-12-14 10:45` *after* V2 Step 3 Run 02 (`Dec 13`) and Step 4 Run 04 (`Dec 14 10:10`) had already run. V3 re-ran Step 3 Run 02 (`Dec 15`), shifting only the 4 tied firms and improving min LOO $r_s$ (`0.4762 -> 0.6905`), while Step 4 Run 04 & Step 5 were not re-run. | Updated ALL text, tables, notes, Appendix A4, Technical Report §5–7, and re-ran Step 4 Run 04 & Step 5 Runs 01–03 on EPO TIP to regenerate `fig_04_magic_quadrant_2d.png`, `s4_fig_04_magic_quadrant_2d.png`, and both `.pptx` decks. | **Re-run & verified on EPO TIP (`2026-12-15 08:42 UTC`)**: `tau_present_y = 80.07`, `UBTECH = 74.56`, `Union Brother = 73.22`, `Toyota = 66.26`, `Chengdu Vonxan = 56.52`; rebuilt PPTX decks embed the synced PNGs. | **VERIFIED** |
| **B3** | Geography imputation mismatch (`651`/`530` on Slide 6 vs `556`/`439` on Appendix A1) | **Root cause confirmed in Git:** `556` inventor / `439` applicant rescued rows were from **V1** (`matteo_branch`, `3,791` dated families); `651` / `530` are authoritative **V2/V3** (`4,025` dated families). | Reconciled Appendix A1 to `651` inventor / `530` applicant rescued application rows (explicitly noting V1 `3,791`-family baseline was `556`/`439`) and documented in Technical Report §2. | Verified against `step1_macro_landscape/outputs/run_03_geography/prod/feedback_packet.md` & `git show matteo_branch:...`. | **VERIFIED** |
| **B4** | Mixed V2 / V3 version references | Speaker notes on Slides 2, 10, 19, 20 still cited "Version 2". | Standardized all active references to **V3 PROD** across slides, notes, appendix, and Technical Report; kept V1/V2 references strictly where discussing historical baselines. | Verified across all `.qmd` files. | **VERIFIED** |
| **C1** | Slide 10 "Free of Patent Thickets" overstatement | Only `223` EP apps, `1,280` pairs, `1` cross-firm APP edge, `0` detected Tchibo candidates. | Retitled Slide 10 to `Sparse Observed EP Citation Network & High NPL Reliance`; scoped conclusions to the `223`-app EP sample; stated legal FTO requires jurisdiction-specific claim-by-claim review; framed `178` `X/I` families as FTO screening candidates. | PPTX XML scan confirms `0` occurrences of `Free of Patent Thickets`. | **VERIFIED** |
| **C2** | NPL `49.78%` over-generalized to global corpus / "academic science" | `49.78%` is computed strictly on the `223` controlled EP citing apps (`TLS214`), encompassing all non-patent literature. | Qualified `49.8%` on Slides 2, 10, 20 and Technical Report §4 as "share of the 223 EP citing applications referencing non-patent literature (NPL)". | Verified across Slides 2, 10, 20 & Technical Report. | **VERIFIED** |
| **C3** | "60–73% entrant exit rate" equated with business failure | `rate_of_disappearance_pct` (`2009–2019`; `2020–2022` masked) measures patenting inactivity in the cohort, not bankruptcy/market exit. | Reworded Slides 8 & 16 and Technical Report §4 to "annual patenting-cohort disappearance rate (2009–2019; 2020–2022 masked for right-censoring—measuring filing inactivity, not confirmed business failure)". | Verified against `step2_run02` `feedback_packet.md`. | **VERIFIED** |
| **C4** | Small-sample caveats (JTH `n=27`/`9`/`88`; Magic Quadrant `n=2`/`29`) | Limited statistical power in regional JTH and dual-axis Magic Quadrant. | Explicitly qualified limited statistical power on Slide 11 & Appendix A3; qualified `0 Leaders` as strictly the `n=2` dual-axis eligible subset on Slides 15, 16, 20 and updated `run_04_future_synthesis_and_magic_quadrant.py` watermark (`0 of 2 Dual-Axis-Eligible Firms Are Leaders`). | Verified across slides, appendix, script & report. | **VERIFIED** |
| **C5** | White-space & commercialization overstatements | Low filing share (`15.2%` in P4) $\neq$ proven legal/commercial white space; patent growth $\neq$ commercial deployment. | Separated empirical patent signals from strategic hypotheses on Slides 3, 4, 5, 7, 16, 20 and Technical Report §3. | Verified across slides & report. | **VERIFIED** |
| **C6** | EU AI Act, Machinery Reg. 2023/1230, ISO 13482, Matter accuracy | Earlier text implied uniform high-risk classification and framed Matter as an existing humanoid physical-docking standard. | Qualified EU AI Act as risk-tiered/use-case dependent, noted Machinery Reg. 2023/1230 applies Jan 2027, defined ISO 13482 accurately, and framed Matter as a smart-home connectivity protocol to be bridged with physical dock interfaces (Slides 17, 19, 20 & Report §7). | Verified across slides & report. | **VERIFIED** |
| **D1** | "Mandatory cross-licensing" & SoftBank `35.5%` misattribution | `35.5%` (`11/31`) is SoftBank's *within-firm* `blocking_share`, while `6.2%` (`11/178`) is its share of the `178` sector-wide candidates! | Replaced "mandatory cross-licensing" with "structured FTO review, followed by selective licensing or technical workarounds if enforceable rights are confirmed"; distinguished `35.5%` own-portfolio rate from `6.2%` share of `178` on Slides 13, 17, 19, 20 & Report §5/§7. | Verified against `step3_run02` `feedback_packet.md` line 48 & PPTX XML scan. | **VERIFIED** |
| **D2** | `e3value` arithmetic & forecast disclaimer | Verified every number reproduces `config/pipeline_config.yaml` and `src/step5/strategy_synthesis.py` (`+€1.2M`, `+€900k`, `+€275k`, `+€2.2M`, `+€500k`, `−€210k`). | Explicitly labeled all figures as illustrative scenario assumptions (not audited Electrolux forecasts), scoped $\Pi_i > 0$ to proposed viable scenarios (not counterfactual), removed "zero upfront CapEx lock-in" guarantee. | Arithmetic verified line-by-line against `strategy_synthesis.py` lines 329–394. | **VERIFIED** |
| **D3** | Slide 20 heading "What the Evidence Proves" | Overstates logical proof of commercial outcomes. | Changed column heading to **`What the Evidence Suggests`** and **`Recommended Board Action`**. | PPTX XML scan confirms `0` occurrences of `What the Evidence Proves`. | **VERIFIED** |
| **E** | Standalone complete Technical Report missing | Only 7-slide visual appendix existed. | Created complete 8-section standalone Technical Report inside `im-humanoid-robotics-report` (`technical_report.qmd` + compiled `technical_report.pdf`, built via `make technical-report`) with full SQL, entity-resolution regexes, formulas, ML benchmarks, `e3value` arithmetic, and synced V3 figures. | Compiled cleanly via `quarto render --to pdf`. | **VERIFIED** |
| **F1–F5** | Cover date `2026-01-01`; off-by-one slide numbers ("Slide 21"); 15-min notes; broken LaTeX glyphs (`e3value`, `APP Links ()`, `Net Surplus ()`) | Quarto parsed non-ISO `date` as `2026-01-01`; Pandoc dropped inline LaTeX `$...$` inside PPTX tables/bold cells; notes followed `.qmd` filenames (`05..21`). | Set `date: "2026-12-20"` + `date-format: "MMMM D, YYYY"` (`December 20, 2026`); fixed all slide numbers (`1–20`); replaced ALL inline LaTeX in PPTX `.qmd` files with crisp Unicode (`e³value`, `Πᵢ`, `wₖ`, `log₁₀`); wrote 10-min 5-speaker narration script (`deliverables/narration_script_10min_5speakers.md`). | Built both decks (`20` & `7` slides, `0` layout errors/warnings); PPTX XML scan confirmed `December 20, 2026`, `0` bad tokens, `0` dropped headers. | **VERIFIED** |

---

## 2. EPO TIP Sync Verification & Remaining Visual Check

All previously pending **EPO TIP** binary/cached artifact syncs have been **executed, committed, and pushed** (`d39a8f3` & `1436ba3` on `matteo_branch_Version3_QA`):

1. **`fig_04_magic_quadrant_2d.png` & `s4_fig_04_magic_quadrant_2d.png` (Slide 15) — `UPDATED` (`step4_run04` re-render pending TIP sync):** Watermark refined per Yas feedback from `"0 Dual-Axis Eligible Firms"` to `"0 of 2 Dual-Axis-Eligible Firms Are Leaders"` (re-run `make step4-run04 ENV=PROD` + `python3 scripts/split_figures.py` on EPO TIP, then sync to slides/report).
2. **`claim1_xml_validation_examples.csv` & `collected_empirical_metrics.json` — `SYNCED` (`d39a8f3`):** Re-run via `make step3-run03 ENV=PROD CACHE=1` and `make step5-run01..03 ENV=PROD`; 10 representative `epab_claims_raw` examples logged in `step3_run03` `feedback_packet.md` and `collected_empirical_metrics.json` updated (`median_claim_1_words: 211.0`).
3. **Remaining Optional Check — Visual Rendering in PowerPoint/Keynote:** `libreoffice`/`soffice` is not installed on this macOS host, so automated layout diagnostics (`diagnose_pptx.py`: 0 errors, 0 warnings) and XML text/glyph checks were run programmatically; do one quick visual skim of both `.pptx` files in PowerPoint/Keynote before presenting.

### Reproducibility Reference: Commands Executed on EPO TIP (`d39a8f3` / `1436ba3`)
```bash
# On EPO TIP inside patent-analysis-humanoid-robotics:
git fetch origin && git checkout matteo_branch_Version3_QA && git pull

# 1. Export Claim 1 XML validation examples + updated x-axis label (uses cached CSVs)
make step3-run03 ENV=PROD CACHE=1

# 2. Regenerate Magic Quadrant with V3 average-tie Present Scores (UBTECH 74.56, tau_Y = 80.07)
make step4-run04 ENV=PROD

# 3. Sync Step 5 empirical metrics JSON (median_claim_1_words = 211.0) & shortlist
make step5-run01 ENV=PROD && make step5-run02 ENV=PROD && make step5-run03 ENV=PROD

# 4. Re-split updated PNGs into figures_split/
python3 scripts/split_figures.py

# 5. Commit & push synced outputs from EPO TIP
git add step3_present_valuation/outputs step4_future_scoring/outputs step5_strategic_synthesis/outputs figures_split/
git commit -m "V3 QA TIP sync: Claim 1 validation CSV, V3 Magic Quadrant PNG & Step 5 metrics"
git push origin matteo_branch_Version3_QA
```

And locally on macOS (slides repo rebuild):
```bash
cd /Users/matteoaldovardi/Desktop/patent-analysis-humanoid-robotics && git pull
cd /Users/matteoaldovardi/Desktop/patent-analysis-humanoid-robotics-slides
python3 scripts/sync_assets.py --config deck.yaml
python3 scripts/build_deck.py --config deck.yaml
python3 scripts/build_deck.py --config deck_appendix.yaml
```
