"""Step 4 library: Econometric & Predictive Ex-Ante Future Scoring + 2D Magic Quadrant (`Lecture 29`)."""

from src.step4.future_scoring import (
    FORBIDDEN_EX_POST_COLUMNS,
    aggregate_patent_predictions_to_firms,
    assert_zero_leakage,
    build_magic_quadrant_table,
    build_multimodal_feature_matrix,
    compute_company_future_scorecard,
    compute_pre_t0_semantic_novelty,
    evaluate_rare_target_ranking_metrics,
    extract_family_cpc_main_group_pairs,
    fit_econometric_ex_ante_models,
    flag_novel_recombinations,
    query_global_cpc_pair_first_years_setbased,
    run_temporal_predictive_ml_benchmark,
    synthesize_econometric_and_predictive_future,
)

__all__ = [
    "FORBIDDEN_EX_POST_COLUMNS",
    "aggregate_patent_predictions_to_firms",
    "assert_zero_leakage",
    "build_magic_quadrant_table",
    "build_multimodal_feature_matrix",
    "compute_company_future_scorecard",
    "compute_pre_t0_semantic_novelty",
    "evaluate_rare_target_ranking_metrics",
    "extract_family_cpc_main_group_pairs",
    "fit_econometric_ex_ante_models",
    "flag_novel_recombinations",
    "query_global_cpc_pair_first_years_setbased",
    "run_temporal_predictive_ml_benchmark",
    "synthesize_econometric_and_predictive_future",
]
