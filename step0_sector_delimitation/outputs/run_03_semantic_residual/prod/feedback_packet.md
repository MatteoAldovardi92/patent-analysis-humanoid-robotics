# Feedback Packet — `STEP0-RUN03-PROD`

- **Date (UTC):** `2026-12-12 20:18 UTC`
- **Environment:** `PROD`
- **Script:** `step0_sector_delimitation/scripts/run_03_semantic_search_residual.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.contrastive_alpha` | `0.5` |
| `param.extra_labeled_csv` | `[]` |
| `param.gold_csv` | `step0_sector_delimitation/outputs/run_02_gold_labels/validation_sample_matteo_v2_texts.csv` |
| `param.model_name` | `graziasveva93/sbert-adapt-ub` |
| `param.query_version` | `v2.0` |
| `param.threshold_core_quantile` | `0.5` |
| `param.top_k_focal` | `3` |
| `metric.boolean_families` | `4482` |
| `metric.calibrated_theta_contrastive` | `0.5071` |
| `metric.candidate_pool_outside_boolean` | `6017` |
| `metric.contrastive_alpha` | `0.5` |
| `metric.gold_core_rows` | `28` |
| `metric.gold_labelled_rows` | `100` |
| `metric.gold_no_rows` | `9` |
| `metric.gold_truncation_share` | `0.01` |
| `metric.hybrid_seed_recall_broad_all` | `14/15` |
| `metric.hybrid_seed_recall_strict_core` | `10/10` |
| `metric.query_version` | `v2.0` |
| `metric.residual_audit_sample_rows` | `30` |
| `metric.sbert_contrastive_ap` | `0.867` |
| `metric.sbert_contrastive_roc_auc` | `0.5031` |
| `metric.sbert_logreg_roc_auc` | `0.5311` |
| `metric.sbert_topk_roc_auc` | `0.6081` |
| `metric.semantic_residual_excluded_families` | `181` |
| `metric.semantic_residual_families` | `439` |
| `metric.semantic_residual_raw_families` | `620` |

## 2. Generated Artifacts

- `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/gold_benchmark.csv`
- `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/semantic_residual_families.csv`
- `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/semantic_residual_excluded.csv`
- `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/hybrid_seed_recall_report.csv`
- `step0_sector_delimitation/outputs/run_03_semantic_residual/prod/semantic_residual_to_label.csv`

## 3. Empirical Tables & Samples for Review

### Gold-Set Benchmark (TF-IDF vs Patent SBERT vs Contrastive)

| Method | ROC_AUC | Avg_Precision |
| :--- | :--- | :--- |
| TF-IDF (max focal) | 0.5311 | 0.9375 |
| TF-IDF (top-3 focal) | 0.5311 | 0.9336 |
| Patent SBERT (max focal) | 0.6032 | 0.9272 |
| Patent SBERT (top-3 focal) | 0.6081 | 0.9257 |
| Patent SBERT + LogReg (CV) | 0.5311 | 0.9297 |
| Patent SBERT Contrastive (top-3, alpha=0.25) | 0.5592 | 0.8972 |
| Patent SBERT Contrastive (top-3, alpha=0.50) | 0.5031 | 0.867 |
| Patent SBERT Contrastive (top-3, alpha=0.75) | 0.4347 | 0.856 |
| Patent SBERT Contrastive (top-3, alpha=1.00) | 0.2625 | 0.8277 |

### Lowest-Scoring Labelled Patents (Contrastive Noise Audit)

| docdb_family_id | label | sbert_contrastive | sbert_topk | sbert_neg_topk | title |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 69578576 | no | 0.2634351849555969 | 0.42997026443481445 | 0.33307015895843506 | Humanoid food delivery robot |
| 77869790 | no | 0.26554015278816223 | 0.5256428122520447 | 0.5202053189277649 | Intelligent multifunctional epidemic prevention robot |
| 94804663 | borderline | 0.37005335092544556 | 0.6968291401863098 | 0.6535515785217285 | Eye device and bionic robot head |
| 97800678 | borderline | 0.37677717208862305 | 0.6247435212135315 | 0.4959327280521393 | Humanoid robot liquid cooling architecture system and cooling method |
| 45347052 | borderline | 0.38027969002723694 | 0.6966364979743958 | 0.6327136158943176 | High dynamic humanoid robot for playing e.g. electronic drum set, in music group, has s... |
| 98184261 | borderline | 0.3822445571422577 | 0.7054963707923889 | 0.6465036273002625 | Emotional robot capable of breathing |
| 95389250 | borderline | 0.39034974575042725 | 0.7156431674957275 | 0.6505868434906006 | Two-rotation parallel connection type anthropomorphic wrist with full low pair and comp... |
| 71178868 | borderline | 0.39340752363204956 | 0.7424904704093933 | 0.6981658935546875 | Underactuated robot finger device based on rope winding |
| 60196288 | borderline | 0.4162404239177704 | 0.7493314743041992 | 0.6661821007728577 | Bionic shoulder joint based on dielectric elastomer actuators |
| 96607581 | borderline | 0.41773363947868347 | 0.7777379155158997 | 0.7200085520744324 | Robot dexterous finger with anthropomorphic self-adaptive capability and dexterous hand |
| 100389329 | no | 0.4181254804134369 | 0.7314649224281311 | 0.6266788840293884 | A NOVEL HYBRID-DRIVEN SEVEN-DEGREE-OF-FREEDOM (7-DOF) ANTHROPOMORPHIC MANIPULATOR |
| 98187826 | borderline | 0.4201127588748932 | 0.7566056847572327 | 0.672985851764679 | Graphene-based tactile sense-grip strength two-in-one sensor and application thereof in... |
| 71895755 | borderline | 0.4212547838687897 | 0.7627427577972412 | 0.6829759478569031 | TACTILE SENSOR APPLIED TO A HUMANOID ROBOTS |
| 57865046 | borderline | 0.42445626854896545 | 0.7989273071289062 | 0.7489420771598816 | Biped-walking dining car pushing robot |
| 91539527 | borderline | 0.4260537922382355 | 0.778409481048584 | 0.704711377620697 | Self-supporting spine of a humanoid robot |

### Top 20 Contrastive Semantic Residual Discoveries (Post-Exclusion Filter)

| docdb_family_id | priority_year | sbert_contrastive | sbert_topk | sbert_neg_topk | title |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 66166897 | 2017 | 0.5381500720977783 | 0.9331369400024414 | 0.7899736762046814 | Device for implementing robot motions using propulsive force |
| 42802519 | 2010 | 0.5379083156585693 | 0.9663323760032654 | 0.8568480610847473 | Modularized multiped walking robot capable of realizing functional shift between hands... |
| 79737129 | 2021 | 0.5372670888900757 | 0.9368965029716492 | 0.7992587685585022 | Mechanical arm operation and whole body coordination stability control method |
| 92668728 | 2024 | 0.536585807800293 | 0.9143732190132141 | 0.7555748820304871 | Tandem robot, inverse kinematics solving method thereof, related medium and equipment |
| 96607783 | 2025 | 0.5363366007804871 | 0.9704787135124207 | 0.8682842254638672 | Rigid-flexible coupled walking robot leg mechanism and walking robot |
| 32314058 | 2002 | 0.5361590385437012 | 0.928723156452179 | 0.7851282954216003 | Robot device, motion control device for robot device and motion control method |
| 41204268 | 2008 | 0.5361570119857788 | 0.963780403137207 | 0.8552468419075012 | WALKING ROBOT |
| 57712128 | 2016 | 0.5360497832298279 | 0.9565951228141785 | 0.8410906791687012 | Intelligent control upright walking robot |
| 87295535 | 2021 | 0.5357954502105713 | 0.8503811955451965 | 0.6291715502738953 | Robot and robot assembly |
| 44188487 | 2009 | 0.5355957746505737 | 0.9168021082878113 | 0.7624126076698303 | Control device for robot |
| 50163415 | 2013 | 0.5354846715927124 | 0.9453141689300537 | 0.8196590542793274 | Six-foot upright walking robot |
| 55541844 | 2014 | 0.53521728515625 | 0.9706366658210754 | 0.8708388209342957 | Walking robot leg structure |
| 85334237 | 2022 | 0.5351623296737671 | 0.9503667950630188 | 0.8304088711738586 | Under-actuated rope truss type walking robot |
| 59331409 | 2017 | 0.5350731611251831 | 0.9639954566955566 | 0.8578445315361023 | Walking robot with gyroscopic stabilizers |
| 53943560 | 2015 | 0.5337008237838745 | 0.9592618346214294 | 0.8511219620704651 | Walking robot |
| 44505720 | 2010 | 0.5336911678314209 | 0.9499382972717285 | 0.8324942588806152 | External force target generating device of legged mobile robot |
| 44188486 | 2009 | 0.5335041284561157 | 0.9282370209693909 | 0.7894658446311951 | Control device for mobile robot |
| 64396101 | 2017 | 0.5334125757217407 | 0.9201439023017883 | 0.77346271276474 | Method of correcting locomotion control command of robot, and related apparatus for same |
| 94948531 | 2024 | 0.5332280397415161 | 0.9660516381263733 | 0.8656471371650696 | Automatically-controlled two-foot walking robot |
| 65397671 | 2018 | 0.533086895942688 | 0.9719880223274231 | 0.8778021931648254 | Multi-mode walking robot |

_Showing first 20 of 439 rows (see CSV for full table)._

### Sample Excluded Non-Humanoid Residual Rows (Top 10)

| docdb_family_id | priority_year | sbert_contrastive | title |
| :--- | :--- | :--- | :--- |
| 74059543 | 2020 | 0.5451433658599854 | Trunk structure and quadruped robot |
| 37053049 | 2005 | 0.5434919595718384 | Quadruped walking robot |
| 67008889 | 2019 | 0.542458176612854 | Quadruped walking robot based on three-axis linkage control structure |
| 94299492 | 2023 | 0.5422080755233765 | Battery compartment applied to robot, robot body and multi-legged robot |
| 34724912 | 2003 | 0.5408235192298889 | QUADRUPED WALKING ROBOT |
| 58876551 | 2016 | 0.5384784936904907 | Four-foot robot walking mechanism comprising linear joints |
| 86819571 | 2023 | 0.5365756750106812 | Battery structure for quadruped robot |
| 75248304 | 2020 | 0.5351852774620056 | Four-foot walking robot and walking mode thereof |
| 52592489 | 2014 | 0.5347630977630615 | ROTARY WALKING METHOD FOR ROBOT |
| 39172381 | 2006 | 0.534203290939331 | MULTI-LEGGED WALKING ROBOT |

_Showing first 10 of 181 rows (see CSV for full table)._

### Hybrid (v2.0 U Semantic Residual) Seed Recall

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
| US8473102B2 | borderline | True | False | 43010835 |
| JP2008229847A | borderline | True | True | 39903231 |
| US12511598B1 | borderline | True | True | 98263358 |
| CN115503013B | borderline | True | True | 84510225 |

## 4. Decision Checklist Before Next Run

- [ ] Confirm Contrastive Patent SBERT outperforms single-sided SBERT and TF-IDF on ROC-AUC / Avg Precision.
- [ ] Manually label `semantic_residual_to_label.csv` (30 families) using `core`/`borderline`/`no`.
- [ ] Run Run 04 (`run_04_residual_audit_and_freeze.py`) to compute the 95% Wilson CI (gate >= 75%) and freeze the Step 0 V2 cohort.
