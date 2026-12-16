# Feedback Packet — `STEP1-RUN04-PROD`

- **Date (UTC):** `2026-12-13 11:08 UTC`
- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_04_epab_fulltext_and_bertopic.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.include_patstat_abstracts` | `False` |
| `param.min_cluster_size` | `15` |
| `param.model_name` | `graziasveva93/sbert-adapt-ub` |
| `param.random_state` | `42` |
| `metric.embedding_dim` | `384` |
| `metric.ep_documents_with_claims_cached` | `201` |
| `metric.max_seq_length` | `512` |
| `metric.median_tokens` | `234.0` |
| `metric.min_cluster_size_used` | `15` |
| `metric.n_documents_encoded` | `4025` |
| `metric.n_substantive_topics` | `34` |
| `metric.outlier_topic_minus1_share` | `0.3406` |
| `metric.truncation_share` | `0.003` |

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
| -1 | 1371 | -1_joint_arm_control_structure |
| 0 | 314 | 0_finger_hand_fingers_thumb |
| 1 | 240 | 1_control_joint_motion_according |
| 2 | 207 | 2_leg_joint_wheel_driving |
| 3 | 184 | 3_user_interaction_voice_emotion |
| 4 | 183 | 4_walking_leg_foot_legs |
| 5 | 183 | 5_data_action_motion_model |
| 6 | 136 | 6_control_moment_according_center |
| 7 | 128 | 7_foot_bone_ankle_toe |
| 8 | 96 | 8_image_camera_head_information |
| 9 | 75 | 9_head_eyeball_mouth_eye |
| 10 | 68 | 10_walking_control_leg_walking control |
| 11 | 62 | 11_hydraulic_valve_oil_cylinder |
| 12 | 60 | 12_battery_charging_storage battery_mounting |
| 13 | 59 | 13_delivery_meal_picking_food |
| 14 | 58 | 14_motor_output_speed_shaft |
| 15 | 54 | 15_arm_shoulder_shoulder joint_joint |
| 16 | 50 | 16_hip_hip joint_joint_assembly |
| 17 | 49 | 17_gait_walking_pattern_leg |
| 18 | 41 | 18_motor_gear_screw_speed |

### Topic Maturity Matrix ($R$ vs. $\log_{10} N$)

| topic | cumulative_n_frac | log10_volume | relative_recency_R | recency_ratio_vs_sector | quadrant | Topic | Name | Count |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | 220.0 | 2.3424 | 0.6279 | 0.9631 | 3. Mature Sectors | 0 | 0_finger_hand_fingers_thumb | 314 |
| 4 | 173.0 | 2.238 | 0.5019 | 0.7699 | 3. Mature Sectors | 4 | 4_walking_leg_foot_legs | 183 |
| 2 | 138.0 | 2.1399 | 0.6156 | 0.9443 | 3. Mature Sectors | 2 | 2_leg_joint_wheel_driving | 207 |
| 6 | 109.0 | 2.0374 | 0.6717 | 1.0304 | 1. Current Hot Topics | 6 | 6_control_moment_according_center | 136 |
| 1 | 103.0 | 2.0128 | 0.7294 | 1.1189 | 1. Current Hot Topics | 1 | 1_control_joint_motion_according | 240 |
| 3 | 103.0 | 2.0128 | 0.7463 | 1.1448 | 1. Current Hot Topics | 3 | 3_user_interaction_voice_emotion | 184 |
| 7 | 79.0 | 1.8976 | 0.7105 | 1.0899 | 1. Current Hot Topics | 7 | 7_foot_bone_ankle_toe | 128 |
| 10 | 66.0 | 1.8195 | 0.4447 | 0.6821 | 3. Mature Sectors | 10 | 10_walking_control_leg_walking control | 68 |
| 8 | 47.0 | 1.6721 | 0.7382 | 1.1323 | 1. Current Hot Topics | 8 | 8_image_camera_head_information | 96 |
| 17 | 43.0 | 1.6335 | 0.5774 | 0.8856 | 3. Mature Sectors | 17 | 17_gait_walking_pattern_leg | 49 |
| 9 | 42.0 | 1.6232 | 0.7257 | 1.1131 | 1. Current Hot Topics | 9 | 9_head_eyeball_mouth_eye | 75 |
| 5 | 40.0 | 1.6021 | 0.7098 | 1.0888 | 1. Current Hot Topics | 5 | 5_data_action_motion_model | 183 |
| 12 | 38.0 | 1.5798 | 0.4634 | 0.7108 | 3. Mature Sectors | 12 | 12_battery_charging_storage battery_mounting | 60 |
| 11 | 36.0 | 1.5563 | 0.7645 | 1.1727 | 1. Current Hot Topics | 11 | 11_hydraulic_valve_oil_cylinder | 62 |
| 13 | 35.0 | 1.5441 | 0.7466 | 1.1452 | 1. Current Hot Topics | 13 | 13_delivery_meal_picking_food | 59 |

_Showing first 15 of 34 rows (see CSV for full table)._

## 4. Decision Checklist Before Next Run

- [ ] Review `bertopic_topic_summary.csv`: if generic words still dominate topic labels, append them to `step1.bertopic.sector_stop_words` and re-run with `--from-cache`.
- [ ] Check `outlier_topic_minus1_share`: if > 25%, lower `min_cluster_size` in `config/pipeline_config.yaml` and re-run with `--from-cache`.
- [ ] Sign off Gate 1 in `PROGRESS_BOARD.md` and proceed to Step 2 (`make step2-run01 ENV=PROD`).
