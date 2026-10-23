# Active Operational Roadmap: From Scientific Grounding to Patent Valuation

This document defines the streamlined, sequential execution plan for the **Humanoid Robotics & Bipedal Systems (Electrolux Mandate)** pipeline. It replaces all legacy seed-patent heuristics with the authoritative **OpenAlex $\to$ KeyBERT $\to$ 3 Pillars $\to$ CPC Bridging $\to$ PATSTAT** workflow.

---

```mermaid
flowchart TD
    subgraph P1["Phase 1: Academic Literature Harvesting"]
        A1["OpenAlex REST API<br/>(Polite Pool: config.email)"] --> A2["Review Hubs (50-100)<br/>+ High FWCI ≥ 1.5 (150-250)"]
    end

    subgraph P2["Phase 2: Text De-Indexing & NLP Extraction"]
        B1["Abstract Reconstitution<br/>(inverted_index → string)"] --> B2["KeyBERT with MMR (λ=0.65)<br/>(allenai/specter)"]
        B2 --> B3["BERTopic Clustering<br/>(UMAP + c-TF-IDF)"]
    end

    subgraph P3["Phase 3: Domain Structuring & Exit Gate"]
        C1["3 Project Search Pillars<br/>• Pillar A: Locomotion & Balance<br/>• Pillar B: Actuation & Kinematics<br/>• Pillar C: Perception & Manipulation"]
        C2{"Exit Gate Check<br/>• Vocabulary Saturation<br/>• 10-15 terms / pillar<br/>• Negative Boundary Sieve"}
        C1 --> C2
    end

    subgraph P4["Phase 4: Patent Classification & Retrieval"]
        D1["CPC Mapping<br/>(B62D 57/032, B25J 9/00, B25J 17/00)"]
        D2["EPO PATSTAT / TIP Pipeline<br/>(Unified CQL Boolean Strings)"]
        D1 --> D2
    end

    subgraph P5["Phase 5: Econometric Valuation & Strategy"]
        E1["Present Score (X-Axis)<br/>(Normalized Citations, Grant Ratio)"]
        E2["Future Score (Y-Axis)<br/>(Semantic Novelty, PageRank)"]
        E3["2D Strategic Magic Quadrant<br/>(Leaders, Visionaries, Niche, Challengers)"]
        E1 & E2 --> E3
    end

    P1 --> P2 --> P3 --> P4 --> P5
```

---

## Phase 1: Academic Literature Harvesting (OpenAlex)

### 1.1. Methodological Rationale (Science-to-Patent Lag)
* **Science-to-Patent Horizon:** Scientific research (IEEE ICRA, IROS, Humanoids, Science Robotics) precedes patent filings by $18\text{--}36$ months. Basic kinematics, balance control models, and dynamic actuator tests appear in literature long before commercial entities formalize them into patent claims.
* **Circumventing Legalese:** Patent attorneys draft claims using defensive, obfuscated language (e.g. claiming a *"plurality of selectively articulable load-bearing members"* rather than a *"bipedal robotic leg with series elastic actuators"*). Harvesting academic literature provides the unconstrained, mathematically rigorous domain vocabulary.

### 1.2. Corpus Size & Daily Budget Safety
* **Optimal Sample Size:** **$200\text{--}500$ papers** total is the optimal sweet spot. Beyond $300\text{--}500$ top-tier robotics papers, technical vocabulary hits **lexical saturation** (diminishing returns).
* **Two-Phase Harvesting Strategy:**
  1. **Step 1A (Semantic Hubs — $50\text{--}100$ papers):** Ingest recent review and survey papers (`type: "review"` or search queries with `survey`, `overview`, `state-of-the-art`). A single survey synthesizes balance control, actuation, and kinematics into a dense conceptual summary.
  2. **Step 1B (Frontier Empirical Research — $150\text{--}250$ papers):** Harvest top-cited recent papers ($2020\text{--}2026$) from core venues (ICRA, IROS, Humanoids, RSS).
* **Daily Quota Safety:**
  - OpenAlex provides **100,000 free requests per day** in the Polite Pool (`config.email = "..."`).
  - Using `pyalex` with `per_page=50`, harvesting 500 papers requires only **$10$ API calls**. Even broad exploratory queries require $< 100$ calls ($< 0.1\%$ of daily quota).

### 1.3. Quality Sieves (Eliminating Substandard Noise)
OpenAlex provides pre-calculated bibliometric quality proxies:
1. **Field-Weighted Citation Impact ($FWCI \ge 1.5$):** Retain works that received $\ge 50\%$ more citations than their global peer cohort (same publication year, document type, and subfield).
2. **Top Percentile (`is_in_top_10_percent == True`):** Retain works in the 90th percentile of scientific impact.
3. **Retraction Flag (`is_retracted == False`):** Strict filter against retracted or flawed publications.

---

## Phase 2: Text De-Indexing & NLP Keyphrase Extraction

### 2.1. Abstract Reconstitution
OpenAlex stores abstracts as an inverted index (`abstract_inverted_index`) to respect publisher copyright. Invert the index into continuous natural language text strings prior to tokenization so transformer models preserve positional encodings and syntax.

### 2.2. KeyBERT with Maximal Marginal Relevance (MMR)
Rather than using fragile manual stop-word regexes or token-counting heuristics:
* **Dense Semantic Matching:** KeyBERT embeds candidate phrases and the document using a domain Sentence Transformer (`allenai/specter` or `sentence-transformers/all-MiniLM-L6-v2`) and ranks them by cosine similarity:
  $$\text{sim}(\vec{d}, \vec{w}_i) = \frac{\vec{d} \cdot \vec{w}_i}{\|\vec{d}\|_2 \|\vec{w}_i\|_2}$$
* **MMR Diversity Filter ($\lambda \approx 0.65$):** MMR mathematically eliminates repetitive sub-phrases and near-synonyms (e.g. preventing both `bipedal robot` and `bipedal walking robot` from cluttering the dictionary):
  $$\text{MMR} = \arg\max_{w_i \in C \setminus S} \left[ \lambda \cdot \text{sim}(\vec{w}_i, \vec{d}) - (1 - \lambda) \max_{s_j \in S} \text{sim}(\vec{w}_i, \vec{s}_j) \right]$$

### 2.3. Corpus-Level Clustering (BERTopic)
Fit a lightweight **BERTopic** model (Sentence Transformers $\to$ UMAP $\to$ HDBSCAN $\to$ $c\text{-TF-IDF}$) across the corpus to discover macro-level technological clusters and validate the natural boundaries of the field.

---

## Phase 3: Domain Structuring & Exit Gate Check

### 3.1. Structure Extracted Terms into 3 Analytical Search Pillars
Map the extracted academic terms into the project's strategic search pillars:

| Search Pillar | Target Domain | Candidate Validated Terms (Ground Truth) |
| :--- | :--- | :--- |
| **Pillar A: Locomotion & Balance** | Dynamic gaits, balance stabilization, ZMP, Capture Point | `bipedal locomotion`, `zero moment point (ZMP)`, `capture point`, `linear inverted pendulum`, `divergent component of motion`, `contact force distribution` |
| **Pillar B: Actuation & Kinematics** | Mechanical joints, high-torque actuators, gearboxes | `series elastic actuator (SEA)`, `quasi-direct drive (QDD)`, `harmonic drive`, `strain wave gearing`, `orthogonal joint structure`, `torque density` |
| **Pillar C: Perception & Manipulation** | Whole-body coordination, tactile sensing, vision | `whole-body control (WBC)`, `model predictive control (MPC)`, `visuomotor policy`, `tactile sensing array`, `end-effector compliance`, `haptic feedback` |

### 3.2. Exit Gate Check (When to Pass to CPC Codes)
Before proceeding to patent classification, verify that the following **three quantitative criteria** are satisfied:
1. **Vocabulary Saturation:** Ingesting an additional batch of 50 papers yields virtually no new functional mechanical or control concepts.
2. **Pillar Completeness:** Each of the 3 pillars contains **$10\text{--}15$ high-precision technical terms** validated by domain literature.
3. **Negative Boundary Demarcation:** The extracted terminology clearly separates humanoid bipedal systems from stationary industrial manipulators (e.g., automotive welding arms), surgical robots, and wheeled AGVs.

---

## Phase 4: CPC Classification Mining & PATSTAT Extraction

### 4.1. CPC Classification Mapping
Combine the validated pillar vocabulary with official European Patent Office / USPTO Cooperative Patent Classification (CPC) codes:
* `B62D 57/032`: Walking machines with bipedal legs (dynamic gait & balance).
* `B25J 9/00` & `B25J 9/0006`: Program-controlled manipulators & human-morphology robots.
* `B25J 17/00`: Articulated robotic joints and wrist assemblies.
* `B25J 13/08`: Sensory controls and tactile sensor matrices.
* `G05D 1/02`: Autonomous path control and whole-body navigation.
* `A61H 3/00`: Wearable exoskeleton systems for gait rehabilitation.

### 4.2. Formulating Unified CQL Query Strings
Construct high-precision Common Query Language (CQL) strings for execution in EPO PATSTAT on TIP:

```text
(
    (
        ta="bipedal locomotion" OR ta="zero moment point" OR ta="capture point" OR
        ta="linear inverted pendulum" OR ta="series elastic actuator" OR 
        ta="quasi-direct drive" OR ta="whole-body control"
    )
    AND 
    (
        cpc="B62D57/032" OR cpc="B25J9/00" OR cpc="B25J17/00" OR 
        cpc="B25J13/08" OR cpc="B25J15/00"
    )
)
```

---

## Phase 5: Econometric Landscaping & Valuation (Electrolux Mandate)

Once the expanded PATSTAT patent dataset is extracted:

1. **DOCDB Family Deduplication & Time Anchor:**
   - Group multi-jurisdiction filings into unique `docdb_family_id` units.
   - Anchor temporal analysis to `earliest_filing_year` (priority date).
   - Flag the most recent 3 years (`is_truncated = True`) to account for the mandatory 18-month patent office publication lag.
2. **Classical Econometric Indicators:**
   - **Market Concentration (HHI):**
     $$HHI = \sum_{i=1}^K s_i^2 \quad \text{where } s_i \text{ is the share of firm } i \text{ in total DOCDB families.}$$
   - **Technological Generality (Trajtenberg, Henderson, & Jaffe):**
     $$\text{Generality}_i = 1 - \sum_{j=1}^J s_{ij}^2 \quad \text{across forward-cited CPC classes } j.$$
3. **The 2D Strategic Magic Quadrant:**
   - **Present Score ($X$-Axis):** Combines portfolio volume, normalized forward citations (Hall, Jaffe, Trajtenberg), grant ratio, and geographic family scope.
   - **Future Score ($Y$-Axis):** Computed via **Semantic Novelty** (using `allenai/specter` or `PatentSBERTa` embeddings to calculate distance from prior art), citation graph centrality (PageRank), and technological generality.
   - **Strategic Quadrants:** Classify market players into **Leaders** (e.g., Boston Dynamics, Honda), **Visionaries** (prime M&A targets), **Niche Players** (component specialists), and **Challengers** (high-volume fast followers).
