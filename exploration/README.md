# Exploration & Prototyping Sandbox

This directory is an experimental workspace on `matteo_branch` for rapid prototyping, NLP model experimentation, and iterative search strategy design for the **Electrolux Humanoid Robotics** project.

---

## 1. Active Operational Workflow: From Academic Grounding to CPC Codes

```mermaid
flowchart LR
    subgraph S0["Stage 0: Academic Corpus & Keyword Discovery"]
        O1["OpenAlex Harvesting<br/>(200-500 papers, Polite Pool)"] --> O2["Abstract Reconstitution<br/>(inverted_index → text)"]
        O2 --> O3["KeyBERT + MMR<br/>(allenai/specter, λ=0.65)"]
        O3 --> O4["3 Project Pillars<br/>(Locomotion, Actuation, Perception)"]
    end

    subgraph Gate["Exit Gate Check"]
        G1["• Vocabulary Saturation<br/>• 10-15 terms / pillar<br/>• Negative Demarcation"]
    end

    subgraph S1["Stage 1: CPC Mining & PATSTAT Extraction"]
        C1["CPC Co-occurrence<br/>(B62D 57/032, B25J 9/00)"] --> C2["Unified CQL Queries<br/>(ta=... AND cpc=...)"]
    end

    S0 --> Gate --> S1
```

### The 5 Operational Milestones:
1. **Academic Literature Grounding (OpenAlex):**  
   Harvest $200\text{--}500$ high-impact papers ($50\text{--}100$ review papers as semantic hubs, $150\text{--}250$ empirical papers with $FWCI \ge 1.5$). Consumes $< 100$ calls out of the $100,000/\text{day}$ Polite Pool budget.
2. **Dense Keyphrase Extraction (KeyBERT + MMR):**  
   Reconstruct abstracts and extract diverse, domain-specific engineering keyphrases ($\lambda = 0.65$) to circumvent patent legal obfuscation.
3. **Pillar Structuring:**  
   Map extracted concepts into Pillar A (Locomotion & Balance), Pillar B (Actuation & Kinematics), and Pillar C (Perception & Manipulation).
4. **Exit Criteria Evaluation:**  
   Confirm vocabulary saturation, complete $10\text{--}15$ terms per pillar, and ensure clean negative demarcation separating humanoid systems from stationary factory arms and wheeled AGVs.
5. **CPC Classification Mining & PATSTAT CQL Execution:**  
   Intersect verified terms with CPC codes (`B62D 57/032`, `B25J 9/00`, `B25J 17/00`, `B25J 13/08`, `G05D 1/02`) for macro-level patent family extraction.

---

## 2. Directory Contents & Notebook Guide

| File | Type | Purpose & Scope |
| :--- | :--- | :--- |
| **[`NEXT_STEPS.md`](file:///Users/matteoaldovardi/Desktop/patent-analysis-humanoid-robotics/exploration/NEXT_STEPS.md)** | Operational Roadmap | Comprehensive step-by-step master checklist tracking our progression from OpenAlex literature to patent valuation. |
| **[`01_openalex_semantic_keyword_discovery.ipynb`](file:///Users/matteoaldovardi/Desktop/patent-analysis-humanoid-robotics/exploration/01_openalex_semantic_keyword_discovery.ipynb)** | Production Exploration Notebook | End-to-end execution of OpenAlex authentication (Polite Pool & quota check), harvesting 500 papers, extracting unconstrained native keywords/concepts, and dense semantic sieving (contrastive positive/negative probes). |
| **`past_attempts/`** | Historical Archive | Contains initial seed prototypes (`PreliminaryPatentSearch.ipynb`, `FIRST_EXPLORATION.md`, `01_openalex_tutorial_keybert_bertopic.ipynb`, frequency inspection scripts) from preliminary experiments. |
| **`ncl-20210101-en-classification_texts-20210318.xml`** | Official Taxonomy | WIPO Nice Classification text used for commercial boundary demarcation (Class 9/10 vs Class 7). |

---

## 3. Best Practices & Guidelines

- **Separation of Concerns:** Prototyping notebooks live here; production-grade, tested pipeline modules belong in `src/`.
- **Git Hygiene:** Clear notebook outputs (`Kernel -> Restart & Clear All Outputs`) before committing changes to avoid committing large binary payloads or intermediate json records.
