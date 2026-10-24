# Active Operational Roadmap: From Scientific Grounding to Patent Valuation

This document defines the streamlined, sequential execution plan for the **Humanoid Robotics & Bipedal Systems (Electrolux Mandate)** pipeline. It replaces all legacy seed-patent heuristics with the authoritative **OpenAlex $\to$ KeyBERT $\to$ 3 Pillars $\to$ CPC Bridging $\to$ PATSTAT** workflow.

---

```mermaid
flowchart TD
    subgraph P1["Phase 1: Academic Literature Harvesting"]
        A1["OpenAlex REST API<br/>(Polite Pool & Quota Check)"] --> A2["500 Papers Harvested<br/>(Core Synonyms + Review Hubs)"]
    end

    subgraph P2["Phase 2: Native Vocabulary Pooling & Dense Semantic Sieving"]
        B1["OpenAlex Native Concepts & Keywords<br/>(Zero Count Representations: Unique Set)"] --> B2["L2 Unit Embeddings<br/>(all-MiniLM-L6-v2)"]
        B2 --> B3["Contrastive Semantic Sieve<br/>(Pos Sector Probe vs Neg Boundary Probe)"]
        B3 --> B4["Sieved Keyword Subset<br/>(Interactive Probing)"]
    end

    subgraph P3["Phase 3: Unsupervised Taxonomy Discovery"]
        C1["Emergent Technological Clusters<br/>(Hierarchical Cosine Dendrogram / Louvain Modularity)"]
        C2{"Exit Gate Check<br/>• Vocabulary Saturation<br/>• 10-15 terms / emergent pillar<br/>• Negative Boundary Sieve"}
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

### 1.2. Corpus Size & Calibrated Querying Strategy
* **Target Sample Size:** **350–500 papers** harvested using the calibrated morphological + dynamic gait query (`humanoid robot bipedal locomotion`) with `type="article|review"` (capturing top-tier IEEE ICRA, IROS, Humanoids, RSS conference proceedings alongside reviews).
* **Bias Purging Milestone:** Successfully eliminates the *Social Psychology* (Pepper/Nao) and *Medical Knee Surgery* attractor biases, concentrating $>70\%$ of literature into 4 authentic mechatronic modes:
  1. `Robotic Locomotion and Control` (~134 papers)
  2. `Prosthetics & Rehabilitation Robotics` (~44 papers)
  3. `Reinforcement Learning in Robotics` (~34 papers)
  4. `Robot Manipulation and Learning` (~21 papers)
  5. `Soft Robotics and Compliant Actuation` (~16 papers)
* **Team Lakehouse Storage:** Data is formatted into columnar Snappy Parquet (`openalex_humanoid_corpus.parquet`) and versioned on Hugging Face Hub under `data/train.parquet` (see [06_data_driven_taxonomy_discovery_and_huggingface_lakehouse.md](file:///Users/matteoaldovardi/Desktop/patent-analysis-humanoid-robotics/knowledge_lake_matteo_aldovardi/06_data_driven_taxonomy_discovery_and_huggingface_lakehouse.md)).
* **Daily Quota Safety:**
  - OpenAlex provides **100,000 free requests per day** in the Polite Pool (`config.email = "..."`).
  - Harvesting 500 papers via `per_page=50` or `100` consumes only **$\approx 5\text{--}10$ API calls** ($< 0.01\%$ of daily quota).

---

## Phase 2: Native Vocabulary Pooling & Dense Semantic Sieving

### 2.1. Extracting Clean Native Ontology (Zero Frequency Counting)
Rather than relying on naive token-window slicing (KeyBERT) or frequency counts, we harvest the pure **set of unique candidate terms** directly from OpenAlex:
1. **`keywords`**: Peer-reviewed, machine-learning tagged engineering phrases.
2. **`concepts`**: Standardized knowledge graph entities (filtering `level >= 1` and relevance score $\ge 0.35$).

### 2.2. Contrastive Dense Semantic Sieving
All candidate terms are embedded into unit-normalized vectors $\mathbf{e}_i \in \mathbb{R}^D$ using `sentence-transformers/all-MiniLM-L6-v2`. We apply a dual-pole semantic filter:
1. **Positive Sector Probe ($\mathbf{q}_{\text{pos}}$):** High-level natural description of humanoid robotics, bipedal mechanics, articulated limbs, dynamic balance, and dexterous domestic manipulation.
2. **Negative Boundary Probe ($\mathbf{q}_{\text{neg}}$):** Technologies to explicitly penalize and exclude (stationary welding manipulators, wheeled AGVs, drones, vacuum cleaners, medical surgery).

The **Contrastive Net Score** is:
$$\text{NetScore}(t_i) = (\mathbf{e}_i \cdot \mathbf{q}_{\text{pos}}) - \lambda \cdot (\mathbf{e}_i \cdot \mathbf{q}_{\text{neg}})$$
where $\lambda \approx 0.70$ eliminates false positives.

### 2.3. Interactive Semantic Probing
The sieved vocabulary can be queried via dense cosine search using natural language engineering questions (e.g., balance mechanics, actuator types, tactile sensors) to inspect specific technological sub-facets.

---

## Phase 3: Unsupervised Taxonomy Discovery & Exit Gate Check

### 3.1. Emergent Technological Architecture (No Pre-Imposed Pillars)
To describe the sector objectively without subjective bias:
* Run **Hierarchical Agglomerative Clustering (Cosine Linkage)** or **Co-occurrence Network Modularity (Louvain Community Detection)** on the sieved keyword vectors.
* Plot the **Technology Dendrogram** to inspect the natural modular branching of the domain (actuation, locomotion, perception, interaction).
* Calculate cluster centroids $\tilde{\mathbf{c}}_k$ to extract defining core archetype terms for each emergent pillar.

### 3.2. Exit Gate Check (When to Pass to CPC Codes)
Before proceeding to patent classification, verify that the following **three quantitative criteria** are satisfied:
1. **Vocabulary Saturation:** Ingesting additional papers yields virtually no new functional mechanical or control concepts.
2. **Pillar Completeness:** Each emergent technological pillar contains **$10\text{--}15$ high-precision technical terms** validated by domain literature.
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
