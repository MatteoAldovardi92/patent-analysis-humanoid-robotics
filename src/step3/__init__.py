"""Step 3 library: Clarivate 4D Present Value Score (`T40`) & Mature 22-Indicator Profiles (`Lecture 22`)."""

from src.step3.valuation_metrics import (
    combine_scores,
    compute_bias_corrected_herfindahl_diversity,
    compute_grant_lag_and_completeness_curve,
    compute_legal_claim_indicators,
    compute_national_family_metrics,
    compute_polito_leonardo_subscores,
    evaluate_panel_gates,
    flag_xi_blocking_families,
    forward_citations_with_completeness,
    normalise_by_cohort,
    parse_tls231_validated_ep_states,
    run_present_score_sensitivity_suite,
)

__all__ = [
    "combine_scores",
    "compute_bias_corrected_herfindahl_diversity",
    "compute_grant_lag_and_completeness_curve",
    "compute_legal_claim_indicators",
    "compute_national_family_metrics",
    "compute_polito_leonardo_subscores",
    "evaluate_panel_gates",
    "flag_xi_blocking_families",
    "forward_citations_with_completeness",
    "normalise_by_cohort",
    "parse_tls231_validated_ep_states",
    "run_present_score_sensitivity_suite",
]
