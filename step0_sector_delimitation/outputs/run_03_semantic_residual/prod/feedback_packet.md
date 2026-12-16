# Feedback Packet — `STEP0-RUN03-PROD`

- **Date (UTC):** `2026-11-26 19:40 UTC`
- **Environment:** `PROD`
- **Script:** `step0_sector_delimitation/scripts/run_03_semantic_search_residual.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.gold_csv` | `step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo.csv` |
| `param.model_name` | `graziasveva93/sbert-adapt-ub` |
| `param.threshold_core_quantile` | `0.25` |
| `param.top_k_focal` | `3` |
| `metric.calibrated_theta` | `0.8951` |
| `metric.candidate_pool_outside_v12` | `6251` |
| `metric.gold_core_rows` | `28` |
| `metric.gold_labelled_rows` | `100` |
| `metric.gold_truncation_share` | `0.01` |
| `metric.hybrid_seed_recall_broad_all` | `15/15` |
| `metric.hybrid_seed_recall_strict_core` | `10/10` |
| `metric.residual_audit_sample_rows` | `30` |
| `metric.sbert_logreg_roc_auc` | `0.5287` |
| `metric.sbert_topk_roc_auc` | `0.602` |
| `metric.semantic_residual_excluded_families` | `520` |
| `metric.semantic_residual_families` | `1203` |
| `metric.semantic_residual_raw_families` | `1723` |
| `metric.v12_families` | `4228` |

## 2. Generated Artifacts

- `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/gold_benchmark.csv`
- `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/semantic_residual_families.csv`
- `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/semantic_residual_excluded.csv`
- `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/hybrid_seed_recall_report.csv`
- `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/semantic_residual_to_label.csv`

## 3. Empirical Tables & Samples for Review

### Gold-Set Benchmark (TF-IDF vs Patent SBERT)

| Method | ROC_AUC | Avg_Precision |
| :--- | :--- | :--- |
| TF-IDF (max focal) | 0.5055 | 0.9325 |
| TF-IDF (top-3 focal) | 0.5201 | 0.9318 |
| Patent SBERT (max focal) | 0.5946 | 0.9267 |
| Patent SBERT (top-3 focal) | 0.602 | 0.928 |
| Patent SBERT + LogReg (CV) | 0.5287 | 0.93 |

### Lowest-Scoring Labelled Patents (Noise Audit)

| docdb_family_id | label | sbert_topk | sbert_max | title |
| :--- | :--- | :--- | :--- | :--- |
| 71902395 | core | 0.4176878035068512 | 0.4318031668663025 | 複数の運動モードを有する再構成可能な二足歩行ロボット |
| 69578576 | no | 0.4326646029949188 | 0.5206528306007385 | Humanoid food delivery robot |
| 77869790 | no | 0.5213586688041687 | 0.5243735909461975 | Intelligent multifunctional epidemic prevention robot |
| 97800678 | borderline | 0.6217237114906311 | 0.7393836975097656 | Humanoid robot liquid cooling architecture system and cooling method |
| 45347052 | borderline | 0.6908765435218811 | 0.6996169686317444 | High dynamic humanoid robot for playing e.g. electronic drum set, in music group, has s... |
| 94804663 | borderline | 0.6968291401863098 | 0.7465109825134277 | Eye device and bionic robot head |
| 98184261 | borderline | 0.6992999911308289 | 0.7152805328369141 | Emotional robot capable of breathing |
| 95389250 | borderline | 0.7156431674957275 | 0.731304407119751 | Two-rotation parallel connection type anthropomorphic wrist with full low pair and comp... |
| 100389329 | no | 0.7226151823997498 | 0.7727439999580383 | A NOVEL HYBRID-DRIVEN SEVEN-DEGREE-OF-FREEDOM (7-DOF) ANTHROPOMORPHIC MANIPULATOR |
| 85441331 | borderline | 0.7273717522621155 | 0.7657615542411804 | Humanoid flexible dexterous hand and finger joints thereof |
| 99451791 | no | 0.7278535962104797 | 0.7406033277511597 | Frameless outer rotor permanent magnet motor integrated on robot joint module |
| 71178868 | borderline | 0.7394707798957825 | 0.7556272745132446 | Underactuated robot finger device based on rope winding |
| 60196288 | borderline | 0.7493314743041992 | 0.7961462736129761 | Bionic shoulder joint based on dielectric elastomer actuators |
| 98187826 | borderline | 0.7542624473571777 | 0.7901545763015747 | Graphene-based tactile sense-grip strength two-in-one sensor and application thereof in... |
| 71895755 | borderline | 0.7627427577972412 | 0.806837260723114 | TACTILE SENSOR APPLIED TO A HUMANOID ROBOTS |

### Top 20 Semantic Residual Discoveries (Post-Exclusion Filter)

| docdb_family_id | priority_year | sbert_topk | sbert_prob | title |
| :--- | :--- | :--- | :--- | :--- |
| 66861039 | 2019 | 0.9725416302680969 | 0.5056296501930823 | Series-parallel robot leg mechanism based on UPR-R structure and walking robot |
| 55541844 | 2014 | 0.9706366658210754 | 0.5554069289549602 | Walking robot leg structure |
| 96607783 | 2025 | 0.9704787135124207 | 0.5154904654190744 | Rigid-flexible coupled walking robot leg mechanism and walking robot |
| 36029365 | 2004 | 0.9699220061302185 | 0.5550584224540106 | ROBOT DEVICE AND ITS WALKING CONTROL METHOD |
| 62725472 | 2017 | 0.9692656993865967 | 0.5158256849869588 | Deformable omni-directional moving robot |
| 65397671 | 2018 | 0.9680764675140381 | 0.5065611983769404 | Multi-mode walking robot |
| 42802519 | 2010 | 0.9663323760032654 | 0.5221578264420421 | Modularized multiped walking robot capable of realizing functional shift between hands... |
| 43223198 | 2009 | 0.9657831192016602 | 0.5052164134367356 | VARIABLE LEG FOR WALKING ROBOT |
| 19105035 | 2001 | 0.965688943862915 | 0.5445700133150457 | HIPJOINT STRUCTURE OF TWO LEG WALKING ROBOT |
| 67614118 | 2018 | 0.9654750823974609 | 0.46932678982691967 | 3 Three-legged walking robot |
| 67614119 | 2018 | 0.9654242396354675 | 0.46894223739912705 | 3 Three-legged walking robot |
| 59110358 | 2016 | 0.9650928378105164 | 0.4998190736297674 | Cam connecting rod combined mechanism driven walking robot |
| 41378381 | 2008 | 0.9650706648826599 | 0.5625612227800909 | Walking robot |
| 18826038 | 2000 | 0.965068519115448 | 0.5508567237733658 | Motion controller and motion control method for legged walking robot, and robot apparatus |
| 80035556 | 2020 | 0.9649173617362976 | 0.4503171747365368 | LEG MODULE OF WALKING ROBOT |
| 96665815 | 2025 | 0.9640345573425293 | 0.5546722411045508 | Double-joint knee-foot type passive walking robot and knee joint locking and unlocking... |
| 59331409 | 2017 | 0.9639954566955566 | 0.5378358346207625 | Walking robot with gyroscopic stabilizers |
| 41204268 | 2008 | 0.963780403137207 | 0.5157289752146275 | WALKING ROBOT |
| 35427775 | 2004 | 0.9629784226417542 | 0.49390500169298573 | Walking robot by using passive changes in joint angles and control method thereof |
| 56153857 | 2016 | 0.9626140594482422 | 0.4768091190277474 | Four-degree-of-freedom series-parallel hybrid robot leg configuration and walking robot |

_Showing first 20 of 1,203 rows (see CSV for full table)._

### Sample Excluded Non-Humanoid Residual Rows (Top 10)

| docdb_family_id | priority_year | sbert_topk | title |
| :--- | :--- | :--- | :--- |
| 58876551 | 2016 | 0.9773916602134705 | Four-foot robot walking mechanism comprising linear joints |
| 82701093 | 2021 | 0.9751431345939636 | 4 quadruped walking robot with multi-joint link structure |
| 54112662 | 2015 | 0.975023090839386 | Linearly-driven walking robot leg configuration and parallel-connected six-legged walki... |
| 75248304 | 2020 | 0.9726656079292297 | Four-foot walking robot and walking mode thereof |
| 87552291 | 2022 | 0.9708262085914612 | Quadrupedal walking robot |
| 34724912 | 2003 | 0.9704919457435608 | QUADRUPED WALKING ROBOT |
| 95671793 | 2025 | 0.9699327349662781 | Four-footed passive walking robot |
| 63433131 | 2018 | 0.9697411060333252 | Walking mechanism for compound four-foot robot and walking control method |
| 67166920 | 2019 | 0.9690684676170349 | Small modular bionic multi-foot walking robot |
| 63775984 | 2018 | 0.9690485000610352 | Four-footed walking robot with flexible waist |

_Showing first 10 of 520 rows (see CSV for full table)._

### Hybrid (v1.2 U Semantic Residual) Seed Recall

| seed | label | in_patstat | found | docdb_family_id |
| :--- | :--- | :--- | :--- | :--- |
| CN114147745A | core | True | True | 80451274 |
| CN112051741B | core | True | True | 73604435 |
| EP2347868B1 | core | True | True | 43859720 |
| US12691960B2 | core | True | True | 89715935 |
| CN116551669B | core | True | True | 87488634 |
| US8924015B2 | core | True | True | 43731335 |
| US7278501B2 | core | True | True | 19065435 |
| EP2017042B1 | core | True | True | 18826038 |
| WO2022247171A1 | core | True | True | 77376052 |
| CN119283031B | core | True | True | 94165314 |
| JP5468974B2 | borderline | True | True | 45040758 |
| US8473102B2 | borderline | True | True | 43010835 |
| JP2008229847A | borderline | True | True | 39903231 |
| US12511598B1 | borderline | True | True | 98263358 |
| CN115503013B | borderline | True | True | 84510225 |

## 4. Decision Checklist Before Next Run

- [ ] Confirm Patent SBERT outperforms TF-IDF on the labelled gold set (ROC-AUC / Avg Precision).
- [ ] Manually label `semantic_residual_to_label.csv` (30 families) using `core`/`borderline`/`no`.
- [ ] Run Run 04 (`run_04_residual_audit_and_freeze.py`) to compute the 95% Wilson CI and freeze the Step 0 cohort.
