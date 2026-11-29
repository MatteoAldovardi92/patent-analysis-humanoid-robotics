# Feedback Packet — `STEP1-RUN04-PROD`

- **Date (UTC):** `2026-11-29 15:43 UTC`
- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_04_epab_fulltext_and_bertopic.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.include_patstat_abstracts` | `True` |
| `param.min_cluster_size` | `15` |
| `param.model_name` | `graziasveva93/sbert-adapt-ub` |
| `param.random_state` | `42` |
| `metric.embedding_dim` | `384` |
| `metric.ep_documents_with_claims_cached` | `166` |
| `metric.max_seq_length` | `512` |
| `metric.median_tokens` | `235.0` |
| `metric.min_cluster_size_used` | `15` |
| `metric.n_documents_encoded` | `3767` |
| `metric.n_substantive_topics` | `33` |
| `metric.outlier_topic_minus1_share` | `0.2463` |
| `metric.truncation_share` | `0.0048` |

## 2. Generated Artifacts

- `step1_macro_landscape/outputs/run_04_epab_bertopic/prod/epab_en_corpus.csv`
- `step1_macro_landscape/outputs/run_04_epab_bertopic/prod/bertopic_document_topics.csv`
- `step1_macro_landscape/outputs/run_04_epab_bertopic/prod/bertopic_topic_summary.csv`
- `step1_macro_landscape/outputs/run_04_epab_bertopic/prod/bertopic_annual_topic_shares.csv`
- `step1_macro_landscape/outputs/run_04_epab_bertopic/prod/bertopic_topic_maturity.csv`
- `step1_macro_landscape/outputs/run_04_epab_bertopic/prod/fig_06_bertopic_share_evolution.png`

## 3. Empirical Tables & Samples for Review

### Discovered `BERTopic` Summary (`Topic -1` = HDBSCAN Noise)

| Topic | Count | Name |
| :--- | :--- | :--- |
| -1 | 928 | -1_joint_arm_structure_leg |
| 0 | 1066 | 0_control_data_motion_according |
| 1 | 305 | 1_finger_hand_fingers_palm |
| 2 | 150 | 2_walking_leg_foot_right |
| 3 | 119 | 3_foot_bone_ankle_toe |
| 4 | 108 | 4_motor_shaft_output_joint |
| 5 | 101 | 5_leg_joint_connecting_driving |
| 6 | 71 | 6_head_mouth_eyeball_neck |
| 7 | 68 | 7_arm_shoulder_joint_mechanical arm |
| 8 | 67 | 8_walking_control_leg_walking control |
| 9 | 61 | 9_hydraulic_valve_oil_cylinder |
| 10 | 58 | 10_motor_output_shaft_gear |
| 11 | 55 | 11_control_track_according_target |
| 12 | 55 | 12_hip_hip joint_joint_waist |
| 13 | 48 | 13_delivery_picking_food_meal |
| 14 | 42 | 14_knee_knee joint_joint_thigh |
| 15 | 38 | 15_battery_charging_trunk_mounting |
| 16 | 36 | 16_gait_walking_ankle_step |
| 17 | 34 | 17_gait_floor_walking_model |
| 18 | 31 | 18_wrist_wrist joint_assembly_driving |

### Topic Maturity Matrix ($R$ vs. $\log_{10} N$)

| topic | cumulative_n_frac | log10_volume | relative_recency_R | recency_ratio_vs_sector | quadrant | Topic | Name | Count |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | 481.0 | 2.6821 | 0.746 | 1.0951 | 1. Current Hot Topics | 0 | 0_control_data_motion_according | 1066 |
| 1 | 211.0 | 2.3243 | 0.6322 | 0.9281 | 3. Mature Sectors | 1 | 1_finger_hand_fingers_palm | 305 |
| 2 | 143.0 | 2.1553 | 0.5005 | 0.7347 | 3. Mature Sectors | 2 | 2_walking_leg_foot_right | 150 |
| 3 | 78.0 | 1.8921 | 0.7085 | 1.04 | 1. Current Hot Topics | 3 | 3_foot_bone_ankle_toe | 119 |
| 5 | 64.0 | 1.8062 | 0.6141 | 0.9015 | 3. Mature Sectors | 5 | 5_leg_joint_connecting_driving | 101 |
| 8 | 63.0 | 1.7993 | 0.5114 | 0.7507 | 3. Mature Sectors | 8 | 8_walking_control_leg_walking control | 67 |
| 11 | 42.0 | 1.6232 | 0.7153 | 1.0501 | 1. Current Hot Topics | 11 | 11_control_track_according_target | 55 |
| 6 | 41.0 | 1.6128 | 0.7232 | 1.0617 | 1. Current Hot Topics | 6 | 6_head_mouth_eyeball_neck | 71 |
| 4 | 36.0 | 1.5563 | 0.7186 | 1.0549 | 1. Current Hot Topics | 4 | 4_motor_shaft_output_joint | 108 |
| 9 | 35.0 | 1.5441 | 0.7652 | 1.1233 | 1. Current Hot Topics | 9 | 9_hydraulic_valve_oil_cylinder | 61 |
| 10 | 31.0 | 1.4914 | 0.6886 | 1.0109 | 1. Current Hot Topics | 10 | 10_motor_output_shaft_gear | 58 |
| 16 | 31.0 | 1.4914 | 0.7139 | 1.048 | 1. Current Hot Topics | 16 | 16_gait_walking_ankle_step | 36 |
| 17 | 29.0 | 1.4624 | 0.5532 | 0.8121 | 3. Mature Sectors | 17 | 17_gait_floor_walking_model | 34 |
| 7 | 29.0 | 1.4624 | 0.7721 | 1.1335 | 1. Current Hot Topics | 7 | 7_arm_shoulder_joint_mechanical arm | 68 |
| 13 | 25.0 | 1.3979 | 0.8174 | 1.1999 | 1. Current Hot Topics | 13 | 13_delivery_picking_food_meal | 48 |

_Showing first 15 of 32 rows (see CSV for full table)._

## 4. Decision Checklist Before Next Run

- [ ] Review `bertopic_topic_summary.csv`: if generic words still dominate topic labels, append them to `step1.bertopic.sector_stop_words` and re-run with `--from-cache`.
- [ ] Check `outlier_topic_minus1_share`: if > 25%, lower `min_cluster_size` in `config/pipeline_config.yaml` and re-run with `--from-cache`.
- [ ] Sign off Gate 1 in `PROGRESS_BOARD.md` and proceed to Step 2 (`make step2-run01 ENV=PROD`).
