PYTHON ?= $(firstword $(wildcard .venv/bin/python3 venv/bin/python3 /usr/local/bin/python3 /opt/homebrew/bin/python3) python3)
CPC_ZIP ?= /tmp/CPCTitleList202608.zip
ENV ?= TEST

.PHONY: help check-syntax check-lake check-all cpc-lookup cpc-search audit-cpc test \
	step0-run00 step0-run01 step0-run02 step0-run03 step0-run04-sample step0-run04-freeze

help:
	@echo "Available targets:"
	@echo "  make check-syntax                 Check .py/.yaml/.json/.ipynb syntax"
	@echo "  make check-lake                   Verify Knowledge Lake links, INDEX.yaml, & rules"
	@echo "  make check-all                    Run check-syntax and check-lake"
	@echo "  make cpc-lookup CODES=\"...\"       Verify live CPC codes against CPCTitleList zip"
	@echo "  make cpc-search Q=\"...\"           Search official CPC descriptions"
	@echo "  make audit-cpc YAML=<path>        Audit YAML file against CPCTitleList zip (STRICT=1 optional)"
	@echo "  make test                         Run pytest unit tests when pytest is installed"
	@echo "  make step0-run00                  Step 0 Run 00: Build verified CPC taxonomy YAML from CPC_ZIP"
	@echo "  make step0-run01 ENV=TEST|PROD    Step 0 Run 01: PATSTAT CPC scoping & precision samples"
	@echo "  make step0-run02 ENV=TEST|PROD    Step 0 Run 02: Query A extraction & family propagation"
	@echo "  make step0-run03 ENV=TEST|PROD    Step 0 Run 03: Query B (BM25 vs SBERT) & semantic residual"
	@echo "  make step0-run04-sample ENV=...   Step 0 Run 04a: Draw 100-family stratified audit sheet"
	@echo "  make step0-run04-freeze ENV=...   Step 0 Run 04b: Score audit & freeze Step 0 master cohort"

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
	$(PYTHON) step0_sector_delimitation/scripts/run_01_cpc_scoping_and_sieve.py --env "$(ENV)"

step0-run02:
	$(PYTHON) step0_sector_delimitation/scripts/run_02_query_a_extraction.py --env "$(ENV)"

step0-run03:
	$(PYTHON) step0_sector_delimitation/scripts/run_03_query_b_semantic_residual.py --env "$(ENV)"

step0-run04-sample:
	$(PYTHON) step0_sector_delimitation/scripts/run_04_audit_and_freeze.py --env "$(ENV)" --mode sample

step0-run04-freeze:
	$(PYTHON) step0_sector_delimitation/scripts/run_04_audit_and_freeze.py --env "$(ENV)" --mode freeze --propagate-b-only
