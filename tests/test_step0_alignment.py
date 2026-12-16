"""Unit tests for Step 0 alignment (Query v1.2 config, CPC verification, labelling & Semantic Residual)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from scripts.cpc_tools import cmd_audit_yaml
from src.step0.config_loader import (
    get_active_keywords,
    get_all_query_keywords,
    get_class_prefixes,
    get_expansion_blocks,
    get_rejected_keywords,
    load_sector_config,
    resolve_gold_label,
    wilson_ci,
    write_run_manifest,
)
from src.step0.patstat_queries import (
    count_known_players,
    normalize_symbol_prefix,
    select_best_family_text,
    select_representative_publication,
    summarize_top_applicants,
)
from step0_sector_delimitation.scripts.run_00_build_cpc_taxonomy import build_verified_taxonomy
from step0_sector_delimitation.scripts.run_03_semantic_search_residual import (
    contrastive_focal_scores_candidates,
    contrastive_focal_scores_loo,
    filter_residual_exclusions,
    focal_scores_loo,
)
from step0_sector_delimitation.scripts.run_04_residual_audit_and_freeze import (
    summarize_residual_audit,
    summarize_stratified_precision,
)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "step0_sector_delimitation" / "scripts"))
import label_patents  # noqa: E402


class TestStep0Alignment(unittest.TestCase):
    """Validate Step 0 Query v1.2 config, taxonomy verification, labelling, and Semantic Residual math."""

    def test_step_folders_exist_and_legacy_folders_removed(self) -> None:
        root = Path(__file__).resolve().parent.parent
        for step_dir in (
            "step0_sector_delimitation",
            "step1_macro_landscape",
            "step2_competitive_landscape",
            "step3_present_valuation",
            "step4_future_scoring",
            "step5_strategic_synthesis",
        ):
            self.assertTrue((root / step_dir / "README.md").is_file(), f"Missing README in {step_dir}")
        for legacy_dir in ("step3_valuation_and_quadrant", "step4_strategic_synthesis"):
            self.assertFalse((root / legacy_dir).exists(), f"Legacy pre-split folder still present: {legacy_dir}")
        self.assertFalse((root / "exploration").exists())
        self.assertFalse((root / "outputs").exists())

    def test_sector_yaml_loads_v20_without_yaml_no_bug(self) -> None:
        cfg = load_sector_config()
        self.assertEqual(cfg["query_version"], "v2.0")
        self.assertEqual(cfg["validation"]["labels"], ["core", "borderline", "no"])
        self.assertEqual(get_class_prefixes(cfg), ["B25J", "B62D57/032"])
        self.assertIn("humanoid", get_active_keywords(cfg))
        self.assertIn("two-leg", get_active_keywords(cfg))
        self.assertIn("legged", get_rejected_keywords(cfg))
        blocks = get_expansion_blocks(cfg)
        self.assertEqual([b["name"] for b in blocks], ["zmp_stability", "biped_upper_anatomy"])
        self.assertIn("zmp", get_all_query_keywords(cfg))
        self.assertIn("upper body", get_all_query_keywords(cfg))
        self.assertEqual(len(cfg["seeds"]), 15)
        self.assertEqual(cfg["semantic_search"]["model_name"], "graziasveva93/sbert-adapt-ub")

    def test_normalize_symbol_prefix_strips_spaces_and_wildcards(self) -> None:
        self.assertEqual(normalize_symbol_prefix("B62D  57/032%"), "B62D57/032")
        self.assertEqual(normalize_symbol_prefix(" B25J "), "B25J")

    def test_select_best_family_text_prefers_english_over_cjk_and_longer_text(self) -> None:
        empty = select_best_family_text(
            pd.DataFrame(columns=["docdb_family_id", "appln_title_lg", "appln_title", "appln_abstract_lg", "appln_abstract"])
        )
        self.assertEqual(list(empty.columns), ["docdb_family_id", "title", "abstract"])
        self.assertTrue(empty.empty)

        df = pd.DataFrame(
            {
                "docdb_family_id": [101, 101, 101, 102, 102],
                "appln_title_lg": ["zh", "EN", "en", "ja", "ja"],
                "appln_title": [
                    "人形机器人双足行走控制方法及系统与装置",
                    "Humanoid robot",
                    "Bipedal humanoid robot locomotion controller",
                    "二足歩行ロボット",
                    "二足歩行ロボットの姿勢制御装置および制御方法",
                ],
                "appln_abstract_lg": ["zh", "en", "zh", "ja", "ja"],
                "appln_abstract": [
                    "一种用于人形机器人的双足动态平衡控制方法，显著提升行走稳定性。",
                    "A bipedal humanoid robot controller maintaining dynamic balance during walking.",
                    "",
                    "短い要約",
                    "より長い日本語の要約テキスト",
                ],
            }
        )
        res = select_best_family_text(df).set_index("docdb_family_id")
        self.assertEqual(res.loc[101, "title"], "Bipedal humanoid robot locomotion controller")
        self.assertEqual(
            res.loc[101, "abstract"],
            "A bipedal humanoid robot controller maintaining dynamic balance during walking.",
        )
        self.assertEqual(res.loc[102, "title"], "二足歩行ロボットの姿勢制御装置および制御方法")
        self.assertEqual(res.loc[102, "abstract"], "より長い日本語の要約テキスト")

    def test_select_representative_publication_keeps_coherent_row_priority(self) -> None:
        empty = select_representative_publication(
            pd.DataFrame(columns=["docdb_family_id", "publn_auth", "publn_nr", "publn_kind", "publn_date"])
        )
        self.assertEqual(list(empty.columns), ["docdb_family_id", "publn_auth", "publn_nr", "publn_kind"])
        self.assertTrue(empty.empty)

        df = pd.DataFrame(
            {
                "docdb_family_id": [201, 201, 201, 201, 202, 202, 203, 203],
                "publn_auth": ["CN", "EP", "EP", "US", "DE", "FR", "US", "US"],
                "publn_nr": ["109000001", "3500000", "3500000", "11000000", "102020001", "3090001", "", "12000000"],
                "publn_kind": ["A", "A1", "B1", "B2", "A1", "A1", "B2", "A1"],
                "publn_date": [
                    "2018-01-01",
                    "2019-06-01",
                    "2021-03-15",
                    "2021-01-01",
                    "9999-12-31",
                    "2020-05-01",
                    "2022-01-01",
                    None,
                ],
            }
        )
        res = select_representative_publication(df).set_index("docdb_family_id")
        self.assertEqual(tuple(res.loc[201, ["publn_auth", "publn_nr", "publn_kind"]]), ("EP", "3500000", "B1"))
        self.assertEqual(tuple(res.loc[202, ["publn_auth", "publn_nr", "publn_kind"]]), ("FR", "3090001", "A1"))
        self.assertEqual(tuple(res.loc[203, ["publn_auth", "publn_nr", "publn_kind"]]), ("US", "12000000", "A1"))

    def test_summarize_top_applicants_and_count_known_players(self) -> None:
        df = pd.DataFrame(
            {
                "docdb_family_id": [1, 1, 2, 3, 4],
                "psn_name": [
                    "HONDA MOTOR CO LTD",
                    "HONDA MOTOR CO LTD",
                    "HONDA RESEARCH INSTITUTE",
                    "UBTECH ROBOTICS CORP",
                    "SOFTBANK ROBOTICS EUROPE",
                ],
                "person_ctry_code": ["JP", "JP", "JP", "CN", "FR"],
            }
        )
        top = summarize_top_applicants(df, limit=2)
        self.assertEqual(len(top), 2)
        self.assertEqual(top.iloc[0]["psn_name"], "HONDA MOTOR CO LTD")
        self.assertEqual(int(top.iloc[0]["families"]), 1)

        counts = count_known_players(df, ["HONDA", "UBTECH", "TESLA"])
        self.assertEqual(int(counts["HONDA"]), 2)
        self.assertEqual(int(counts["UBTECH"]), 1)
        self.assertEqual(int(counts["TESLA"]), 0)

    def test_build_verified_taxonomy_passes_strict_cpc_audit(self) -> None:
        cfg = load_sector_config()
        mock_cpc: dict[str, tuple[int | str, str, str]] = {
            "B25J": ("", "MANIPULATORS", "MANIPULATORS"),
            "B62D57/00": (0, "Vehicles characterised by having other than circular wheels", "Vehicles"),
            "B62D57/032": (2, "with alternately or sequentially lifted legs", "Vehicles > legs"),
        }
        taxonomy, report_df, missing = build_verified_taxonomy(mock_cpc, cfg, zip_name="mock.zip")
        self.assertEqual(missing, [])
        self.assertEqual(len(report_df), 2)
        self.assertTrue((report_df["status"] == "VERIFIED").all())

        with tempfile.TemporaryDirectory() as tmpdir:
            yaml_path = Path(tmpdir) / "cpc_taxonomy_verified.yaml"
            with yaml_path.open("w", encoding="utf-8") as handle:
                yaml.safe_dump(taxonomy, handle, sort_keys=False)
            rc = cmd_audit_yaml(mock_cpc, yaml_path, strict=True)
            self.assertEqual(rc, 0)

    def test_focal_scores_loo_contrastive_and_wilson_ci(self) -> None:
        embs = np.array(
            [
                [1.0, 0.0],
                [0.95, 0.31225],
                [0.0, 1.0],
                [0.1, 0.99499],
            ],
            dtype=np.float32,
        )
        core_mask = np.array([True, True, False, False])
        no_mask = np.array([False, False, True, True])
        max_sim, topk_sim = focal_scores_loo(embs, core_mask, top_k=2)
        self.assertGreater(max_sim[0], max_sim[2])
        self.assertGreater(topk_sim[0], topk_sim[2])

        c_loo, pos_loo, neg_loo = contrastive_focal_scores_loo(embs, core_mask, no_mask, top_k=1, alpha=0.5)
        self.assertGreater(c_loo[0], c_loo[2])
        self.assertAlmostEqual(float(c_loo[0]), float(pos_loo[0] - 0.5 * neg_loo[0]), places=5)

        cand = np.array([[0.98, 0.199], [0.05, 0.99875]], dtype=np.float32)
        c_cand, _, _, _ = contrastive_focal_scores_candidates(
            cand, embs[core_mask], embs[no_mask], top_k=2, alpha=0.5
        )
        self.assertGreater(c_cand[0], c_cand[1])

        p, lo, hi = wilson_ci(25, 30)
        self.assertAlmostEqual(p, 25 / 30, places=4)
        self.assertGreater(lo, 0.65)
        self.assertLess(hi, 0.95)

    def test_filter_residual_exclusions_strips_quadrupeds_v2_noise_and_keeps_overrides(self) -> None:
        cfg = load_sector_config()
        excl_cfg = cfg["semantic_search"]["residual_exclusions"]
        df = pd.DataFrame(
            {
                "docdb_family_id": [1, 2, 3, 4, 5],
                "text": [
                    "Four-foot robot walking mechanism comprising linear joints",
                    "Linearly-driven parallel-connected six-legged walking robot",
                    "Reconfigurable quadruped-to-bipedal robot with upper torso",
                    "Zero moment point walking control method for legged robot",
                    "Autonomous overhead wire crawler inspection robot for power lines",
                ],
            }
        )
        kept, excluded = filter_residual_exclusions(
            df,
            exclude_terms=excl_cfg["exclude_terms"],
            keep_override_terms=excl_cfg["keep_override_terms"],
        )
        self.assertEqual(kept["docdb_family_id"].tolist(), [3, 4])
        self.assertEqual(excluded["docdb_family_id"].tolist(), [1, 2, 5])

    def test_label_resolution_residual_audit_and_stratified_precision(self) -> None:
        self.assertEqual(resolve_gold_label({"final_label": "", "label_1": "Core", "label_2": "no"}), "core")
        self.assertEqual(resolve_gold_label({"final_label": "no", "label_1": "core"}), "no")
        df = pd.DataFrame(
            {
                "docdb_family_id": [1, 2, 3, 4],
                "final_label": ["core", "borderline", "no", "core"],
            }
        )
        res = summarize_residual_audit(df)
        self.assertEqual(res["n_labelled"], 4)
        self.assertEqual(res["strict_precision"], 0.5)
        self.assertEqual(res["broad_precision"], 0.75)

        strat = summarize_stratified_precision(
            [
                ("v12_baseline", 3800, {"n_labelled": 100, "strict_precision": 0.28, "broad_precision": 0.91}),
                ("v20_delta", 200, {"n_labelled": 30, "strict_precision": 0.60, "broad_precision": 0.85}),
            ]
        )
        self.assertEqual(strat["stratified_population_N"], 4000)
        self.assertAlmostEqual(strat["stratified_broad_precision"], 0.907, places=3)
        self.assertAlmostEqual(strat["stratified_strict_precision"], 0.296, places=3)

    def test_matteo_package_assignments_and_feedback_packet(self) -> None:
        assigned = label_patents.get_annotator_assignments("Matteo")
        self.assertEqual(len(assigned), 40)
        assigned_all = label_patents.get_annotator_assignments("Matteo", all_rows=True, n_rows=100)
        self.assertEqual(len(assigned_all), 100)
        self.assertTrue(all(a.target_col == "final_label" for a in assigned_all))

        with tempfile.TemporaryDirectory(
            dir=Path(__file__).resolve().parent.parent / "step0_sector_delimitation" / "outputs"
        ) as tmp_out:
            out_dir = Path(tmp_out)
            rep_dir = out_dir / "mock_reports"
            qa = pd.DataFrame({"docdb_family_id": [1, 2], "priority_year": [2020, 2021]})
            m_path, p_path, r_path = write_run_manifest(
                out_dir,
                run_id="TEST-RUN",
                script="test.py",
                env="TEST",
                parameters={"k": 10},
                metrics={"n": 2},
                artifacts=["a.csv"],
                tables=[("Sample", qa, 5)],
                decision_questions=["Proceed to next run?"],
                report_filename="test_report.md",
                reports_dir=rep_dir,
            )
            self.assertTrue(m_path.is_file())
            self.assertTrue(p_path.is_file())
            self.assertIsNotNone(r_path)
            self.assertTrue(r_path.is_file())


if __name__ == "__main__":
    unittest.main()
