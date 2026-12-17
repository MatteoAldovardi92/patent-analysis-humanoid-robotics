PYTHON ?= $(firstword $(wildcard .venv/bin/python3 venv/bin/python3 /usr/local/bin/python3 /opt/homebrew/bin/python3) python3)
CPC_ZIP ?= /tmp/CPCTitleList202608.zip
ENV ?= TEST
ANNOTATOR ?= Matteo
VALIDATION_IN ?= step0_sector_delimitation/outputs/run_01_query_v12/prod/validation_sample_to_label.csv
VALIDATION_OUT ?= step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo.csv
GOLD_CSV ?= step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo_v2_texts.csv

.PHONY: help check-syntax check-lake check-all cpc-lookup cpc-search audit-cpc test \
	step0-run00 step0-run01 step0-diagnose-v2 step0-label step0-label-all step0-eval-labels step0-label-status step0-irr step0-cohen \
	step0-run03-offline step0-run03 step0-run04-freeze \
	step1-run01 step1-run02 step1-run03 step1-run04 step1-run05 \
	step2-run01-gold step2-run01 step2-run02 step2-run03 step2-run04 \
	step3-run01 step3-run02 step3-run03 \
	step4-run01 step4-run02 step4-run03 step4-run04 \
	step5-run01 step5-run02 step5-run03 \
	commit-step0 commit-step1 commit-step2 commit-step3 commit-step4 commit-step5 commit-all split-figures

help:
	@echo "Available targets:"
	@echo "  make check-syntax                 Check .py/.yaml/.json/.ipynb syntax"
	@echo "  make check-lake                   Verify Knowledge Lake links, INDEX.yaml, & rules"
	@echo "  make check-all                    Run check-syntax and check-lake"
	@echo "  make cpc-lookup CODES=\"...\"       Verify live CPC codes against CPCTitleList zip"
	@echo "  make cpc-search Q=\"...\"           Search official CPC descriptions"
	@echo "  make audit-cpc YAML=<path>        Audit YAML file against CPCTitleList zip (STRICT=1 optional)"
	@echo "  make test                         Run unit tests"
	@echo "  make split-figures                Split multi-panel Step 1-5 PNGs into standalone panels (local)"
	@echo ""
	@echo "  --- Step 0: Sector Delimitation (DONE: 3,801 families frozen) ---"
	@echo "  make step0-run00                  Step 0 Run 00: Verify Query v1.2 CPC classes from CPC_ZIP"
	@echo "  make step0-run01 ENV=TEST|PROD    Step 0 Run 01: Query v1.2 (CPC U IPC), seeds & 100-fam sample"
	@echo "  make step0-label                  Step 0 Run 02: Open manual gold-set labelling GUI"
	@echo "  make step0-label-status           Step 0 Run 02: Check manual labelling progress"
	@echo "  make step0-eval-labels            Step 0 Run 02: Compute Cohen's kappa & 95% Wilson CIs"
	@echo "  make step0-cohen                  Step 0 Run 02: Compute & save dual-annotator Cohen's kappa (alias: step0-irr)"
	@echo "  make step0-run03-offline          Step 0 Run 03: Benchmark TF-IDF vs Patent SBERT on gold set"
	@echo "  make step0-run03 ENV=TEST|PROD    Step 0 Run 03: Extract Semantic Residual outside v1.2 on TIP"
	@echo "  make step0-run04-freeze ENV=PROD  Step 0 Run 04: Audit residual Wilson CI & freeze cohort"
	@echo ""
	@echo "  --- Step 1: Macro Landscape & EPAB Dynamic NLP (set CACHE=1 to re-run from cached CSVs) ---"
	@echo "  make step1-run01 ENV=TEST|PROD    Step 1 Run 01: Temporal dynamics, truncation & PATSTAT baseline"
	@echo "  make step1-run02 ENV=TEST|PROD    Step 1 Run 02: Fractional CPC4/WIPO-35, SRTA & Maturity Matrix"
	@echo "  make step1-run03 ENV=TEST|PROD    Step 1 Run 03: IP5 markets vs R&D origin & DOCDB borrowing"
	@echo "  make step1-run04 ENV=TEST|PROD    Step 1 Run 04: EPAB full text & reproducible BERTopic evolution"
	@echo "  make step1-run05 ENV=TEST|PROD    Step 1 Run 05 (Offline): World choropleth maps, T02 stacks & 2D UMAP"
	@echo ""
	@echo "  --- Step 2: Competitive Landscape, Citations & JTH Spillovers ---"
	@echo "  make step2-run01-gold             Step 2 Run 01 (Offline): Benchmark cleaners on PATSTAT_500"
	@echo "  make step2-run01 ENV=TEST|PROD    Step 2 Run 01: Extract applicants & export Top 200 for GROUPS"
	@echo "  make step2-run02 ENV=TEST|PROD    Step 2 Run 02: 6 concentration metrics, entry/exit & subfields"
	@echo "  make step2-run03 ENV=TEST|PROD    Step 2 Run 03: EP citation network, Tchibo screen & TLS214 NPL"
	@echo "  make step2-run04 ENV=TEST|PROD    Step 2 Run 04: JTH (1993) NUTS-3 spatial spillovers (EPSG:3035)"
	@echo ""
	@echo "  --- Step 3: Present Portfolio Valuation (Y-axis: Ability to Execute) ---"
	@echo "  make step3-run01 ENV=TEST|PROD    Step 3 Run 01: Empirical EP grant-lag WINDOW & MIN_FAMILIES gate"
	@echo "  make step3-run02 ENV=TEST|PROD    Step 3 Run 02: Clarivate 4D Present Score (mean & rrf) + LOO"
	@echo "  make step3-run03 ENV=TEST|PROD    Step 3 Run 03: Mature 22 indicators, Claim-1 breadth & PoliTo profiles"
	@echo ""
	@echo "  --- Step 4: Ex-Ante Future Scoring & Magic Quadrant (X-axis: Completeness of Vision) ---"
	@echo "  make step4-run01 ENV=TEST|PROD    Step 4 Run 01: Zero-leakage t0 ex-ante feature store (NR, semantic novelty)"
	@echo "  make step4-run02 ENV=TEST|PROD    Step 4 Run 02: Family A - Econometric (OLS/Logit) & rule-based Future Score"
	@echo "  make step4-run03 ENV=TEST|PROD    Step 4 Run 03: Family B - Predictive ML, CPC transfer & PR-AUC/Lift@K"
	@echo "  make step4-run04 ENV=TEST|PROD    Step 4 Run 04: Future synthesis & 2D Magic Quadrant (Gate 4)"
	@echo ""
	@echo "  --- Step 5: Strategic Synthesis & Electrolux Mandate ---"
	@echo "  make step5-run01 ENV=TEST|PROD    Step 5 Run 01: Theory-to-metric synthesis & PEST matrix"
	@echo "  make step5-run02 ENV=TEST|PROD    Step 5 Run 02: Electrolux H1/H2 shortlist & e3value reciprocity"
	@echo "  make step5-run03 ENV=TEST|PROD    Step 5 Run 03: Consistency audit & Report/Deck scaffolds"

check-syntax:
	$(PYTHON) scripts/check_syntax.py

check-lake:
	$(PYTHON) scripts/verify_knowledge_lake.py

check-all: check-syntax check-lake

cpc-lookup:
	$(PYTHON) scripts/cpc_tools.py --zip "$(CPC_ZIP)" lookup --codes $(CODES)

cpc-search:
	$(PYTHON) scripts/cpc_tools.py --zip "$(CPC_ZIP)" search --query $(Q)

audit-cpc:
	$(PYTHON) scripts/cpc_tools.py --zip "$(CPC_ZIP)" audit-yaml --yaml "$(YAML)" $(if $(STRICT),--strict,)

test:
	@if $(PYTHON) -c "import pytest" >/dev/null 2>&1; then \
		$(PYTHON) -m pytest -q tests/; \
	else \
		$(PYTHON) -m unittest discover -s tests; \
	fi

# Step 0
step0-run00:
	$(PYTHON) step0_sector_delimitation/scripts/run_00_build_cpc_taxonomy.py --zip "$(CPC_ZIP)" $(if $(DOWNLOAD),--download,)

step0-run01:
	$(PYTHON) step0_sector_delimitation/scripts/run_01_query_v12_extraction.py --env "$(ENV)" $(if $(SKIP_KW),--skip-keyword-only,)

step0-diagnose-v2:
	$(PYTHON) step0_sector_delimitation/scripts/diagnose_v2_gaps.py --env "$(ENV)"

step0-label:
	$(PYTHON) step0_sector_delimitation/scripts/label_patents.py --annotator "$(ANNOTATOR)" --all --target-col final_label --input "$(VALIDATION_IN)" --output "$(VALIDATION_OUT)"

step0-label-all: step0-label

step0-label-status:
	@if [ ! -f "$(VALIDATION_OUT)" ]; then \
		echo "$(ANNOTATOR) labels: 0 / 100 (run: make step0-label or 04_manual_labeling_widget.ipynb)"; \
	else \
		$(PYTHON) -c 'import sys, pandas as pd; sys.path.insert(0, "step0_sector_delimitation/scripts"); from label_patents import get_annotator_assignments, VALID_LABELS; df = pd.read_csv("$(VALIDATION_OUT)", dtype=str, keep_default_na=False); assigned = get_annotator_assignments("$(ANNOTATOR)", all_rows=True, n_rows=len(df), target_col="final_label"); done = sum(df.at[a.df_index, a.target_col].strip().lower() in VALID_LABELS for a in assigned); print(f"$(ANNOTATOR) labels: {done} / {len(assigned)} saved in $(VALIDATION_OUT)")'; \
	fi

step0-eval-labels:
	@$(PYTHON) -c 'import sys, pandas as pd; from pathlib import Path; sys.path.insert(0, "step0_sector_delimitation/scripts"); from label_patents import evaluate_validation_labels; p = Path("$(VALIDATION_OUT)"); assert p.exists(), f"Missing {p}"; res = evaluate_validation_labels(pd.read_csv(p, dtype=str, keep_default_na=False)); print("=== Validation Sample Summary ==="); print("  Total rows      :", res["n_total"]); print("  Resolved rows   :", res["n_resolved"]); print("  Disagreements   :", res["n_unresolved_disagreements"]); print("  Inter-annotator :", res["inter_annotator"]); print(""); print(res["overall_precision"].round(3).to_string(index=False))'

step0-irr:
	$(PYTHON) step0_sector_delimitation/scripts/compute_inter_rater_reliability.py --write-json

step0-cohen: step0-irr

step0-run03-offline:
	$(PYTHON) step0_sector_delimitation/scripts/run_03_semantic_search_residual.py --offline --gold-csv "$(GOLD_CSV)" $(if $(EXTRA_LABELED),--extra-labeled-csv "$(EXTRA_LABELED)",)

step0-run03:
	$(PYTHON) step0_sector_delimitation/scripts/run_03_semantic_search_residual.py --env "$(ENV)" --gold-csv "$(GOLD_CSV)" $(if $(EXTRA_LABELED),--extra-labeled-csv "$(EXTRA_LABELED)",)

step0-run04-freeze:
	$(PYTHON) step0_sector_delimitation/scripts/run_04_residual_audit_and_freeze.py --env "$(ENV)" --gold-labeled "$(GOLD_CSV)" $(if $(STRATEGY),--strategy "$(STRATEGY)",) $(if $(DELTA_LABELED),--delta-labeled "$(DELTA_LABELED)",) $(if $(RESIDUAL_LABELED),--residual-labeled "$(RESIDUAL_LABELED)",)

# Step 1
step1-run01:
	$(PYTHON) step1_macro_landscape/scripts/run_01_temporal_dynamics_and_baseline.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

step1-run02:
	$(PYTHON) step1_macro_landscape/scripts/run_02_technology_mix_and_maturity.py --env "$(ENV)" --cpc-zip "$(CPC_ZIP)" $(if $(CACHE),--from-cache,)

step1-run03:
	$(PYTHON) step1_macro_landscape/scripts/run_03_geography_markets_vs_origin.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

step1-run04:
	$(PYTHON) step1_macro_landscape/scripts/run_04_epab_fulltext_and_bertopic.py --env "$(ENV)" $(if $(INCLUDE_PATSTAT),--include-patstat-abstracts,) $(if $(CACHE),--from-cache,)

step1-run05:
	$(PYTHON) step1_macro_landscape/scripts/run_05_maps_and_visual_atlas.py --env "$(ENV)"

# Step 2
step2-run01-gold:
	$(PYTHON) step2_competitive_landscape/scripts/run_01_applicant_harmonization.py --offline-gold-only

step2-run01:
	$(PYTHON) step2_competitive_landscape/scripts/run_01_applicant_harmonization.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

step2-run02:
	$(PYTHON) step2_competitive_landscape/scripts/run_02_concentration_and_entry_exit.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

step2-run03:
	$(PYTHON) step2_competitive_landscape/scripts/run_03_ep_citations_and_npl_science.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

step2-run04:
	$(PYTHON) step2_competitive_landscape/scripts/run_04_jth_spatial_spillovers.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

# Step 3 (Present Valuation)
step3-run01:
	$(PYTHON) step3_present_valuation/scripts/run_01_grant_lag_and_panel_calibration.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

step3-run02:
	$(PYTHON) step3_present_valuation/scripts/run_02_clarivate_4d_present_score.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

step3-run03:
	$(PYTHON) step3_present_valuation/scripts/run_03_mature_22_indicators_and_polito_profiles.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

# Step 4 (Future Scoring & Magic Quadrant)
step4-run01:
	$(PYTHON) step4_future_scoring/scripts/run_01_ex_ante_feature_store.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

step4-run02:
	$(PYTHON) step4_future_scoring/scripts/run_02_econometric_and_rule_based_future.py --env "$(ENV)" $(if $(CACHE),--from-cache,)

step4-run03:
	$(PYTHON) step4_future_scoring/scripts/run_03_predictive_ml_and_multimodal.py --env "$(ENV)" $(if $(CACHE),--from-cache,) $(if $(SKIP_TRANSFER),--skip-transfer,)

step4-run04:
	$(PYTHON) step4_future_scoring/scripts/run_04_future_synthesis_and_magic_quadrant.py --env "$(ENV)"

# Step 5 (Strategic Synthesis)
step5-run01:
	$(PYTHON) step5_strategic_synthesis/scripts/run_01_theory_metric_and_pest_synthesis.py --env "$(ENV)" $(if $(ALLOW_PARTIAL),--allow-partial,)

step5-run02:
	$(PYTHON) step5_strategic_synthesis/scripts/run_02_electrolux_shortlist_and_e3value.py --env "$(ENV)" $(if $(ALLOW_EMPTY),--allow-empty-quadrant,)

step5-run03:
	$(PYTHON) step5_strategic_synthesis/scripts/run_03_compile_report_and_deck_scaffold.py --env "$(ENV)"

# Commit results locally (never pushes; respects .gitignore)
commit-step0:
	bash scripts/commit_results.sh step0 "$(MSG)"

commit-step1:
	bash scripts/commit_results.sh step1 "$(MSG)"

commit-step2:
	bash scripts/commit_results.sh step2 "$(MSG)"

commit-step3:
	bash scripts/commit_results.sh step3 "$(MSG)"

commit-step4:
	bash scripts/commit_results.sh step4 "$(MSG)"

commit-step5:
	bash scripts/commit_results.sh step5 "$(MSG)"

commit-all:
	bash scripts/commit_results.sh all "$(MSG)"

# Split multi-panel Step 1-5 PNG figures into standalone single-panel PNGs (local, no TIP needed)
split-figures:
	$(PYTHON) scripts/split_figures.py $(if $(OUT_DIR),--out-dir "$(OUT_DIR)",)
