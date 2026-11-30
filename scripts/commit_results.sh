#!/usr/bin/env bash
set -euo pipefail

# Stage and commit pipeline results (outputs + reports) for a given step without pushing.
# Respects .gitignore (never force-adds bulk PATSTAT CSV/Parquet/NPY extracts).
#
# Usage:
#   ./scripts/commit_results.sh <step0|step1|step2|step3|step4|step5|all> [commit message]

usage() {
  cat <<'EOF'
Usage: ./scripts/commit_results.sh <target> [commit message]

Targets:
  step0   Stage & commit step0_sector_delimitation/{outputs,reports}
  step1   Stage & commit step1_macro_landscape/{outputs,reports}
  step2   Stage & commit step2_competitive_landscape/{outputs,reports}
  step3   Stage & commit step3_present_valuation/{outputs,reports}
  step4   Stage & commit step4_future_scoring/{outputs,reports}
  step5   Stage & commit step5_strategic_synthesis/{outputs,reports}
  all     Stage & commit outputs & reports across steps 0-5

Note: This script NEVER runs `git push`. Use your Git GUI to push when ready.
EOF
}

if [[ $# -lt 1 ]] || [[ "$1" == "-h" ]] || [[ "$1" == "--help" ]]; then
  usage
  exit 0
fi

TARGET="$1"
CUSTOM_MSG="${2:-}"

REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

declare -a PATHS=()
DEFAULT_MSG=""

case "$TARGET" in
  step0)
    PATHS=("step0_sector_delimitation/outputs" "step0_sector_delimitation/reports")
    DEFAULT_MSG="chore(step0): commit sector delimitation results and reports"
    ;;
  step1)
    PATHS=("step1_macro_landscape/outputs" "step1_macro_landscape/reports")
    DEFAULT_MSG="chore(step1): commit macro landscape results, figures, and reports"
    ;;
  step2)
    PATHS=("step2_competitive_landscape/outputs" "step2_competitive_landscape/reports")
    DEFAULT_MSG="chore(step2): commit competitive landscape results, figures, and reports"
    ;;
  step3)
    PATHS=("step3_present_valuation/outputs" "step3_present_valuation/reports")
    DEFAULT_MSG="chore(step3): commit present valuation results, figures, and reports"
    ;;
  step4)
    PATHS=("step4_future_scoring/outputs" "step4_future_scoring/reports")
    DEFAULT_MSG="chore(step4): commit future scoring and magic quadrant results, figures, and reports"
    ;;
  step5)
    PATHS=("step5_strategic_synthesis/outputs" "step5_strategic_synthesis/reports")
    DEFAULT_MSG="chore(step5): commit strategic synthesis results, figures, and reports"
    ;;
  all)
    PATHS=(
      "step0_sector_delimitation/outputs" "step0_sector_delimitation/reports"
      "step1_macro_landscape/outputs" "step1_macro_landscape/reports"
      "step2_competitive_landscape/outputs" "step2_competitive_landscape/reports"
      "step3_present_valuation/outputs" "step3_present_valuation/reports"
      "step4_future_scoring/outputs" "step4_future_scoring/reports"
      "step5_strategic_synthesis/outputs" "step5_strategic_synthesis/reports"
    )
    DEFAULT_MSG="chore(pipeline): commit updated results, figures, and reports across steps 0-5"
    ;;
  *)
    echo "Error: unknown target '$TARGET'." >&2
    usage >&2
    exit 1
    ;;
esac

COMMIT_MSG="${CUSTOM_MSG:-$DEFAULT_MSG}"

# Stage only existing target directories (respecting .gitignore)
declare -a EXISTING_PATHS=()
for p in "${PATHS[@]}"; do
  if [[ -e "$p" ]]; then
    EXISTING_PATHS+=("$p")
  fi
done

if [[ ${#EXISTING_PATHS[@]} -eq 0 ]]; then
  echo "No result directories found for '$TARGET'."
  exit 0
fi

git add -- "${EXISTING_PATHS[@]}"

if git diff --cached --quiet -- "${EXISTING_PATHS[@]}"; then
  echo "Nothing to commit for '$TARGET' (no new or modified tracked/non-ignored result files)."
  exit 0
fi

echo "Staged result files for '$TARGET':"
git --no-pager diff --cached --stat -- "${EXISTING_PATHS[@]}"
echo ""

git commit -m "$COMMIT_MSG" -- "${EXISTING_PATHS[@]}"
echo ""
echo "Committed locally (not pushed). Use your Git GUI button to push."
