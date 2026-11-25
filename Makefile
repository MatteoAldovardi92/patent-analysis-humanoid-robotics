PYTHON ?= $(firstword $(wildcard .venv/bin/python3 venv/bin/python3 /usr/local/bin/python3 /opt/homebrew/bin/python3) python3)
CPC_ZIP ?= /tmp/CPCTitleList202608.zip
ENV ?= TEST
ANNOTATOR ?= Matteo
VALIDATION_IN ?= step0_sector_delimitation/outputs/run_01_query_v12/prod/validation_sample_to_label.csv
VALIDATION_OUT ?= step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo.csv
GOLD_CSV ?= step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo.csv

.PHONY: help check-syntax check-lake check-all cpc-lookup cpc-search audit-cpc test \
	step0-run00 step0-run01 step0-label step0-label-all step0-eval-labels step0-label-status \
	step0-run03-offline step0-run03 step0-run04-freeze

help:
	@echo "Available targets:"
	@echo "  make check-syntax                 Check .py/.yaml/.json/.ipynb syntax"
	@echo "  make check-lake                   Verify Knowledge Lake links, INDEX.yaml, & rules"
	@echo "  make check-all                    Run check-syntax and check-lake"
	@echo "  make cpc-lookup CODES=\"...\"       Verify live CPC codes against CPCTitleList zip"
	@echo "  make cpc-search Q=\"...\"           Search official CPC descriptions"
	@echo "  make audit-cpc YAML=<path>        Audit YAML file against CPCTitleList zip (STRICT=1 optional)"
	@echo "  make test                         Run unit tests"
	@echo "  make step0-run00                  Step 0 Run 00: Verify Query v1.2 CPC classes from CPC_ZIP"
	@echo "  make step0-run01 ENV=TEST|PROD    Step 0 Run 01: Query v1.2 (CPC U IPC), seeds & 100-fam sample"
	@echo "  make step0-label                  Step 0 Run 02: Open manual gold-set labelling GUI (solo: all 100 rows -> final_label)"
	@echo "  make step0-label-all              Alias for make step0-label (all 100 rows -> final_label)"
	@echo "  make step0-label-status           Step 0 Run 02: Check manual labelling progress"
	@echo "  make step0-eval-labels            Step 0 Run 02: Compute Cohen's kappa & 95% Wilson CIs"
	@echo "  make step0-run03-offline          Step 0 Run 03: Benchmark TF-IDF vs Patent SBERT on gold set"
	@echo "  make step0-run03 ENV=TEST|PROD    Step 0 Run 03: Extract Semantic Residual outside v1.2 on TIP"
	@echo "  make step0-run04-freeze ENV=PROD  Step 0 Run 04: Audit residual Wilson CI & freeze cohort"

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

step0-run00:
	$(PYTHON) step0_sector_delimitation/scripts/run_00_build_cpc_taxonomy.py --zip "$(CPC_ZIP)"

step0-run01:
	$(PYTHON) step0_sector_delimitation/scripts/run_01_query_v12_extraction.py --env "$(ENV)"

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

step0-run03-offline:
	$(PYTHON) step0_sector_delimitation/scripts/run_03_semantic_search_residual.py --offline --gold-csv "$(GOLD_CSV)"

step0-run03:
	$(PYTHON) step0_sector_delimitation/scripts/run_03_semantic_search_residual.py --env "$(ENV)" --gold-csv "$(GOLD_CSV)"

step0-run04-freeze:
	$(PYTHON) step0_sector_delimitation/scripts/run_04_residual_audit_and_freeze.py --env "$(ENV)"
