"""Unit tests for Step 0 alignment (config, CPC taxonomy builder, Query B, audit & feedback packet)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from scripts.cpc_tools import cmd_audit_yaml
from src.step0.config_loader import (
    extract_candidate_entries,
    load_focal_patents,
    load_sector_config,
    write_run_manifest,
)
from src.step0.patstat_queries import normalize_cpc_prefix
from step0_sector_delimitation.scripts.run_00_build_cpc_taxonomy import build_verified_taxonomy
from step0_sector_delimitation.scripts.run_03_query_b_semantic_residual import (
    compute_focal_scores,
    summarize_score_quantiles,
    tokenize,
)
from step0_sector_delimitation.scripts.run_04_audit_and_freeze import (
    build_union_pool,
    draw_stratified_sample,
    evaluate_query,
)


class TestStep0Alignment(unittest.TestCase):
    """Validate Step 0 configs, taxonomy verification, offline scoring, and feedback packets."""

    def test_step_folders_exist_and_legacy_folders_removed(self) -> None:
        root = Path(__file__).resolve().parent.parent
        for step_dir in (
            "step0_sector_delimitation",
            "step1_macro_landscape",
            "step2_competitive_landscape",
            "step3_valuation_and_quadrant",
            "step4_strategic_synthesis",
        ):
            self.assertTrue((root / step_dir / "README.md").is_file(), f"Missing README in {step_dir}")
        self.assertFalse((root / "exploration").exists())
        self.assertFalse((root / "outputs").exists())

    def test_sector_config_loads_and_has_candidates(self) -> None:
        cfg = load_sector_config()
        entries = extract_candidate_entries(cfg)
        self.assertGreaterEqual(len(entries), 15)
        self.assertEqual(cfg["time_window"]["hygiene"]["ipr_type"], "PI")
        self.assertEqual(cfg["time_window"]["hygiene"]["max_appln_id_exclusive"], 900_000_000)
        self.assertEqual(cfg["query_b"]["sbert_model"], "graziasveva93/sbert-adapt-ub")

    def test_focal_patents_template_starts_empty(self) -> None:
        self.assertEqual(load_focal_patents(), [])

    def test_normalize_cpc_prefix_strips_spaces_and_wildcards(self) -> None:
        self.assertEqual(normalize_cpc_prefix("B62D  57/032%"), "B62D57/032")
        self.assertEqual(normalize_cpc_prefix(" B25J 9/16 "), "B25J9/16")

    def test_build_verified_taxonomy_passes_strict_cpc_audit(self) -> None:
        cfg = load_sector_config()
        entries = extract_candidate_entries(cfg)
        mock_cpc: dict[str, tuple[int | str, str, str]] = {}
        for item in entries:
            mg = item["main_group"]
            sym = item["symbol"]
            mock_cpc[mg] = (0, f"Title for {mg}", f"Title for {mg}")
            if sym != mg:
                mock_cpc[sym] = (2, f"Title for {sym}", f"Title for {mg} > Title for {sym}")

        taxonomy, report_df, missing = build_verified_taxonomy(mock_cpc, cfg, zip_name="mock.zip")
        self.assertEqual(missing, [])
        self.assertEqual(len(report_df), len(entries))
        self.assertTrue((report_df["status"] == "VERIFIED").all())

        with tempfile.TemporaryDirectory() as tmpdir:
            yaml_path = Path(tmpdir) / "cpc_taxonomy_verified.yaml"
            with yaml_path.open("w", encoding="utf-8") as handle:
                yaml.safe_dump(taxonomy, handle, sort_keys=False)
            rc = cmd_audit_yaml(mock_cpc, yaml_path, strict=True)
            self.assertEqual(rc, 0)

    def test_query_b_tokenize_focal_and_quantiles(self) -> None:
        self.assertEqual(tokenize("Humanoid-Robot: ZMP (2025)!"), ["humanoid", "robot", "zmp", "2025"])
        embs = np.array([[1.0, 0.0], [0.0, 1.0], [0.6, 0.8]], dtype=np.float32)
        scores = compute_focal_scores(embs, [0])
        np.testing.assert_allclose(scores, [1.0, 0.0, 0.6], atol=1e-6)
        qdf = summarize_score_quantiles(pd.DataFrame({"s": scores}), ["s"])
        self.assertEqual(list(qdf["score"]), ["s"])

    def test_audit_union_stratification_metrics_and_feedback_packet(self) -> None:
        qa = pd.DataFrame(
            {
                "docdb_family_id": [1, 2, 3, 4],
                "earliest_filing_year": [2020, 2021, 2022, 2023],
                "appln_title": ["t1", "t2", "t3", "t4"],
                "appln_abstract": ["a1", "a2", "a3", "a4"],
            }
        )
        qb = pd.DataFrame(
            {
                "docdb_family_id": [3, 4, 5, 6],
                "earliest_filing_year": [2022, 2023, 2023, 2024],
                "appln_title": ["t3", "t4", "t5", "t6"],
                "appln_abstract": ["a3", "a4", "a5", "a6"],
                "query_b_score": [0.9, 0.85, 0.8, 0.75],
                "in_sbert_topk": [True, True, True, False],
            }
        )
        union_df = build_union_pool(qa, qb)
        self.assertEqual(sorted(union_df["docdb_family_id"].tolist()), [1, 2, 3, 4, 5])
        self.assertEqual(
            union_df["stratum"].value_counts().to_dict(),
            {"A_only": 2, "A_and_B": 2, "B_only_residual": 1},
        )

        samp = draw_stratified_sample(union_df, sample_size=3, random_state=42)
        self.assertEqual(len(samp), 3)
        self.assertIn("is_relevant", samp.columns)

        metrics = evaluate_query(np.array([True, True, False, False]), np.array([True, False, True, False]))
        self.assertEqual(metrics["precision"], 0.5)
        self.assertEqual(metrics["recall"], 0.5)
        self.assertEqual(metrics["f1"], 0.5)

        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir) / "out"
            rep_dir = Path(tmpdir) / "reports"
            out_dir.mkdir()
            # Use paths inside PROJECT_ROOT? No, pass relative-safe or test feedback packet directly:
            # write_run_manifest prints relative_to(PROJECT_ROOT), so test inside a temp dir under outputs:
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent.parent / "step0_sector_delimitation" / "outputs") as tmp_out:
            out_dir = Path(tmp_out)
            rep_dir = out_dir / "mock_reports"
            m_path, p_path, r_path = write_run_manifest(
                out_dir,
                run_id="TEST-RUN",
                script="test.py",
                env="TEST",
                parameters={"k": 10},
                metrics={"n": 5},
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
            self.assertIn("Proceed to next run?", p_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
