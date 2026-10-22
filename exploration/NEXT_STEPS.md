# Roadmap & Next Steps: From Seed Patents to Portfolio Valuation

This document outlines the methodical roadmap for completing the patent intelligence pipeline for **Humanoid Robotics & Bipedal Systems (Electrolux Mandate)**.

---

## 1. Immediate Next Step: Sifting the Candidate Keywords (Stage 2 Post-Processing)

In `top100queries.csv`, the semantic ranking successfully elevated core robotics concepts (e.g., `jacobian matrix`, `mass center`, `landing point position`, `wrist joint driving`, `orthogonal joint structure`), but was polluted by boilerplate n-grams and tokenization artifacts.

### The 3 Heuristics to Implement:
1. **Base-Lemma Stop-Word Purge:**
   - *Problem:* Words like `according`, `comprises`, `relates`, `provides`, and `includes` were lemmatized by spaCy to `accord`, `comprise`, `relate`, `provide`, and `include`, bypassing standard inflected stop-word lists.
   - *Fix:* Expand stop-words with the **base lemma forms**:
     `{"accord", "comprise", "relate", "provide", "include", "step", "determine", "belong", "improve", "set", "structure"}`.
2. **Consecutive Duplicate Filter:**
   - *Problem:* Dropping intermediate stop-words collapsed phrases into duplicates (e.g., `"connecting member connected to"` $\to$ `connect connect`; `"clamp to clamp"` $\to$ `clamp clamp`).
   - *Fix:* Discard any candidate n-gram containing consecutive identical tokens ($w_i == w_{i+1}$).
3. **Sub-phrase (Subsumption) Pruning:**
   - *Problem:* Incomplete fragments (e.g., `control humanoid` alongside `control humanoid robot`; `orthogonal joint` alongside `orthogonal joint structure`).
   - *Fix:* Suppress 2-grams that are strict sub-strings of higher-scoring 3-grams unless they appear across significantly more independent patent families.

---

## 2. Nice Classification (WIPO NCL) Taxonomy Mining & Boundary Demarcation

The official WIPO Nice Classification text is placed at [ncl-20210101-en-classification_texts-20210318.xml](file:///Users/matteoaldovardi/Desktop/patent-analysis-humanoid-robotics/exploration/ncl-20210101-en-classification_texts-20210318.xml).

### Key Objectives:
1. **Commercial Lexicon Extraction:**
   - Parse `<Indication>` items across Class 9 (scientific instruments, cyber-physical devices, AI) and Class 10 (medical robotics) to extract standardized commercial product terms (`humanoid robots with artificial intelligence`, `telepresence robots`, `robotic exoskeleton suits`).
2. **Explicit Boundary Demarcation (False Positive Sieve):**
   - Leverage `<IncludesInParticular>` and `<ExcludesInParticular>` in Class 7 (industrial machines) vs. Class 9/10/28 to build a negative lexical filter $\mathcal{E}$ (e.g., distinguishing stationary assembly line arms from bipedal humanoid agents).

---

## 3. Academic Corpus Expansion via OpenAlex API

The current seed sample of $N = 100$ patent abstracts is statistically underpowered for lexical frequency metrics (e.g., TF-IDF distortion) and dense topic modeling.

### Key Objectives:
1. **Bulk Ingestion of Scientific Literature:**
   - Query the OpenAlex API using credentials in `openalexAPI.json` targeting key robotics venues (e.g., IEEE ICRA, IROS, Humanoids, Science Robotics, RSS).
   - Ingest paper abstracts matching concepts: `Humanoid robot`, `Bipedal locomotion`, `Zero Moment Point`, `Whole-body control`.
2. **Dual-Corpus Term Validation:**
   - Use the larger academic corpus as an authoritative reference background to normalize term weights, calibrate IDF scores, and validate candidate keywords against foundational robotics literature.
   - Serve as an expanded data pool for contextual embeddings and BERTopic modeling.

---

## 4. Structure Sieved Vocabulary into Search Pillars

Organize the validated keywords into three distinct technological pillars ready for Boolean query formulation:

| Search Pillar | Target Domain | Candidate Validated Terms |
| :--- | :--- | :--- |
| **Pillar A: Locomotion & Balance** | Dynamic walking, balance control, gait | `bipedal robot`, `humanoid locomotion`, `jacobian matrix`, `mass center`, `landing point position`, `posture information`, `angular velocity` |
| **Pillar B: Actuation & Kinematics** | Motors, gearboxes, joint assemblies | `steering engine`, `orthogonal joint structure`, `wrist joint driving`, `ankle joint`, `robotic leg`, `shank connect rod`, `joint assembly` |
| **Pillar C: Perception & Manipulation** | End-effectors, sensors, vision/haptics | `motion capture`, `robotic torso`, `foot assembly`, `mechanical arm`, `tactile sensing` |

---

## 5. Stage 3 — CPC Classification Mining

Keywords alone miss inventions that use idiosyncratic vocabulary. The European Patent Office / USPTO Cooperative Patent Classification (CPC) codes provide the official technological taxonomy.

### Key Objectives:
1. **Frequency & Ranking:**
   - Parse all CPC subgroup codes (e.g., `B62D 57/032` for bipedal walking; `B25J 9/00` for program-controlled manipulators; `A61H 3/00` for gait-assist exoskeletons) across the 100 seed patents.
   - Identify the top 5–10 most prevalent CPC subclasses and main groups.
2. **CPC Co-occurrence Matrix:**
   - Build a co-occurrence matrix $\mathbf{C} = \mathbf{M}^T \mathbf{M}$ where $M_{ik} \in \{0, 1\}$ indicates whether patent $i$ has CPC code $k$.
   - Identify non-obvious intersections (e.g., robotics `B25J` intersecting with medical walking aids `A61H` or vehicle steering `B62D`).

---

## 6. Stage 4 — Query Expansion & Corpus Retrieval

Combine the sieved lexical/semantic terminology and top CPC classifications into unified CQL (Common Query Language) search strings for EPO OPS / PATSTAT.

### CQL Search Pattern:
```text
(
    (ta="jacobian matrix" OR ta="landing point position" OR ta="bipedal robot" OR ...)
    AND 
    (cpc="B62D57/032" OR cpc="B25J9/*" OR cpc="B25J17/*")
)
```
- Expand retrieval beyond the original 100 patents to the full historical patent corpus.
- Retrieve full bibliographic records: publication number, priority date, family ID, assignees, citations, and abstracts.

---

## 7. Stage 5 — Econometric Landscaping & Valuation (Electrolux Strategic Mandate)

Once the expanded dataset is populated, execute the project's econometric valuation framework:

1. **DOCDB Family Deduplication & Time Anchor:**
   - Aggregate national filings into unique `docdb_family_id` units.
   - Anchor analysis to `earliest_filing_year` (priority date).
   - Flag the most recent 3 years (`is_truncated = True`) to account for the mandatory 18-month patent office publication lag.
2. **Classical Econometric Indicators:**
   - **Market Concentration (HHI):**
     $$HHI = \sum_{i=1}^K s_i^2 \quad \text{where } s_i \text{ is the share of firm } i \text{ in DOCDB families.}$$
   - **Technological Generality (Trajtenberg, Henderson, & Jaffe):**
     $$\text{Generality}_i = 1 - \sum_{j=1}^J s_{ij}^2 \quad \text{across forward-cited CPC classes } j.$$
3. **The 2D Strategic Magic Quadrant:**
   - **Present Score ($X$-Axis):** Combines portfolio volume, forward citation impact (Hall, Jaffe, Trajtenberg), grant ratio, and geographic scope.
   - **Future Score ($Y$-Axis):** Computed via **Semantic Novelty** (using your `PatentSBERTa` embeddings to calculate distance from prior art), citation graph centrality (PageRank), and technological generality.
   - **Classification:** Segregate firms into **Leaders** (e.g., Honda, Boston Dynamics), **Visionaries** (prime M&A targets), **Niche Players** (component suppliers like cycloidal drive makers), and **Challengers**.
