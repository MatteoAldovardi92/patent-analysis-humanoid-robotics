"""Step 5 — Run 01: Theory-to-Metric Master Synthesis & PEST Assessment (`TH-A`..`TH-D`, `L01-L31`).

Reads verified empirical metrics from Steps 0-4 (`run_manifest.json` & output CSVs) to:
1. Diagnose the Abernathy-Utterback (1978) & Klepper (1996) lifecycle phase empirically (`HH`,
   `CR4`, recent entrant family share, WIPO Relative Recency $R$).
2. Build the 8-framework **Empirical-to-Theory Master Synthesis Table** (`4.0/15` Rubric Points).
3. Construct the quantified **PEST & Regulatory Assessment Matrix** (`ISO 13482`, EU AI Act,
   Machinery Regulation `2023/1230`, `EPC Art. 52`, `UP/UPC`).

Outputs (`step5_strategic_synthesis/outputs/run_01_theory_pest/<env>/`):
    - collected_empirical_metrics.json
    - theory_to_metric_synthesis.csv
    - pest_regulatory_matrix.csv
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_PIPELINE_CONFIG,
    STEP0_DIR,
    STEP1_DIR,
    STEP2_DIR,
    STEP3_DIR,
    STEP4_DIR,
    STEP5_DIR,
    ensure_step_run_dir,
    load_pipeline_config,
    write_step_feedback_packet,
)
from src.step5.strategy_synthesis import (
    build_empirical_theory_synthesis_table,
    build_pest_matrix,
    diagnose_lifecycle_phase,
    load_json_if_exists,
)


def harvest_upstream_metrics(env: str) -> dict[str, Any]:
    """Gather live metrics from Step 0-4 `run_manifest.json` and summary CSVs."""
    e = env.lower()
    m0 = load_json_if_exists(STEP0_DIR / "outputs" / "run_04_freeze" / e / "run_manifest.json").get("metrics", {})
    m1_1 = load_json_if_exists(STEP1_DIR / "outputs" / "run_01_temporal_baseline" / e / "run_manifest.json").get("metrics", {})
    m1_2 = load_json_if_exists(STEP1_DIR / "outputs" / "run_02_tech_mix_maturity" / e / "run_manifest.json").get("metrics", {})
    m1_3 = load_json_if_exists(STEP1_DIR / "outputs" / "run_03_geography" / e / "run_manifest.json").get("metrics", {})
    m1_4 = load_json_if_exists(STEP1_DIR / "outputs" / "run_04_epab_bertopic" / e / "run_manifest.json").get("metrics", {})

    m2_2 = load_json_if_exists(STEP2_DIR / "outputs" / "run_02_concentration_entry" / e / "run_manifest.json").get("metrics", {})
    m2_3 = load_json_if_exists(STEP2_DIR / "outputs" / "run_03_citations_npl" / e / "run_manifest.json").get("metrics", {})
    m2_4 = load_json_if_exists(STEP2_DIR / "outputs" / "run_04_spatial_spillovers" / e / "run_manifest.json").get("metrics", {})

    m3_1 = load_json_if_exists(STEP3_DIR / "outputs" / "run_01_calibration" / e / "run_manifest.json").get("metrics", {})
    m3_2 = load_json_if_exists(STEP3_DIR / "outputs" / "run_02_present_score" / e / "run_manifest.json").get("metrics", {})
    m3_3 = load_json_if_exists(STEP3_DIR / "outputs" / "run_03_mature_profiles" / e / "run_manifest.json").get("metrics", {})

    m4_2 = load_json_if_exists(STEP4_DIR / "outputs" / "run_02_econometric_future" / e / "run_manifest.json").get("metrics", {})
    m4_3 = load_json_if_exists(STEP4_DIR / "outputs" / "run_03_predictive_ml" / e / "run_manifest.json").get("metrics", {})
    m4_4 = load_json_if_exists(STEP4_DIR / "outputs" / "run_04_magic_quadrant" / e / "run_manifest.json").get("metrics", {})

    ee_csv = STEP2_DIR / "outputs" / "run_02_concentration_entry" / e / "yearly_entry_and_exit_series.csv"
    rec_ent_share = None
    if ee_csv.is_file():
        ee_df = pd.read_csv(ee_csv)
        if not ee_df.empty and "entrants_share_of_families_pct" in ee_df.columns:
            rec_ent_share = round(float(ee_df.tail(5)["entrants_share_of_families_pct"].mean()), 2)

    return {
        "master_families": m0.get("master_families"),
        "sector_cagr_pct": m1_1.get("sector_family_cagr_pct"),
        "pct_share_pct": m1_1.get("sector_pct_route_share_pct"),
        "sector_R": m1_2.get("sector_relative_recency_R"),
        "hot_cpc4": m1_2.get("hot_cpc4_subclasses"),
        "emerging_cpc4": m1_2.get("emerging_cpc4_subclasses"),
        "ip5_share_pct": m1_3.get("ip5_combined_appln_share_pct"),
        "bertopic_topics": m1_4.get("n_substantive_topics"),
        "corporate_firms": m2_2.get("corporate_firms_complete"),
        "firm_CR4_pct": m2_2.get("firm_CR4_pct"),
        "firm_HH": m2_2.get("firm_HH"),
        "recent_entrant_share_pct": rec_ent_share,
        "tchibo_count": m2_3.get("tchibo_anomaly_candidates"),
        "ep_npl_share_pct": m2_3.get("ep_share_citing_npl_pct"),
        "within_100km_obs_pct": m2_4.get("within_100km_obs_pct"),
        "within_100km_chance_pct": m2_4.get("within_100km_chance_pct"),
        "median_distance_km": m2_4.get("median_distance_km"),
        "startup_watchlist_count": m3_1.get("young_startup_watchlist_firms"),
        "mean_vs_rrf_spearman_r": m3_2.get("mean_vs_rrf_spearman_r"),
        "blocking_families": m3_2.get("sector_blocking_families_flagged"),
        "median_claim_1_words": m3_3.get("median_claim_1_words"),
        "boutique_startups_watchlist": m4_2.get("boutique_startups_watchlist"),
        "best_ml_test_pr_auc": m4_3.get("best_test_pr_auc"),
        "best_ml_pr_auc_lift": m4_3.get("best_pr_auc_lift_vs_random"),
        "future_paradigm_concordance_r": m4_4.get("concordance_spearman_r"),
        "scored_on_both_axes": m4_4.get("scored_on_both_axes"),
        "vision_execution_spearman_r": m4_4.get("vision_execution_spearman_r"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 5 Run 01: Theory-to-metric synthesis & PEST assessment.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="Upstream environment subfolder.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Allow building draft synthesis table with PENDING_EXECUTION markers before all Step 1-4 runs finish.",
    )
    args = parser.parse_args()

    env = args.env.upper()
    _ = load_pipeline_config(args.pipeline_config)
    upstream = harvest_upstream_metrics(env)

    populated_count = sum(1 for v in upstream.values() if v is not None)
    if not args.allow_partial and upstream.get("firm_HH") is None:
        raise FileNotFoundError(
            f"Step 1-4 empirical metrics not yet found for env={env} (only {populated_count} fields populated). "
            f"Execute Steps 1-4 on {env} first (Greenfield Contract), or pass --allow-partial to preview structure."
        )

    out_dir = ensure_step_run_dir(STEP5_DIR, "run_01_theory_pest", env=env)
    phase_diag = diagnose_lifecycle_phase(
        upstream.get("firm_HH"),
        upstream.get("recent_entrant_share_pct"),
        upstream.get("sector_R"),
    )
    theory_df = build_empirical_theory_synthesis_table(upstream)
    pest_df = build_pest_matrix(upstream)

    json_out = out_dir / "collected_empirical_metrics.json"
    th_out = out_dir / "theory_to_metric_synthesis.csv"
    pest_out = out_dir / "pest_regulatory_matrix.csv"

    json_out.write_text(json.dumps({"upstream_metrics": upstream, "phase_diagnosis": phase_diag}, indent=2), encoding="utf-8")
    theory_df.to_csv(th_out, index=False)
    pest_df.to_csv(pest_out, index=False)

    write_step_feedback_packet(
        STEP5_DIR,
        out_dir,
        run_id=f"STEP5-RUN01-{env}",
        script="step5_strategic_synthesis/scripts/run_01_theory_metric_and_pest_synthesis.py",
        env=env,
        parameters={"allow_partial": bool(args.allow_partial)},
        metrics={
            "upstream_metrics_populated": f"{populated_count}/{len(upstream)}",
            "diagnosed_lifecycle_phase": phase_diag["diagnosed_phase"],
        },
        artifacts=[
            str(json_out.relative_to(PROJECT_ROOT)),
            str(th_out.relative_to(PROJECT_ROOT)),
            str(pest_out.relative_to(PROJECT_ROOT)),
        ],
        tables=[
            ("Master Empirical-to-Theory Synthesis (`4.0/15` Rubric Points)", theory_df, 10),
            ("Quantified PEST & Legal/Regulatory Assessment", pest_df, 10),
        ],
        decision_questions=[
            "Verify every row in `theory_to_metric_synthesis.csv` cites live Step 1-4 empirical numbers (`0` PENDING markers).",
            "Confirm lifecycle phase diagnosis aligns with observed `BERTopic` and CPC subfield trajectories.",
            "Proceed to Step 5 Run 02 (`make step5-run02 ENV=PROD`) for Electrolux Target Shortlist & e3value Reciprocity.",
        ],
        report_filename=f"run_01_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
