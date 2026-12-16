# Entity Harmonization & `groups_map.yaml` — Methodological Note

- **Companion File:** [`groups_map.yaml`](groups_map.yaml)
- **Pipeline Stage:** Step 2 (`Run 01` $\to$ `Run 04`) & Step 3 (Firm-Level Valuation)
- **Empirical Source:** `step2_competitive_landscape/outputs/run_01_harmonization/prod/top_200_assignees_for_groups_review.csv` (`PROD` run on the frozen `3,801`-family Step 0 cohort; `1,909` raw distinct `psn_name` values).
- **Date:** `2026-11-30`

---

## 1. Greenfield Principle & Harmonization Pipeline

Following the course methodology (`T11`, `T30`, `T40`), [`groups_map.yaml`](groups_map.yaml) started empty (`groups: {}`) and was populated **strictly from empirically observed assignees** in Step 2 Run 01—never from speculative industry lists.

Applicant consolidation in `src/step2/competitive_metrics.py` (`prepare_applicants`) runs in three sequential stages:

1. **Legal-Suffix Normalization (`cleanco`):** Strips corporate designators (`LTD`, `INC`, `CO`, `GMBH`, `S.A.S.`, `KK`, etc.) and normalizes punctuation/casing.
2. **Parent–Subsidiary & Cross-Script Consolidation (`groups_map.yaml`):** Applies case-insensitive regex rules (`apply_groups_regex`) to merge confirmed M&A subsidiaries, regional R&D arms, and Chinese/English script aliases under one canonical corporate parent.
3. **Modal Country & Institutional Type Resolution:** Assigns the modal non-empty country code and resolves `psn_sector` priority (`firm` > `university` > `government / non-profit` > `hospital` > `individual` > `unknown`), exporting every multi-variant merge to `merged_subsidiary_variants_audit.csv` for false-positive verification.

---

## 2. Key Empirical Findings Driving the 20 Rules

| Canonical Parent (`groups_map.yaml`) | Observed Top-100 Variant(s) & Families | Consolidation Rationale |
| :--- | :--- | :--- |
| **`SOFTBANK / ALDEBARAN`** | `ALDEBARAN ROBOTICS` (34, FR), `SOFTBANK ROBOTICS EUROPE` (29, FR), `软银机器人欧洲公司` (16, CN-script), `SOFTBANK GROUP` (15, JP) | **Largest split detected (~94 combined families):** merges SoftBank's 2012 acquisition of Aldebaran (NAO/Pepper) and its Chinese-character transliteration (`软银机器人欧洲公司` = SoftBank Robotics Europe). |
| **`UBTECH ROBOTICS`** | `UBTECH ROBOTICS` (114, CN) | Captures English + Chinese-script (`优必选`) filings for the #1 corporate patentee in the cohort. |
| **`FOURIER INTELLIGENCE`** | `SHANGHAI FOURIER INTELLIGENT TECHNOLOGY` (91) | Standardizes corporate legal name and English brand (`FOURIER INTELLIGEN*`). |
| **`LIMX DYNAMICS (ZHUJI POWER)`** | `SHENZHEN ZHUJI POWER TECHNOLOGY` (58) | Maps registered Chinese corporate entity (`Zhuji Power`) to its international brand (`LimX Dynamics`). |
| **`AGIBOT (ZHIYUAN ROBOTICS)`** | `SHANGHAI ZHIYUAN XINCHUANG TECHNOLOGY` (8) | Maps registered Chinese corporate entity (`Zhiyuan Xinchuang`) to its international brand (`Agibot`). |
| **Wave 1–2 Industrial Incumbents** | `HONDA` (75), `TOYOTA` (34), `SAMSUNG` (34), `KAWADA` (23), `KAWASAKI HEAVY` (18), `SONY` (17), `DISNEY` (15), `GM` (12), `HITACHI` (8), `YASKAWA` (7) | Consolidates regional R&D subsidiaries (e.g., `HONDA MOTOR` + `HONDA R&D`, `KAWADA KOGYO` + `KAWADA INDUSTRIES`, `GM GLOBAL TECHNOLOGY` + `GENERAL MOTORS`). |
| **Wave 3 Humanoid Entrants** | `FIGURE AI` (51), `LEJU ROBOTICS` (12), `XIAOMI ROBOTICS` (9), `XPENG ROBOTICS` (9), `APPTRONIK` (7) | Consolidates corporate variants for verified 2020–2025 humanoid robotics firms observed in the Top 100. |

---

## 3. Intentional Exclusions & PATSTAT Caveats

- **Universities & PROs Not Broadly Merged:** Academic institutions (`Tsinghua`, `HIT`, `BIT`, `Zhejiang Univ.`, `CAS`, `NASA`, `AIST`, `KAIST`, `KIST`) are left to `cleanco` normalization rather than broad regexes to prevent accidental over-merging of distinct autonomous institutes.
- **No Speculative Entries:** High-profile robotics brands absent from the empirical Top 100 (e.g., `Tesla`, `Boston Dynamics`, `Unitree`) were intentionally omitted so the dictionary reflects only verified cohort evidence.
- **PATSTAT `psn_sector = UNKNOWN` Lag for 2023–2025 Startups:** Several major recent entrants (`FIGURE AI`, `SHENZHEN ZHUJI POWER`, `SHANGHAI ZHIYUAN XINCHUANG`, `BEIJING XIAOMI ROBOT`, `SONGYAN POWER`, `SHENZHEN ZHONGQING`) still carry `psn_sector = UNKNOWN` in PATSTAT because their first filings occurred in `2022–2025`. Concentration metrics in Step 2 Run 02 are computed on the complete `2000–2022` window, and this classification lag should be explicitly noted when discussing Wave-3 startups in the report.

---

## 4. Verification Protocol

After updating `groups_map.yaml`, re-run `make step2-run01 ENV=PROD` and inspect `step2_competitive_landscape/outputs/run_01_harmonization/prod/merged_subsidiary_variants_audit.csv` to verify **zero false-positive merges** before launching `step2-run02` through `step2-run04`.
