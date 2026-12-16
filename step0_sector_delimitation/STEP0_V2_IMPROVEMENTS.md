# Step 0 (Version 2) — High-Impact Improvement Roadmap

> **Scope:** Structural, high-leverage improvements for **Step 0 (`Domain Delimitation`)** on `matteo_branch_Version2`, ordered by impact — **big architectural chunks first**, minor CPC tweaks last.  
> **Frozen Benchmark (`matteo_branch` V1):** `3,801` families (`v12_only`), `91.0%` broad precision `[83.8%, 95.2%]`, `28.0%` strict precision `[20.1%, 37.5%]`, `8/10` strict / `11/15` broad seed recall, Run 03 semantic residual rejected (`56.7%` broad, `3.3%` strict).

---

## Executive Priority Matrix

| Priority | Big Chunk | Root Problem in V1 | Expected Impact on V2 | Effort |
| :---: | :--- | :--- | :--- | :---: |
| **P0** | **1. Fix SQL Family-Level Intersection & Text/Publication Bugs** | Same-`appln_id` class+keyword join drops multilingual families; `func.max()` picks CJK over English; `func.min()` scrambles publn IDs | Immediate recall recovery + clean English text for labelling & embeddings (zero precision cost) | Low |
| **P0** | **2. Redesign Run 03 Semantic Residual (Contrastive + Precision-Gated)** | Single-sided cosine to `core` focals conflates quadrupeds/arms/crawlers (`56.7%` broad, `3.3%` strict $\to$ rejected) | Unlocks a genuinely high-precision ($\ge 80\%$) semantic residual that passes Gate 0 | Medium |
| **P1** | **3. Close Frontier Player & Recall Blind Spots (Query + Citation Snowball)** | `0` Tesla, `0` Agility Robotics, `3` Boston Dynamics, `3` Unitree, `4/15` missed seeds | Fixes the single biggest credibility risk in the Executive Report | Medium |
| **P1** | **4. Tighten Strict Precision (`28% -> 45%+`) via Lexical Hygiene** | `63%` borderline + `9%` noise; unanchored substrings (`anthropomorphic`, `two-leg`) & abstract-only background mentions | Sharper humanoid signal cascading into cleaner BERTopic, competitors, and valuation | Medium |
| **P1** | **5. Multilingual / CJK Coverage Audit** | `>53%` of filings are CN/JP; English-only keywords & `appln_abstract_lg == 'en'` filter drop CJK-only recent filings (`2023–2025`) | Recovers recent Chinese/Japanese humanoid surge (Unitree, AgiBot, LimX, Xiaomi) | Medium |
| **P2** | **6. Validation Rigor & Promotion Gate** | Solo labelling (`Cohen's` $\kappa = \text{N/A}$); uniform sampling gave only `9` hard negatives | Bulletproof methodology for grading rubric + formal V2-vs-V1 promotion rule | Low |
| **P3** | **7. Data-Driven CPC Taxonomy Refinement (Secondary)** | Only `B25J` + `B62D57/032` tested; `~3,964` keyword-only families sit outside those two classes | Incremental recall gain after P0–P1 are solved | Low |

---

## Chunk 1 (`P0`): Fix Structural PATSTAT SQL Bugs

Three concrete bugs in `src/step0/patstat_queries.py` currently distort both recall and downstream NLP:

1. **Application-Level vs. Family-Level Intersection (`class_keyword_family_query`):**
   - **Bug:** V1 joins `TLS201_APPLN` to `TLS224`/`TLS209` and `TLS202`/`TLS203` on the **same `appln_id`**. In PATSTAT, a DOCDB family often has its `IPC`/`CPC` on the CN/JP priority filing while the English abstract lives on the US/EP/WO family member (or vice versa). Requiring both conditions on one `appln_id` silently drops valid multilingual families.
   - **Fix:** Intersect at the **`docdb_family_id` level**:
     $$\mathcal{F}_{\text{class}} \cap \mathcal{F}_{\text{keyword}}$$
     (i.e. families where *any* member has the class prefix AND *any* member has the keyword).

2. **`func.max()` CJK Text Corruption (`fetch_family_texts_for_ids` & `fetch_candidate_pool_outside_v12`):**
   - **Bug:** `func.max(appln_title)` and `func.max(appln_abstract)` sort lexicographically by Unicode codepoint. Because CJK characters (`U+4E00–U+9FFF`) sort **above** ASCII Latin letters, `func.max()` systematically chooses Japanese/Chinese text over English whenever both exist in a family. This directly caused a `core` Japanese patent (`docdb_family_id=71902395`) to collapse to `0.418` cosine similarity under English `sbert-adapt-ub`. In `fetch_candidate_pool_outside_v12`, `appln_title` also lacks an `appln_title_lg == 'en'` filter.
   - **Fix:** Select English text deterministically per family (`appln_title_lg == 'en'` / `appln_abstract_lg == 'en'` prioritized via `CASE` or `ROW_NUMBER()`, preferring the longest non-empty English abstract; fall back to non-English only if no English member exists).

3. **Scrambled Representative Publication IDs (`fetch_family_texts_for_ids`):**
   - **Bug:** `func.min(publn_auth)`, `func.min(publn_nr)`, and `func.min(publn_kind)` are aggregated independently across all publications in a family, combining fields from *different* documents into non-existent patent numbers.
   - **Fix:** Pick a single coherent `TLS211_PAT_PUBLN` row per family using a deterministic office priority (`EP > US > WO > CN > JP > KR`) and earliest valid `publn_date`.

---

## Chunk 2 (`P0`): Redesign Run 03 Semantic Residual Pipeline

In V1, Run 03 was rejected (`56.7%` broad, `3.3%` strict precision) because single-sided cosine similarity to `core` focals cannot separate humanoid robots from quadrupeds, hexapods, rail crawlers, and serial arms in dense patent embedding space.

### Four Structural Upgrades for Run 03 V2:

1. **Use All `130` Existing Labels (`100` Gold + `30` Residual) for Contrastive / Supervised Scoring:**
   - V1 threw away the `no` examples when scoring candidates. We already have **`29` `core`, `79` `borderline`, and `22` hard `no` negatives** (including the exact quadruped/crawler/arm failure modes from V1).
   - Replace single-sided top-$k$ cosine with a **contrastive margin** or calibrated linear classifier on $L_2$-normalized embeddings:
     $$s_{\text{contrastive}}(x) = \max_{f \in \mathcal{F}^+} \cos(\mathbf{e}_x, \mathbf{e}_f) - \lambda \max_{n \in \mathcal{F}^-} \cos(\mathbf{e}_x, \mathbf{e}_n)$$
   - Benchmark `Contrastive Margin` vs. `LogisticRegression` / `LinearSVC` (5-fold CV on all 130 labels) using **PR-AUC** and **Precision@K**, not just ROC-AUC.

2. **Calibrate Threshold $\theta$ for Precision, Not Recall:**
   - V1 set $\theta$ at the 25th quantile of LOO core similarity (`0.8951`) — a recall-driven cutoff that let `1,203` noisy patents through.
   - In V2, choose $\theta$ on the out-of-fold **Precision–Recall curve** targeting $\ge 80\%$ precision (even if it adds only `150–400` clean families instead of `1,203` noisy ones).

3. **Upgrade the Candidate Pool with Citation-Graph Snowballing:**
   - V1's candidate pool (`6,251` families) only scanned `B62D57/032` and `B25J` + rejected keywords. It ignored:
     - **1-hop backward & forward citations** of the `28+` `core` focal families (via `TLS212_CITATION` / `TLS228_DOCDB_FAM_CITN`). Patents citing or cited by core humanoid patents have dramatically higher prior probability of being genuine humanoids than generic `B25J` patents.
     - The `~3,964` families that already match our humanoid keywords **outside** `B25J`/`B62D57/032`.
   - Combine **Citation Snowball $\cup$ Outside-Class Keyword Pool $\cup$ Broad Legged Pool**, then score with the contrastive/supervised model.

4. **Two-Stage Reranking & Expanded Negative Exclusions:**
   - Expand `residual_exclusions` in `config/sector.yaml` to filter V1's documented residual failure modes (`wire crawler`, `rail robot`, `wheeled carriage`, `zoomorphic`, `pet robot`, `cleaning robot`, `inspection robot`) while preserving `keep_override_terms` (`humanoid`, `biped`, `two-legged`).
   - Optionally add a **Stage-2 Cross-Encoder** (or structured rubric check) on the top `~500` residual candidates — far more accurate than bi-encoder cosine similarity because it attends jointly across query definition and patent abstract.

---

## Chunk 3 (`P1`): Close Frontier Player & Seed Recall Blind Spots

V1's biggest substantive weakness is missing or undercounting flagship humanoid players (**Tesla `0`**, **Agility Robotics `0`**, **Boston Dynamics `3`**, **Unitree `3`**, plus **4/15 missed seeds**).

1. **Run a Targeted Root-Cause Diagnostic First (Before Editing Queries):**
   - For Tesla, Agility Robotics, Figure AI, Apptronik, Boston Dynamics, Unitree, Xiaomi, and AgiBot, query PATSTAT by **assignee name + known legal aliases** (e.g., `HANGZHOU YUSHU` for Unitree, `ZHIYUAN` for AgiBot, `SHENZHEN ZHUJI` for LimX, `TESLA INC` / `TESLA MOTORS`) and inspect their actual `B25J`/`B62D`/other filings.
   - Classify every missed patent into its exact cause:
     - *(a) Publication lag (`2024–2025` not yet in PATSTAT)* $\to$ document honestly as an 18-month EPC Art. 93 lag (cannot be fixed in PATSTAT).
     - *(b) Assignee alias mismatch* $\to$ fix `known_player_aliases` in `config/sector.yaml` (and propagate to Step 2 `groups_map.yaml`).
     - *(c) Keyword mismatch* (e.g., `"zero moment point"`, `"zmp"`, `"bipedal locomotion"`, `"dexterous hand"`, `"whole-body control"`) $\to$ fix via targeted compound rules or Run 03 semantic/citation retrieval.
     - *(d) Class mismatch* (filed under `G05D`, `F16H`, `H02K`, `G06N` without `B25J`) $\to$ captured by Chunk 2's outside-class keyword pool + citation snowball.

2. **Test Compound Lexical Rules (`untested_candidates`):**
   - Rather than adding broad single words (`"torso"`, `"gait"`, `"leg joint"`), test **high-precision compounds** (e.g., `("zero moment point" OR "zmp") AND robot`, `("upper body" AND "lower body") AND robot`, `("dexterous hand" OR "five-fingered hand") AND ("anthropomorphic" OR "humanoid" OR "biped")`).

---

## Chunk 4 (`P1`): Lift Strict Precision (`28% -> 45%+`) via Lexical Hygiene

In V1, `63%` of the cohort was `borderline` and `9%` was `no` — which dilutes downstream topic modeling (Step 1), competitor concentration (Step 2), and valuation panels (Step 3).

1. **Per-Keyword & Field Precision Audit on the 100-Family Gold Set:**
   - Break down `core / borderline / no` rates separately by:
     - **Which keyword triggered the match:** specifically audit `"anthropomorphic"` inside `B25J` (known to pull in 6-axis industrial robotic arms and surgical manipulators) and `"two-leg"` (pulls in non-humanoid walking frames/toys).
     - **Where the keyword matched:** **Title match** vs. **Abstract-only match**. Abstract-only hits frequently occur in background sentences (*"unlike humanoid robots, our industrial gripper..."*).
2. **Word-Boundary Hygiene & Surgical Boolean Exclusions:**
   - Replace raw `%substring%` matching where it causes false positives (e.g., short terms like `zmp` or `two-leg`) with clean token/boundary checks.
   - Add conservative negative exclusions for clear non-humanoid noise clusters identified in the V1 gold set (e.g., surgical/endoscopic arms, prosthetic limbs without robot body, toy/plush dolls, quadrupeds without humanoid override).
3. **Separate `Core` vs. `Broad` Tier Tagging in the Frozen Master Table:**
   - Instead of forcing a single binary cut, tag every frozen family in `step0_master_families.csv` with a confidence tier (`tier = core_high_precision | broad_extended`). That lets Steps 1–4 run on the full cohort **and** run robustness checks on the high-precision core subset.

---

## Chunk 5 (`P1`): Multilingual / CJK Coverage Audit

In Step 1 V1, China (`40.1%`) and Japan (`13.4%`) accounted for over half of all applications, and the `2023–2025` inflection surge is heavily driven by Chinese startups.

1. **Measure the CJK-Only Gap in PATSTAT:**
   - Count how many `B25J` / `B62D57/032` families (`2000–2025`, and specifically `2022–2025`) have **no English title and no English abstract** in `TLS202`/`TLS203`.
2. **If Material (`> 5%` of recent filings), Add Verified CJK Lexical Anchors:**
   - Add exact Chinese and Japanese equivalents of the core baseline terms:
     - Chinese: `人形机器人` (humanoid robot), `仿人机器人` (anthropomorphic robot), `双足机器人` (biped robot)
     - Japanese: `人型ロボット` / `ヒューマノイド` (humanoid), `二足歩行ロボット` (biped walking robot)
   - Keep English-only `sbert-adapt-ub` strictly on English texts (or benchmark a multilingual sentence-transformer only on non-English-only families) so we never feed raw CJK into an English-only encoder.

---

## Chunk 6 (`P2`): Validation Rigor & Formal V2 Promotion Gate

1. **Formal Inter-Annotator Agreement (Cohen's $\kappa$):**
   - Have one teammate blindly label `30–40` overlapping families (e.g., `P1` + `P2` from `config/sector.yaml`) and compute **Cohen's $\kappa$** + adjudicate disagreements. This directly closes the `N/A` gap in V1's Gate 0 report.
2. **Stratified Audit Sampling (Instead of Pure Uniform Random):**
   - For V2's audit sample, stratify across strata (`title` vs. `abstract-only`, `anthropomorphic`-only vs. `humanoid`/`biped`, `Boolean` vs. `Semantic Residual`) and report weighted precision with 95% Wilson CIs. This guarantees strong negative class support and pinpoints exactly where noise enters.
3. **Explicit V2 vs. V1 Promotion Rule (Before Re-Running Steps 1–5):**
   - Promote Step 0 V2 to downstream Steps 1–5 **only if** V2 beats frozen V1 (`3,801` families) on the benchmark scorecard:
     - **Broad precision:** $\ge 90\%$ (Wilson lower bound $\ge 83\%$)
     - **Strict (`core`) precision:** strictly higher than V1's `28.0%` (target $\ge 35\text{–}45\%$)
     - **Seed recall:** $\ge 9/10$ strict core and $\ge 13/15$ broad (up from `8/10` and `11/15`)
     - **Frontier player recall:** documented recovery (or verified PATSTAT lag explanation) for Tesla, Agility Robotics, Boston Dynamics, Unitree, and Figure AI
     - **Semantic residual (if merged):** audited broad precision $\ge 75\%$ (Wilson CI transparent)

---

## Chunk 7 (`P3` — Secondary): Data-Driven CPC Taxonomy Refinement

*Only after Chunks 1–4 are complete:*
- Run a single automated **Snowball + Lift** query across **(a)** the `~3,964` keyword-only families outside `B25J`/`B62D57/032` and **(b)** the `core` anchor + pure-play firm filings.
- Rank candidate CPC subgroups by **Anchor Support $P(c \mid \mathcal{A})$**, **Lift $\frac{P(c \mid \mathcal{A})}{P(c \mid \text{PATSTAT})}$**, and **Global Volume**, then audit the top ~30 rows in 10 minutes to decide if any high-lift subgroups (e.g., `B25J15/0009`, `G05B2219/40264`, `G05B2219/40411`) merit inclusion as Tier 1 or Tier 2.

---

## Recommended Execution Order

1. **Diagnostic + Bugfix Sprint (Chunk 1 + Chunk 3 diagnostic):** Fix `patstat_queries.py` (`family-level intersection`, `English-priority text`, `coherent publn`) and run a fast diagnostic script on **(a)** per-keyword precision on the 100 V1 gold labels, **(b)** the `4` missed seeds + missing frontier players, and **(c)** CJK-only missingness.
2. **Query v2.0 Lock (Chunks 3–5):** Update `config/sector.yaml` based on hard diagnostic numbers and run `Run 01 PROD`.
3. **Semantic Residual v2.0 (Chunk 2):** Upgrade `run_03_semantic_search_residual.py` with contrastive/supervised scoring on all `130` labels + citation-graph candidate pool + PR-calibrated threshold $\theta$.
4. **Audit, $\kappa$, & Freeze (Chunk 6):** Run stratified audit + teammate Cohen's $\kappa$, verify the V2 vs. V1 promotion gate, and freeze `step0_master_families.csv` before cascading into Steps 1–5.
