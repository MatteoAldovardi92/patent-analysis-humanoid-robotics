# Feedback Packet — `STEP1-RUN04-PROD`

- **Date (UTC):** `2026-12-13 10:32 UTC`
- **Environment:** `PROD`
- **Script:** `step1_macro_landscape/scripts/run_04_epab_fulltext_and_bertopic.py`

## 1. Parameters & Observed Metrics

| Key | Value |
| :--- | :--- |
| `param.include_patstat_abstracts` | `False` |
| `param.min_cluster_size` | `12` |
| `param.model_name` | `graziasveva93/sbert-adapt-ub` |
| `param.random_state` | `42` |
| `metric.embedding_dim` | `384` |
| `metric.ep_documents_with_claims_cached` | `201` |
| `metric.max_seq_length` | `512` |
| `metric.median_tokens` | `234.0` |
| `metric.min_cluster_size_used` | `12` |
| `metric.n_documents_encoded` | `4025` |
| `metric.n_substantive_topics` | `51` |
| `metric.outlier_topic_minus1_share` | `0.362` |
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
| -1 | 1457 | -1_control_joint_arm_structure |
| 0 | 315 | 0_finger_hand_fingers_thumb |
| 1 | 247 | 1_control_joint_motion_arm |
| 2 | 182 | 2_data_action_model_motion |
| 3 | 170 | 3_walking_leg_foot_legs |
| 4 | 122 | 4_motor_output_shaft_gear |
| 5 | 74 | 5_head_eyeball_mouth_eye |
| 6 | 73 | 6_image_camera_human body_target |
| 7 | 72 | 7_walking_control_leg_walking control |
| 8 | 61 | 8_leg_joint_hip_connecting |
| 9 | 61 | 9_motor_output_rotor_shaft |
| 10 | 60 | 10_arm_shoulder_shoulder joint_mechanical arm |
| 11 | 56 | 11_hip_hip joint_joint_assembly |
| 12 | 53 | 12_gait_walking_pattern_walking pattern |
| 13 | 52 | 13_battery_charging_storage battery_mounting |
| 14 | 47 | 14_hydraulic_valve_oil_cylinder |
| 15 | 45 | 15_delivery_meal_picking_food |
| 16 | 45 | 16_bone_metatarsal_toe_tarsal |
| 17 | 39 | 17_teaching_playing_dance_piano |
| 18 | 38 | 18_gait_model_zmp_position |

### Topic Maturity Matrix ($R$ vs. $\log_{10} N$)

| topic | cumulative_n_frac | log10_volume | relative_recency_R | recency_ratio_vs_sector | quadrant | Topic | Name | Count |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | 220.0 | 2.3424 | 0.6279 | 0.9609 | 3. Mature Sectors | 0 | 0_finger_hand_fingers_thumb | 315 |
| 3 | 161.0 | 2.2068 | 0.4939 | 0.7559 | 3. Mature Sectors | 3 | 3_walking_leg_foot_legs | 170 |
| 1 | 108.0 | 2.0334 | 0.7275 | 1.1133 | 1. Current Hot Topics | 1 | 1_control_joint_motion_arm | 247 |
| 7 | 70.0 | 1.8451 | 0.4484 | 0.6863 | 3. Mature Sectors | 7 | 7_walking_control_leg_walking control | 72 |
| 12 | 47.0 | 1.6721 | 0.555 | 0.8494 | 3. Mature Sectors | 12 | 12_gait_walking_pattern_walking pattern | 53 |
| 4 | 42.0 | 1.6232 | 0.6977 | 1.0678 | 1. Current Hot Topics | 4 | 4_motor_output_shaft_gear | 122 |
| 5 | 41.0 | 1.6128 | 0.7232 | 1.1068 | 1. Current Hot Topics | 5 | 5_head_eyeball_mouth_eye | 74 |
| 2 | 41.0 | 1.6128 | 0.6935 | 1.0614 | 1. Current Hot Topics | 2 | 2_data_action_model_motion | 182 |
| 8 | 40.0 | 1.6021 | 0.6228 | 0.9532 | 3. Mature Sectors | 8 | 8_leg_joint_hip_connecting | 61 |
| 16 | 38.0 | 1.5798 | 0.7323 | 1.1206 | 1. Current Hot Topics | 16 | 16_bone_metatarsal_toe_tarsal | 45 |
| 6 | 37.0 | 1.5682 | 0.7192 | 1.1006 | 1. Current Hot Topics | 6 | 6_image_camera_human body_target | 73 |
| 18 | 34.0 | 1.5315 | 0.6061 | 0.9276 | 3. Mature Sectors | 18 | 18_gait_model_zmp_position | 38 |
| 13 | 32.0 | 1.5051 | 0.4579 | 0.7007 | 3. Mature Sectors | 13 | 13_battery_charging_storage battery_mounting | 52 |
| 9 | 32.0 | 1.5051 | 0.7092 | 1.0854 | 1. Current Hot Topics | 9 | 9_motor_output_rotor_shaft | 61 |
| 20 | 32.0 | 1.5051 | 0.6114 | 0.9357 | 3. Mature Sectors | 20 | 20_zmp_control_track_target | 35 |

_Showing first 15 of 50 rows (see CSV for full table)._

## 4. Decision Checklist Before Next Run

- [ ] Review `bertopic_topic_summary.csv`: if generic words still dominate topic labels, append them to `step1.bertopic.sector_stop_words` and re-run with `--from-cache`.
- [ ] Check `outlier_topic_minus1_share`: if > 25%, lower `min_cluster_size` in `config/pipeline_config.yaml` and re-run with `--from-cache`.
- [ ] Sign off Gate 1 in `PROGRESS_BOARD.md` and proceed to Step 2 (`make step2-run01 ENV=PROD`).
