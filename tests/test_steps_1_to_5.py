"""Comprehensive offline unit tests for Steps 1-5 modules and scripts."""

from __future__ import annotations

import importlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from src.common.io_helpers import PROJECT_ROOT, load_groups_map, load_pipeline_config
from src.common.tip_helpers import parse_claims_structure, strip_tags, text_in
from src.step1.macro_metrics import (
    borrow_person_countries_across_family,
    compute_growth_vs_baseline,
    compute_maturity_matrix,
    compute_rta_srta,
    compute_topic_evolution_shares,
    rescale_wipo_weights_dataframe,
    split_equally_dataframe,
)
from src.step2.competitive_metrics import (
    benchmark_gold_standard_500,
    build_inter_firm_citation_balance,
    clean_with_cleanco,
    clean_with_dictionary,
    compute_entry_exit_and_top_players,
    compute_epsg3035_distance_decay,
    deduplicate_tls215_categories,
    extract_npl_years_and_lags,
    filter_corporate_owners,
    harmonize_name,
    infer_unknown_applicant_type,
    locate_modal_inventor_regions,
    precision_recall_f1,
    prepare_applicants,
    resolve_inventors_with_docdb_borrowing,
    run_jth_localisation_suite,
    six_measures,
)
from src.step3.valuation_metrics import (
    combine_scores,
    compute_bias_corrected_herfindahl_diversity,
    compute_legal_claim_indicators,
    compute_national_family_metrics,
    compute_polito_leonardo_subscores,
    flag_xi_blocking_families,
    forward_citations_with_completeness,
    normalise_by_cohort,
    parse_tls231_validated_ep_states,
    run_present_score_sensitivity_suite,
)
from src.step4.future_scoring import (
    FORBIDDEN_EX_POST_COLUMNS,
    aggregate_patent_predictions_to_firms,
    assert_zero_leakage,
    build_magic_quadrant_table,
    compute_company_future_scorecard,
    extract_family_cpc_main_group_pairs,
    flag_novel_recombinations,
    synthesize_econometric_and_predictive_future,
)
from src.step5.strategy_synthesis import (
    build_empirical_theory_synthesis_table,
    diagnose_lifecycle_phase,
    evaluate_e3value_ecosystem_reciprocity,
    recommend_electrolux_targets,
)


class TestSteps1To5Pipeline(unittest.TestCase):
    """Verify mathematical accuracy, hygiene guards, and clean importability across Steps 1-5."""

    def test_all_step_run_scripts_import_cleanly_offline(self) -> None:
        modules = [
            "step1_macro_landscape.scripts.run_01_temporal_dynamics_and_baseline",
            "step1_macro_landscape.scripts.run_02_technology_mix_and_maturity",
            "step1_macro_landscape.scripts.run_03_geography_markets_vs_origin",
            "step1_macro_landscape.scripts.run_04_epab_fulltext_and_bertopic",
            "step2_competitive_landscape.scripts.run_01_applicant_harmonization",
            "step2_competitive_landscape.scripts.run_02_concentration_and_entry_exit",
            "step2_competitive_landscape.scripts.run_03_ep_citations_and_npl_science",
            "step2_competitive_landscape.scripts.run_04_jth_spatial_spillovers",
            "step3_present_valuation.scripts.run_01_grant_lag_and_panel_calibration",
            "step3_present_valuation.scripts.run_02_clarivate_4d_present_score",
            "step3_present_valuation.scripts.run_03_mature_22_indicators_and_polito_profiles",
            "step4_future_scoring.scripts.run_01_ex_ante_feature_store",
            "step4_future_scoring.scripts.run_02_econometric_and_rule_based_future",
            "step4_future_scoring.scripts.run_03_predictive_ml_and_multimodal",
            "step4_future_scoring.scripts.run_04_future_synthesis_and_magic_quadrant",
            "step5_strategic_synthesis.scripts.run_01_theory_metric_and_pest_synthesis",
            "step5_strategic_synthesis.scripts.run_02_electrolux_shortlist_and_e3value",
            "step5_strategic_synthesis.scripts.run_03_compile_report_and_deck_scaffold",
        ]
        for mod_name in modules:
            mod = importlib.import_module(mod_name)
            self.assertTrue(hasattr(mod, "main"), f"Missing main() in {mod_name}")

    def test_configs_and_epab_xml_claim_parsers(self) -> None:
        cfg = load_pipeline_config()
        self.assertEqual(cfg["step1"]["last_complete_year"], 2022)
        with TemporaryDirectory() as tmp:
            groups_path = Path(tmp) / "groups.yaml"
            groups_path.write_text("groups: {}\n", encoding="utf-8")
            self.assertEqual(load_groups_map(groups_path), {})

        self.assertEqual(strip_tags("<p num='0001'>0&le;x&lt;1</p>"), "0≤x<1")
        self.assertEqual(text_in({"en": "<b>Biped</b>", "de": "Zweibeiner"}, "EN"), "Biped")
        self.assertEqual(text_in({"language": "DE", "text": "Nur Deutsch"}, "EN"), "")

        xml_claims = [
            {
                "language": "EN",
                "text": (
                    "<claim num='0001'><claim-text>1. A bipedal humanoid robot comprising a torso, "
                    "two articulated legs, and a zero moment point controller.</claim-text></claim>"
                    "<claim num='0002'><claim-text>2. The robot of claim 1 wherein each leg includes "
                    "a quasi-direct drive actuator.</claim-text></claim>"
                ),
            }
        ]
        parsed = parse_claims_structure(xml_claims, language="EN")
        self.assertEqual(parsed["n_claims"], 2)
        self.assertEqual(parsed["claim_1_words"], 16)

        ind = compute_legal_claim_indicators(xml_claims, language="EN")
        self.assertEqual(ind["n_claims"], 2)
        self.assertGreater(float(ind["smog_index"]), 3.0)
        self.assertIsNotNone(ind["coleman_liau_index"])

        # Numbered plain-text claims (sequential 1. -> 2.) must segment cleanly
        numbered_flat = (
            "1. A humanoid actuator comprising a harmonic drive and torque sensor. "
            "2. The actuator of claim 1 further comprising a tactile skin layer."
        )
        parsed_num = parse_claims_structure(numbered_flat, language="EN")
        self.assertEqual(parsed_num["n_claims"], 2)
        self.assertEqual(parsed_num["claim_1_words"], 10)

        # Unsegmented flattened claims (no <claim> tags and no 1. -> 2. boundaries) must return None
        unsegmented_flat = (
            "A bipedal humanoid robot comprising a torso and two articulated legs. "
            "The robot according to claim 1 wherein each leg includes a quasi-direct drive actuator."
        )
        parsed_uncertain = parse_claims_structure(unsegmented_flat, language="EN")
        self.assertIsNone(parsed_uncertain["claim_1_words"])
        self.assertIsNone(parsed_uncertain["n_claims"])
        self.assertTrue(bool(parsed_uncertain["full_claims_text"]))
        ind_uncertain = compute_legal_claim_indicators(unsegmented_flat, language="EN")
        self.assertIsNone(ind_uncertain["claim_1_words"])
        self.assertTrue(np.isnan(ind_uncertain["claim_1_breadth_inv"]))
        self.assertGreater(float(ind_uncertain["smog_index"]), 3.0)

        # JSON-serialized and Python-repr-serialized epab_claims_raw loaded from CSV must filter EN & parse <claim> XML
        raw_payload = [
            {"language": "DE", "text": "<claim num='0001'>Ein humanoider Roboter.</claim>"},
            {
                "language": "EN",
                "text": (
                    "<claim num='0001'>A bipedal robot with two articulated legs.</claim>"
                    "<claim num='0002'>The robot of claim 1 with a torque sensor.</claim>"
                ),
            },
        ]
        import json as _json

        for serialized in (_json.dumps(raw_payload), repr(raw_payload)):
            parsed_ser = parse_claims_structure(serialized, language="EN")
            self.assertEqual(parsed_ser["n_claims"], 2)
            self.assertEqual(parsed_ser["claim_1_words"], 7)

    def test_step1_growth_fractional_srta_maturity_and_borrowing(self) -> None:
        annual = pd.DataFrame(
            [
                {"scope": "Humanoid robotics", "level": "family", "year": 2000, "n": 10, "n_pct": 2},
                {"scope": "Humanoid robotics", "level": "family", "year": 2022, "n": 110, "n_pct": 33},
                {"scope": "Humanoid robotics", "level": "family", "year": 2024, "n": 40, "n_pct": 10},
                {"scope": "all patents", "level": "family", "year": 2000, "n": 1000, "n_pct": 100},
                {"scope": "all patents", "level": "family", "year": 2022, "n": 3000, "n_pct": 450},
            ]
        )
        _, summary = compute_growth_vs_baseline(annual, year_min=2000, last_complete_year=2022)
        sec_row = summary[summary["scope"] == "Humanoid robotics"].iloc[0]
        # Truncated 2024 must be excluded from total_complete_window (10 + 110 = 120) and growth (+1000%)
        self.assertEqual(sec_row["total_complete_window"], 120)
        self.assertAlmostEqual(sec_row["cum_growth_pct"], 1000.0, places=2)

        # Fractional CPC ($1/K$) & rescaled WIPO (`w / w_total` = 1 per family)
        cpc_in = pd.DataFrame(
            {"unit_id": [1, 1, 2], "year": [2020, 2020, 2021], "category": ["B25J", "B62D", "B25J"]}
        )
        cpc_frac = split_equally_dataframe(cpc_in)
        self.assertAlmostEqual(float(cpc_frac["n_frac"].sum()), 2.0, places=5)

        wipo_in = pd.DataFrame(
            {
                "unit_id": [10, 10],
                "year": [2021, 2021],
                "techn_field_nr": [25, 6],
                "weight": [3.0, 1.0],  # Multi-application family summing to 4.0 before rescaling
            }
        )
        wipo_frac = rescale_wipo_weights_dataframe(wipo_in)
        self.assertAlmostEqual(float(wipo_frac["n_frac"].sum()), 1.0, places=5)

        base_frac = pd.DataFrame({"category": ["B25J", "B62D"], "year": [2020, 2020], "n_frac": [10.0, 90.0]})
        srta_df = compute_rta_srta(cpc_frac, base_frac, cat_col="category", last_complete_year=2022)
        self.assertTrue((srta_df["SRTA"].between(-1.0, 1.0)).all())

        mat_in = pd.DataFrame(
            {
                "cpc4": ["B62D", "B62D", "G06N", "G06N"],
                "year": [2020, 2021, 2021, 2022],
                "n_frac": [8.0, 2.0, 1.0, 9.0],
            }
        )
        mat_df, _ = compute_maturity_matrix(mat_in, cat_col="cpc4", year_min=2020, last_complete_year=2022, min_cumulative_weight=2.0)
        g06n_r = float(mat_df.loc[mat_df["cpc4"] == "G06N", "relative_recency_R"].iloc[0])
        b62d_r = float(mat_df.loc[mat_df["cpc4"] == "B62D", "relative_recency_R"].iloc[0])
        self.assertGreater(g06n_r, b62d_r)

        # DOCDB family country borrowing: domestic CN application rescued from WO sibling
        pers_links = pd.DataFrame(
            [
                {"docdb_family_id": 99, "appln_id": 1, "appln_auth": "CN", "year": 2021, "person_id": 501, "role": "inventor", "ctry": "  "},
                {"docdb_family_id": 99, "appln_id": 2, "appln_auth": "WO", "year": 2021, "person_id": 502, "role": "inventor", "ctry": "CN"},
            ]
        )
        rescued, b_stats = borrow_person_countries_across_family(pers_links)
        self.assertEqual(b_stats["inventor_borrowed_located_share"], 1.0)
        self.assertEqual(b_stats["inventor_rescued_appln_rows"], 1)
        self.assertTrue((rescued["ctry_clean"] == "CN").all())

        # BERTopic crosstab drops Topic -1
        bt_docs = pd.DataFrame({"year": [2020, 2020, 2021], "topic": [-1, 0, 1]})
        shares = compute_topic_evolution_shares(bt_docs)
        self.assertNotIn(-1, shares.columns)

    def test_step2_harmonization_concentration_citations_and_jth(self) -> None:
        self.assertEqual(clean_with_dictionary("KABUSHIKI KAISHA TOSHIBA"), "TOSHIBA")
        self.assertEqual(clean_with_cleanco("FIAT S.p.A."), "FIAT")
        # CJK legal-suffix preservation
        self.assertEqual(clean_with_dictionary("优必选科技股份有限公司"), "优必选科技")
        self.assertEqual(clean_with_dictionary("本田技研工业株式会社"), "本田技研工业")
        # Deterministic unknown psn_sector fallback
        gmap = {"FIGURE AI": r"\bFIGURE AI\b", "LIMX DYNAMICS (ZHUJI POWER)": r"\bZHUJI POWER\b|\bLIMX DYNAMICS\b"}
        self.assertEqual(infer_unknown_applicant_type("FIGURE AI INC.", "FIGURE AI", groups_map=gmap), "firm")
        self.assertEqual(infer_unknown_applicant_type("ZHUJI POWER", "LIMX DYNAMICS (ZHUJI POWER)", groups_map=gmap), "firm")
        self.assertEqual(infer_unknown_applicant_type("RENXING ROBOT SHANGHAI CO., LTD.", "RENXING ROBOT SHANGHAI"), "firm")
        self.assertEqual(infer_unknown_applicant_type("ZHEJIANG LAB", "ZHEJIANG LAB"), "government / non-profit")
        self.assertEqual(infer_unknown_applicant_type("SOME UNKNOWN PERSON", "SOME UNKNOWN PERSON"), "unknown")

        raw_mock = pd.DataFrame(
            [
                {"unit_id": 1, "year": 2024, "psn_name": "FIGURE AI INC.", "psn_sector": "", "ctry": "US", "psn_id": 1},
                {"unit_id": 2, "year": 2024, "psn_name": "ZHEJIANG LAB", "psn_sector": "", "ctry": "CN", "psn_id": 2},
            ]
        )
        clean_mock, _ = prepare_applicants(raw_mock, method="cleanco", groups_map=gmap)
        tmap = dict(zip(clean_mock["applicant"], clean_mock["type"]))
        self.assertEqual(tmap["FIGURE AI"], "firm")
        self.assertEqual(tmap["ZHEJIANG LAB"], "government / non-profit")
        corp_only = filter_corporate_owners(
            raw_mock.rename(columns={"unit_id": "docdb_family_id"}), method="cleanco", groups_map=gmap
        )
        self.assertEqual(corp_only["firm"].tolist(), ["FIGURE AI"])
        real_gmap = load_groups_map()
        self.assertEqual(harmonize_name("奥尔德巴伦机器人股份公司", method="cleanco", groups_map=real_gmap), "SOFTBANK / ALDEBARAN")

        prf = precision_recall_f1([1, 1, 2], ["A", "A", "A"])
        self.assertAlmostEqual(float(prf["precision"]), 1.0 / 3.0, places=3)
        self.assertAlmostEqual(float(prf["recall"]), 1.0, places=3)

        gold_csv = PROJECT_ROOT / "knowledge_lake_matteo_aldovardi/01_course_tutorials/tutorial_1/PATSTAT_500_label_datav4.csv"
        if gold_csv.exists():
            bench = benchmark_gold_standard_500(gold_csv)
            self.assertEqual(len(bench), 4)
            self.assertGreater(float(bench.loc[2, "F1"]), float(bench.loc[0, "F1"]))

        # Exact T11 [cell 17] concentration benchmark vectors
        m_eq = six_measures([5] * 10)
        self.assertAlmostEqual(float(m_eq["HH"]), 0.1, places=4)
        self.assertAlmostEqual(float(m_eq["Gini"]), 0.0, places=4)
        m_skew = six_measures([91] + [1] * 9)
        self.assertAlmostEqual(float(m_skew["CR4_pct"]), 94.0, places=2)
        self.assertAlmostEqual(float(m_skew["HH"]), 0.829, places=3)
        self.assertAlmostEqual(float(m_skew["Gini"]), 0.810, places=3)

        # Entry/exit masking & de novo vs de alio
        links = pd.DataFrame(
            [
                {"unit_id": 1, "year": 2015, "applicant": "HONDA", "type": "firm", "ctry": "JP", "psn_id": 10},
                {"unit_id": 2, "year": 2021, "applicant": "UNITREE", "type": "firm", "ctry": "CN", "psn_id": 20},
                {"unit_id": 3, "year": 2021, "applicant": "XIAOMI", "type": "firm", "ctry": "CN", "psn_id": 30},
            ]
        )
        first_ever = pd.DataFrame({"psn_id": [10, 20, 30], "first_patent_year": [1960, 2021, 2011]})
        top_df, ee_df = compute_entry_exit_and_top_players(
            links, first_ever, year_min=2015, last_complete_year=2022, split_year=2018, disappearance_mask_years=3
        )
        arch = dict(zip(top_df["applicant"], top_df["entrant_archetype"]))
        self.assertEqual(arch["UNITREE"], "de_novo_startup")
        self.assertEqual(arch["XIAOMI"], "de_alio_diversifier")
        self.assertTrue(pd.isna(ee_df.loc[ee_df["year"] == 2021, "rate_of_disappearance_pct"].iloc[0]))

        # TLS215 3-key deduplication & Tchibo Anomaly screen
        cat_in = pd.DataFrame(
            {
                "pat_publn_id": [1, 1],
                "citn_replenished": [0, 0],
                "citn_id": [1, 1],
                "citn_categ": ["XY", "A"],
            }
        )
        dedup_cat = deduplicate_tls215_categories(cat_in)
        self.assertEqual(len(dedup_cat), 1)
        self.assertEqual(dedup_cat["letters"].iloc[0], "AXY")

        ep_apps = pd.DataFrame({"appln_id": [1, 2, 3, 4], "appln_filing_year": [2018, 2019, 2020, 2021], "firm": ["SPEC", "A", "B", "C"]})
        back_cites = pd.DataFrame(
            {
                "citing_appln_id": [2, 3, 4],
                "cited_appln_id": [1, 1, 1],
                "citn_origin": ["APP", "APP", "APP"],
            }
        )
        _, _, tchibo = build_inter_firm_citation_balance(ep_apps, back_cites, tchibo_min_in=3)
        self.assertEqual(tchibo["firm"].tolist(), ["SPEC"])

        # NPL 3-stage year parser
        npl_in = pd.DataFrame(
            {
                "citing_appln_id": [1, 2, 3],
                "npl_publn_id": ["N1", "N2", "0"],
                "npl_publn_date": ["2016-05-01", "9999-12-31", ""],
                "npl_biblio": ["IEEE ICRA", "Proc. IROS (2017-09-24) pp. 1-8", "dummy"],
            }
        )
        npl_parsed, _ = extract_npl_years_and_lags(npl_in, ep_apps)
        self.assertEqual(len(npl_parsed), 2)
        self.assertEqual(npl_parsed["npl_year"].tolist(), [2016.0, 2017.0])

        # JTH NUTS-3 borrowing (retaining nuts_level == 4 REGPAT, dropping legacy FR222) & EPSG:3035 decay
        app_fam = pd.DataFrame({"appln_id": [10, 20], "docdb_family_id": [100, 200], "appln_auth": ["WO", "EP"]})
        fam_inv = pd.DataFrame(
            {
                "docdb_family_id": [100, 100, 200],
                "member_id": [10, 11, 20],
                "invt_seq_nr": [1, 1, 1],
                "person_id": [1, 1, 2],
                "person_ctry_code": ["", "IT", "DE"],
                "nuts": ["", "ITC11", "FR222"],  # ITC11 is valid 2021 w/ nuts_level=4; FR222 is obsolete!
                "nuts_level": [9, 4, 3],
            }
        )
        inv_res, inv_stats = resolve_inventors_with_docdb_borrowing(app_fam, fam_inv, {"ITC1"}, {"ITC11"})
        self.assertEqual(inv_stats["borrowed_applications"], 1)
        self.assertEqual(inv_stats["dropped_legacy_nuts_rows"], 1)
        self.assertEqual(inv_stats["regpat_nuts_level4_rows_retained"], 1)
        loc_df = locate_modal_inventor_regions(inv_res)
        self.assertEqual(loc_df.loc[10, "nuts3"], "ITC11")

        ep_loc = pd.DataFrame({"appln_filing_year": [2020, 2020], "ctry": ["IT", "DE"], "nuts2": ["ITC1", "DE21"], "nuts3": ["ITC11", "DE212"]}, index=[1, 2])
        cites = pd.DataFrame(
            {
                "citing_year": [2020, 2020],
                "origin": ["applicant", "examiner"],
                "ctry_citing": ["IT", "IT"],
                "ctry_cited": ["IT", "DE"],
                "nuts2_citing": ["ITC1", "ITC1"],
                "nuts2_cited": ["ITC1", "DE21"],
                "nuts3_citing": ["ITC11", "ITC11"],
                "nuts3_cited": ["ITC11", "DE212"],
            }
        )
        jth = run_jth_localisation_suite(cites, ep_loc)
        self.assertAlmostEqual(float(jth.loc[jth["level"] == "nuts3", "applicant_obs_pct"].iloc[0]), 100.0)
        xy = pd.DataFrame({"x": [4100000.0, 4400000.0], "y": [2400000.0, 2800000.0]}, index=["ITC11", "DE212"])
        decay_df, d_stats = compute_epsg3035_distance_decay(cites, ep_loc, xy)
        self.assertEqual(d_stats["median_distance_km"], 0.0)
        self.assertEqual(len(decay_df), 5)

    def test_step3_clarivate_4d_rrf_loo_and_mature_profiles(self) -> None:
        fams = pd.DataFrame(
            {
                "docdb_family_id": [1, 2, 3],
                "priority_year": [2016, 2016, 2022],
                "first_publn_year": [2018, 2018, 2023],
                "cpc4": ["B25J", "B25J", "B25J"],
            }
        )
        fcit = pd.DataFrame({"citing_family": [10, 11, 12], "cited_family": [1, 1, 3], "lag": [1, 3, 1]})
        fwd5 = forward_citations_with_completeness(fams, fcit, w=5, last_year=2025)
        self.assertEqual(float(fwd5.iloc[0]), 2.0)
        self.assertEqual(float(fwd5.iloc[1]), 0.0)
        self.assertTrue(pd.isna(fwd5.iloc[2]))  # 2023 + 5 > 2025 -> masked to NaN, NOT 0!

        norm5 = normalise_by_cohort(fwd5, fams, cohort_cols=("cpc4", "priority_year"), min_cell_size=2)
        self.assertAlmostEqual(float(norm5.iloc[0]), 2.0, places=4)

        xi_df = pd.DataFrame({"citing_family": [90, 91], "cited_family": [1, 1]})
        blk = flag_xi_blocking_families(fams.iloc[:2], xi_df, top_share=0.5)
        self.assertEqual(blk.loc[blk["docdb_family_id"] == 1, "blocking"].iloc[0], 1)

        # Exclude WO and padded 'T ' national translations!
        members = pd.DataFrame(
            {
                "docdb_family_id": [1, 1, 1, 1, 1, 1],
                "appln_auth": ["WO", "ES", "CN", "EP", "JP", "US"],
                "appln_kind": ["W ", "T ", "A ", "A ", "A ", "A "],
                "granted": ["N", "Y", "Y", "Y", "N", "Y"],
            }
        )
        nat = compute_national_family_metrics(members)
        self.assertEqual(nat["national_offices"].iloc[0], 4)  # WO and ES(T) excluded!
        self.assertEqual(nat["quadrilateral"].iloc[0], 1)
        self.assertAlmostEqual(float(nat["family_success"].iloc[0]), 0.75, places=4)

        # TLS231 PG25 NON-PAYMENT trap guard
        ev = pd.DataFrame(
            {
                "appln_id": [100, 100, 100],
                "event_code": ["PGFP", "PG25", "PG25"],
                "fee_country": ["DE", "", ""],
                "lapse_country": ["", "FR", "IT"],
                "lapse_text": ["", "LAPSE BECAUSE OF NON-PAYMENT OF DUE FEES", "LAPSE BECAUSE OF FAILURE TO SUBMIT A TRANSLATION"],
            }
        )
        ep_g = pd.DataFrame({"appln_id": [100], "docdb_family_id": [1]})
        st_df = parse_tls231_validated_ep_states(ev, ep_g)
        self.assertEqual(st_df["ep_states"].iloc[0], 2)  # DE + FR only; IT translation failure ignored!

        # Engine A (mean) vs Engine B (rrf) + LOO sensitivity (`T40` giant-vs-specialist property)
        firms_4d = pd.DataFrame(
            {
                "volume": [0.55, 0.03, 0.02, 0.02, 0.02],
                "influence": [1.05, 1.45, 0.90, 0.80, 0.70],
                "success": [0.72, 0.95, 0.70, 0.65, 0.55],
                "globalization": [9.5, 12.0, 8.0, 6.0, 4.0],
            },
            index=["GIANT", "SPECIALIST", "MID_A", "MID_B", "LOCAL"],
        )
        extras = pd.DataFrame(
            {
                "quadrilateral_share": [0.45, 0.80, 0.30, 0.10, 0.0],
                "blocking_share": [0.15, 0.30, 0.10, 0.05, 0.0],
            },
            index=firms_4d.index,
        )
        w = {"influence": 0.40, "globalization": 0.25, "success": 0.20, "volume": 0.15}
        sc_mean = combine_scores(firms_4d, w, method="mean")
        sc_rrf = combine_scores(firms_4d, w, method="rrf")
        self.assertEqual(sc_mean.idxmax(), "GIANT")       # Compensated by 6x volume!
        self.assertEqual(sc_rrf.idxmax(), "SPECIALIST")   # Rank 1 on 3 of 4 dimensions!
        sens = run_present_score_sensitivity_suite(firms_4d, extras, w, method="rrf")
        self.assertGreaterEqual(len(sens), 8)

        # HJT bias-corrected Originality (shared by Step 3 mature profiles & Step 4 ex-ante features)
        orig_in = pd.DataFrame({"docdb_family_id": [1, 1, 1, 1], "cpc4": ["B25J", "B62D", "G06N", "G05D"]})
        orig = compute_bias_corrected_herfindahl_diversity(orig_in)
        self.assertAlmostEqual(float(orig.loc[1]), 1.0, places=4)  # (4/3) * (1 - 0.25) = 1.0!

    def test_step4_zero_leakage_future_score_and_magic_quadrant(self) -> None:
        # Zero-Leakage Rule: any ex-post column in the t0 feature set must raise
        if FORBIDDEN_EX_POST_COLUMNS:
            leaky_col = sorted(FORBIDDEN_EX_POST_COLUMNS)[0]
            with self.assertRaises(Exception):
                assert_zero_leakage(pd.DataFrame({leaky_col: [1.0]}), [leaky_col])
        assert_zero_leakage(pd.DataFrame({"early_family_size_t0": [1.0]}), ["early_family_size_t0"])

        # Global Recombination Novelty (NR)
        fam_cpc = pd.DataFrame(
            {
                "docdb_family_id": [1, 1],
                "priority_year": [2023, 2023],
                "cpc_class_symbol": ["B25J15/08", "G06N3/08"],
            }
        )
        pairs = extract_family_cpc_main_group_pairs(fam_cpc)
        glob_fy = pd.DataFrame({"cpc_a": ["B25J15"], "cpc_b": ["G06N3"], "global_first_year": [2023]})
        nov = flag_novel_recombinations(pairs, glob_fy, burn_in_year=2005)
        self.assertEqual(int(nov.loc[1]), 1)

        pat_df = compute_polito_leonardo_subscores(
            pd.DataFrame(
                {
                    "docdb_family_id": [1, 2],
                    "priority_year": [2022, 2023],
                    "cpc4": ["B25J", "B62D"],
                    "n_inventors": [4, 2],
                    "n_cpc4": [2, 1],
                    "originality": [0.8, 0.1],
                    "novel_recomb": [1, 0],
                    "n_npl_cites": [2, 0],
                    "has_xy_search": [0, 1],
                    "no_xy_vulnerability": [1, 0],
                    "is_granted": [1, 0],
                    "claim_1_breadth_inv": [1.5, 0.5],
                    "n_claims": [14, 6],
                    "docdb_family_size": [6, 1],
                    "is_pct": [1, 0],
                    "n_co_applicants": [1, 1],
                }
            )
        )
        ff_all = pd.DataFrame({"docdb_family_id": [1, 2], "firm": ["STARTUP_VIS", "LOCAL"]})
        econ_scores, _ = compute_company_future_scorecard(
            pat_df,
            ff_all,
            future_window=(2020, 2025),
            prior_window=(2015, 2019),
            hot_subfields=["B25J"],
            future_weights={"novelty_recomb": 0.25, "originality_top10": 0.20, "science_closeness": 0.15, "hot_subfield_growth": 0.25, "claim1_breadth_and_legal": 0.15},
            min_recent_families=1,
        )
        firms_4d = pd.DataFrame(
            {
                "volume": [0.55, 0.03, 0.02, 0.02, 0.02],
                "influence": [1.05, 1.45, 0.90, 0.80, 0.70],
                "success": [0.72, 0.95, 0.70, 0.65, 0.55],
                "globalization": [9.5, 12.0, 8.0, 6.0, 4.0],
            },
            index=["GIANT", "SPECIALIST", "MID_A", "MID_B", "LOCAL"],
        )
        w = {"influence": 0.40, "globalization": 0.25, "success": 0.20, "volume": 0.15}
        sc_rrf = combine_scores(firms_4d, w, method="rrf")
        pres_df = firms_4d.reset_index().rename(columns={"index": "firm"}).assign(present_score_primary=sc_rrf.values)
        future_scores, _ = synthesize_econometric_and_predictive_future(econ_scores, pd.DataFrame())
        mq_df, _ = build_magic_quadrant_table(pres_df, future_scores)
        q_map = dict(zip(mq_df["firm"], mq_df["quadrant"]))
        self.assertEqual(q_map["STARTUP_VIS"], "Emerging Visionaries (Startup Watchlist)")

    def test_step4_rrf_average_ties_and_non_ep_xy_masking(self) -> None:
        # 1. Family A RRF: 1 leader + 4 tied zeros -> tied zeros must get average rank 3.5 (not min rank 2.0)
        tied_tbl = pd.DataFrame({"dim_a": [1.0, 0.0, 0.0, 0.0, 0.0]}, index=["LEAD", "Z1", "Z2", "Z3", "Z4"])
        rrf_s = combine_scores(tied_tbl, {"dim_a": 1.0}, method="rrf")
        # c = 5: rank 1 -> 100.0; average rank 3.5 -> 100 * 6 / 8.5 = 70.59 (min rank 2 would inflate to 85.71)
        self.assertAlmostEqual(float(rrf_s["LEAD"]), 100.0, places=2)
        self.assertAlmostEqual(float(rrf_s["Z1"]), round(100.0 * 6.0 / 8.5, 2), places=2)

        # 2. Family B RRF: tied zero top_decile_share must also use average rank
        pred_df = pd.DataFrame(
            {
                "docdb_family_id": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
                "pred_breakthrough_prob": [0.95, 0.90, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10],
            }
        )
        ff_df = pd.DataFrame(
            {
                "docdb_family_id": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
                "firm": ["TOP_FIRM", "TOP_FIRM", "Z1", "Z1", "Z2", "Z2", "Z3", "Z3", "Z4", "Z4"],
            }
        )
        firm_pred, _ = aggregate_patent_predictions_to_firms(pred_df, ff_df, min_recent_families=2)
        score_map = dict(zip(firm_pred["firm"], firm_pred["score_top_decile_share"]))
        self.assertAlmostEqual(score_map["TOP_FIRM"], 100.0, places=2)
        self.assertAlmostEqual(score_map["Z1"], round(100.0 * 6.0 / 8.5, 2), places=2)

        # 3. Non-EP firms (has_xy_search=NaN, claim_1_breadth_inv=NaN) must be exact 1.0 neutral on legal quality
        pat_ex_ante = pd.DataFrame(
            {
                "docdb_family_id": [101, 102, 103],
                "priority_year": [2023, 2023, 2023],
                "cpc4": ["B25J", "B25J", "B25J"],
                "novel_recomb": [1, 0, 0],
                "originality": [0.5, 0.5, 0.0],
                "n_npl_cites": [1, 1, 0],
                "claim_1_breadth_inv": [1.2, 0.8, np.nan],
                "has_xy_search": [0.0, 1.0, np.nan],
                "semantic_novelty_t0": [0.5, 0.5, 0.5],
            }
        )
        ff_legal = pd.DataFrame({"docdb_family_id": [101, 102, 103], "firm": ["EP_CLEAN", "EP_RISKY", "CN_ONLY"]})
        sc_df, _ = compute_company_future_scorecard(
            pat_ex_ante,
            ff_legal,
            future_window=(2020, 2025),
            prior_window=(2015, 2019),
            hot_subfields=["B25J"],
            future_weights={
                "novelty_recomb": 0.25,
                "originality_top10": 0.20,
                "science_closeness": 0.15,
                "hot_subfield_growth": 0.25,
                "claim1_breadth_and_legal": 0.15,
            },
            min_recent_families=1,
        )
        legal_map = dict(zip(sc_df["firm"], sc_df["claim1_breadth_and_legal"]))
        self.assertAlmostEqual(legal_map["CN_ONLY"], 1.0, places=3)
        self.assertGreater(legal_map["EP_CLEAN"], legal_map["CN_ONLY"])
        self.assertLess(legal_map["EP_RISKY"], legal_map["CN_ONLY"])

    def test_step5_lifecycle_targets_and_e3value_reciprocity(self) -> None:
        diag = diagnose_lifecycle_phase(hh_firm=0.018, entrant_family_share_recent=42.0, sector_recency_r=0.71)
        self.assertIn("Fluid Phase", diag["diagnosed_phase"])

        th_df = build_empirical_theory_synthesis_table({"firm_HH": 0.018, "sector_R": 0.71})
        self.assertEqual(len(th_df), 8)

        mq_sample = pd.DataFrame(
            [
                {"firm": "BOT_LEADER", "quadrant": "Leaders", "present_score_primary": 90.0, "future_score_primary": 85.0, "blocking_share": 0.22},
                {"firm": "HAND_VISION", "quadrant": "Visionaries", "present_score_primary": 58.0, "future_score_primary": 88.0, "blocking_share": 0.05},
                {"firm": "ACTUATOR_SPEC", "quadrant": "Niche Players", "present_score_primary": 60.0, "future_score_primary": 64.0, "blocking_share": 0.18},
            ]
        )
        tch = pd.DataFrame({"firm": ["ACTUATOR_SPEC"]})
        recs = recommend_electrolux_targets(mq_sample, tch, top_k=3)
        self.assertEqual(len(recs), 3)
        mode_map = dict(zip(recs["firm"], recs["recommended_entry_mode"]))
        self.assertIn("Bolt-On M&A", mode_map["ACTUATOR_SPEC"])
        self.assertIn("CVC Minority Equity", mode_map["HAND_VISION"])
        self.assertIn("RaaS Pilot", mode_map["BOT_LEADER"])

        cfg = load_pipeline_config()
        e3_df = evaluate_e3value_ecosystem_reciprocity(cfg["step5"]["e3value_scenarios"])
        rec_rows = e3_df[~e3_df["scenario"].str.contains("Counterfactual")]
        trap_rows = e3_df[e3_df["scenario"].str.contains("Counterfactual")]
        self.assertTrue(rec_rows["viable_positive_pi"].all())
        self.assertFalse(trap_rows["viable_positive_pi"].all())

    def test_step1_run05_visual_atlas_offline(self) -> None:
        import importlib.util
        import tempfile
        from pathlib import Path

        script_path = PROJECT_ROOT / "step1_macro_landscape/scripts/run_05_maps_and_visual_atlas.py"
        spec = importlib.util.spec_from_file_location("run_05_maps_and_visual_atlas", script_path)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        apps_df = pd.DataFrame(
            {
                "appln_id": [1, 2, 3, 4, 5, 6],
                "docdb_family_id": [10, 10, 20, 30, 40, 50],
                "appln_auth": ["CN", "EP", "US", "JP", "WO", "Other"],
                "appln_filing_year": [2020, 2020, 2021, 2022, 2022, 2021],
                "family_year": [2020, 2020, 2021, 2022, 2022, 2021],
            }
        )
        ctry_df = pd.DataFrame(
            {
                "ctry": ["US", "JP", "FR"],
                "applicant_borrowed_share_pct": [40.0, 35.0, 25.0],
                "inventor_borrowed_share_pct": [45.0, 30.0, 25.0],
            }
        )
        wtbl, supra = mod.build_world_markets_vs_origin_table(apps_df, ctry_df, last_complete_year=2022)
        self.assertAlmostEqual(supra["EP"], 16.667, places=2)
        self.assertAlmostEqual(supra["WO"], 16.667, places=2)
        self.assertNotIn("EP", wtbl["iso2"].tolist())
        self.assertIn("FR", wtbl["iso2"].tolist())

        piv = mod.compute_annual_stacked_shares(
            apps_df, year_col="appln_filing_year", cat_col="appln_auth", weight_col=None, year_min=2020, last_complete_year=2022
        )
        self.assertTrue(np.allclose(piv.sum(axis=1).values, 100.0))

        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            # Test fallback world heatmap + stacked panels + 2D UMAP/SVD KDE figure
            fig7_rel, used_poly = mod.plot_world_choropleth(wtbl, supra, None, tmp_p / "fig7.png")
            self.assertFalse(used_poly)
            self.assertTrue((tmp_p / "fig7.png").exists())

            mod.plot_temporal_stacked_panels(piv, piv, piv, tmp_p / "fig8.png")
            self.assertTrue((tmp_p / "fig8.png").exists())

            rng = np.random.default_rng(42)
            X = rng.normal(size=(16, 12))
            xy, _ = mod.project_embeddings_2d(X, random_state=42)
            coords = pd.DataFrame({"x": xy[:, 0], "y": xy[:, 1], "topic": [0] * 8 + [1] * 6 + [-1] * 2})
            tinfo = pd.DataFrame({"Topic": [-1, 0, 1], "Name": ["-1_noise", "0_biped_gait", "1_tactile_hand"]})
            mod.plot_umap_density_and_clusters(coords, tinfo, "Test2D", tmp_p / "fig9.png")
            self.assertTrue((tmp_p / "fig9.png").exists())


if __name__ == "__main__":
    unittest.main()
