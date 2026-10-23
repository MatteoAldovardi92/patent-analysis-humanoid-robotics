# Master Project Plan: Patent Landscaping & Valuation for Electrolux (Humanoid Robotics)

**Course:** Innovation Management (M.Sc. Data Science and Engineering, Politecnico di Torino)  
**Academic Supervisors:** Prof. Marco Cantamessa & Dott. Giacomo Masali (Teaching Assistant / Tutor)  
**Assigned Sector:** Humanoid Robotics & Bipedal Systems  
**Client Organization:** Electrolux AB  
**Team Composition:** 5 Members  
**Primary Data Source:** EPO PATSTAT via Technology Intelligence Platform (TIP)  

---

## 1. Executive Summary & Project Identification

This document reconstructs and illustrates the complete academic and technical project derived from the working session transcript in `Patent Analysis for Carbon Capture.txt`. 

Although the transcript file carries the working title **"Patent Analysis for Carbon Capture"**, an analysis of the conversational trajectory reveals a critical course pivot:
- **Initial Setup / Misunderstanding:** The initial dialogue explored *Carbon Capture, Utilization, and Storage (CCUS)* targeting the industrial client *Holcim Cement*.
- **The Formal Topic Assignment:** In prompt 3, the assignment was officially clarified: the team's true mandate is **Humanoid Robotics** for the multinational home appliance and smart-living manufacturer **Electrolux**.

The core objective of the project is to build an end-to-end, reproducible data science pipeline that extracts global patent records from the **European Patent Office (EPO) PATSTAT** database, applies rigorous econometric and machine learning algorithms to evaluate patent portfolios, positions market players on a **2D Strategic Magic Quadrant**, and delivers an investment-grade strategic roadmap for Electrolux's board of directors.

---

## 2. Strategic Context & The Client Mandate (Electrolux)

Electrolux is a global leader in home appliances and consumer experience products. Venturing into humanoid robotics and adaptive robotic systems represents a multi-horizon strategic initiative:

```mermaid
flowchart TD
    subgraph Horizon1["Horizon 1: Industrial Automation"]
        A["Flexible Assembly Lines"] --> B["Adaptive Manipulation & Grippers"]
        B --> C["'Lights-Out' Smart Factory Operations"]
    end

    subgraph Horizon2["Horizon 2: Smart Domestic Ecosystem"]
        D["Next-Gen Smart Living"] --> E["Indoor Bipedal Navigation & Human Interaction"]
        E --> F["Assistive Domestic Robotics & Elder Care"]
    end

    subgraph Strategy["Electrolux Board Pitch"]
        Horizon1 --> G{"Patent Landscape & Valuation"}
        Horizon2 --> G
        G --> H["M&A / Acquisition Targets"]
        G --> I["Strategic Joint Ventures"]
        G --> J["Licensing & FTO Clearance"]
    end
```

### Strategic Narrative for the Board Pitch:
1. **The Domestic & Smart Living Frontier:** While frontier robotics ventures (e.g., Tesla Optimus, Figure AI, Boston Dynamics) concentrate heavily on heavy industrial logistics or military applications, Electrolux can target the untapped intersection between domestic living spaces, human-robot interaction (HRI), and dexterous home manipulation.
2. **Manufacturing Efficiency & Ergonomics:** Electrolux operates worldwide appliance production lines. Identifying patent holders in modular manipulation, safety-compliant actuators, and compliant end-effectors will optimize factory productivity and mitigate human ergonomic strain.
3. **M&A vs. Partnership Scouting:** Distinguishing between entrenched incumbents ("Leaders"), fast-moving research spin-offs ("Visionaries"), niche suppliers ("Niche Players"), and industrial conglomerates ("Challengers") to inform capital allocation.

---

## 3. Deliverables & Academic Evaluation Rubric

The project accounts for **15 / 30 Points** of the final course grade in *Innovation Management*. The deliverables and evaluation criteria are structured as follows:

### Required Deliverables
1. **Executive Pitch Deck (25 Slides):** A structured presentation synthesizing the macro scenario, patent landscape, scoring methodology, Magic Quadrant, and corporate strategy for Electrolux.
2. **Video Pitch (10 Minutes):** An executive presentation recorded for the board of an investment bank or Electrolux's senior leadership.
3. **Reproducible GitHub Repository:** A fully documented, modular Python repository adhering strictly to course reproducibility guidelines.

### Grading Distribution

| Project Component | Weight | Key Assessment Criteria |
| :--- | :---: | :--- |
| **Depth of Patent Landscape (Steps 1 & 2)** | **25%** | Rigor of CPC classification and keyword search; data cleaning; temporal filing dynamics; technology mix evolution; geographic concentration. |
| **Valuation Algorithm & Methodology (Steps 3, 4, 5)** | **20%** | Mathematical defensibility of the Present Score and Future Score; integration of econometric literature; novelty algorithms (embeddings, network centrality). |
| **Code Quality & Reproducibility** | **20%** | Modular repository structure; unit tests on toy data; no bulk data commits; clean configuration files (`sector.yaml`). |
| **Strategic Recommendations & PEST Synthesis** | **20%** | Grounding in course frameworks (Dosi's paradigms, Henderson-Clark architectural innovations, Teece's PFI, Abernathy-Utterback lifecycle); actionable M&A advice. |
| **Presentation & Executive Communication** | **15%** | Clarity, narrative coherence, professional visual design of slides, and executive delivery in the 10-minute pitch video. |

---

## 4. Data Infrastructure: EPO TIP & PATSTAT

The data collection and processing infrastructure is hosted on the **EPO Technology Intelligence Platform (TIP)**:

```mermaid
flowchart LR
    A["EPO TIP Platform<br/>(JupyterLab Cloud)"] --> B["PATSTAT Client<br/>(epo.tipdata.patstat)"]
    B -->|env='TEST'| C["Test Database<br/>(~10,000 sample records)"]
    B -->|env='PROD'| D["Production Database<br/>(Full Global PATSTAT)"]
    C --> E["SQL Query Prototyping"]
    D --> F["Bulk Extraction Pipeline"]
    F --> G["Data Preprocessing & Harmonization"]
```

### Key Relational Tables in PATSTAT
- `tls201_appln`: Application bibliographic data (`appln_id`, `appln_auth`, `earliest_filing_year`, `docdb_family_id`).
- `tls224_appln_cpc`: Cooperative Patent Classification links (`cpc_class_symbol`).
- `tls202_appln_title`: Multilingual titles (`appln_title`, `appln_lang`).
- `tls203_appln_abst`: Patent abstracts (`appln_abst`, `appln_lang`).
- `tls206_person` & `tls207_pers_appin`: Applicant and inventor details, harmonized names (`psn_name`, `psn_ctry`, `han_id`).
- `tls212_citation`: Direct citation linkages (`citn_appln_id`, `cited_appln_id`, forward and backward citations).

### 4.3. Stage 0: Academic Corpus Grounding (OpenAlex) & Non-Patent Literature Bridging

In patent landscaping, analyzing patent texts in isolation creates a **structural blind spot**:
- **The Science-to-Patent Horizon:** Scientific and academic literature (IEEE ICRA, IROS, Humanoids, Science Robotics) precedes patent filings by $18\text{--}36$ months. Basic kinematics theory, balance control models, and dynamic actuator tests appear in papers years before commercial entities formalize them into patent claims.
- **The Circumlocution & Legalese Barrier:** Patent documents are drafted by patent attorneys using defensive, obfuscated language (e.g. claiming a *"plurality of selectively articulable load-bearing members"* rather than a *"bipedal robotic leg with series elastic actuators"*).

To overcome this, the project establishes an authoritative **scientific reference corpus** via the **OpenAlex API**:
1. **Target Sizing & Budget Safety:** Harvest **$200\text{--}500$ papers** total ($50\text{--}100$ review papers as semantic hubs, $150\text{--}250$ empirical papers with $FWCI \ge 1.5$ from 2020–2026). In `pyalex` with `per_page=50`, this requires only $\approx 10$ API calls—consuming $< 0.1\%$ of the $100,000/\text{day}$ Polite Pool quota.
2. **Abstract Reconstitution:** Invert OpenAlex's `abstract_inverted_index` into natural language strings to preserve syntax for neural attention layers.
3. **KeyBERT & Dense Semantic Extraction:** Extract candidate engineering keyphrases using Sentence Transformers (`allenai/specter` or `all-MiniLM-L6-v2`) with Maximal Marginal Relevance (MMR, $\lambda = 0.65$) to ensure conceptual diversity.
4. **The Three Project Search Pillars:** Structure validated terms into:
   - **Pillar A: Locomotion & Balance:** `bipedal locomotion`, `zero moment point`, `capture point`, `linear inverted pendulum`, `divergent component of motion`.
   - **Pillar B: Actuation & Kinematics:** `series elastic actuator`, `quasi-direct drive`, `harmonic drive`, `strain wave gearing`, `orthogonal joint structure`.
   - **Pillar C: Perception & Manipulation:** `whole-body control`, `model predictive control`, `visuomotor policy`, `tactile sensing array`, `end-effector compliance`.
5. **Exit Gate Check (When to Pass to CPC Codes):** Proceed to patent classification only after confirming (a) **Vocabulary Saturation** (diminishing lexical returns), (b) **Pillar Completeness** ($10\text{--}15$ validated terms per pillar), and (c) **Negative Boundary Demarcation** (isolating humanoids from stationary factory arms and wheeled AGVs).

### 4.4. CPC Classification Mapping & Combined CQL Query Formulation

Because patent databases lack a single, distinct code for "Humanoid Robots," queries must intersect validated academic terminology with specific CPC classifications:

| CPC Code | Description | Role in Query |
| :--- | :--- | :--- |
| `B62D 57/032%` | Walking robots and bipedal locomotion mechanisms | Bipedal stability & walking kinematics |
| `B25J 9/00%` | Program-controlled manipulators and industrial/service robots | Core robotics baseline |
| `B25J 9/0006%` | Exoskeletons and robotic systems resembling human morphology | Morphological humanoids & exoskeletons |
| `B25J 17/00%` | Robotic joints, wrists, and articulated assemblies | Actuation & kinematic linkages |
| `B25J 13/08%` | Sensory controls and tactile sensor matrices | Perception & force feedback |
| `B25J 11/00%` | Robots with specialized interactive or communicative features | Social, collaborative & service robotics |
| `G05D 1/02%` | Autonomous path control and dynamic navigation | Whole-body path control |
| `A61H 3/00%` | Wearable gait rehabilitation exoskeletons | Boundary overlap with medical gait aids |

**Unified CQL Query Construction (PATSTAT / OPS):**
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

**Quality Control Rule:**  
Before finalizing the dataset, the team must manually audit a random sample of **100 extracted DOCDB families** to measure precision and ensure industrial robotic arms (e.g., standard automotive welding arms) are appropriately filtered.

---

## 5. Data Preprocessing & Econometric Protocols

To ensure that the raw data adheres to academic data science standards, `src/02_clean.py` must enforce four foundational rules:

1. **Unit of Analysis (The DOCDB Patent Family):**  
   Patents filed across multiple national jurisdictions for the identical invention belong to the same DOCDB family. Grouping by `docdb_family_id` prevents multi-jurisdiction filing inflation and treats each unique invention as a single unit.

2. **Time Anchor (`earliest_priority_year`):**  
   Economic and technological timing must be measured from the earliest priority date rather than the publication date, capturing the exact moment the invention was conceived and logged.

3. **Applicant Harmonization:**  
   Raw applicant strings contain spelling variations, subsidiary designations, and typos. Applicants must be aggregated using PATSTAT's Person Harmonized (`psn_name`) or HAN identifiers, supplemented with custom entity mappings (e.g., consolidating robotics research institutes, automotive conglomerates, and spin-offs).

4. **18-Month Publication Lag & Truncation Handling:**  
   International patent offices publish applications 18 months after initial filing. Consequently, data from the most recent **3 years** exhibits an artificial downward drop. The pipeline must programmatically flag this truncation window (`is_truncated_period = True`) rather than interpreting it as technological decline.

---

## 6. Mathematical & Econometric Valuation Framework

Top grades in the course require combining classical econometric indicators with modern AI/NLP embeddings and graph topology algorithms.

```mermaid
graph TD
    subgraph Data["PATSTAT Cleaned Families"]
        F["DOCDB Families"]
        C["Citations (tls212)"]
        T["Abstracts & Titles (tls202/203)"]
    end

    subgraph Present["Present Score (X-Axis)"]
        P1["Normalized Citations (Hall et al. 2001)"]
        P2["Family Volume & Growth"]
        P3["Grant-to-Filing Success Ratio"]
        P4["Geographical Scope / Family Size"]
    end

    subgraph Future["Future Score (Y-Axis)"]
        F1["Text Novelty via EmbeddingGemma 2"]
        F2["Network Centrality (PageRank, Betweenness)"]
        F3["Radicalness & Generality Indexes"]
        F4["GNN / Citation Flow Embeddings"]
    end

    Data --> Present
    Data --> Future
    Present --> MQ["2D Strategic Magic Quadrant"]
    Future --> MQ
```

### 6.1. Classical & Econometric Indicators

#### A. Market and Technological Concentration (Herfindahl-Hirschman Index)
To assess whether humanoid robotics is consolidating into oligopolistic clusters or remaining fragmented across startups:
$$HHI = \sum_{i=1}^K s_i^2$$
Where $s_i$ represents the market share of firm $i$ in terms of total DOCDB patent families within the domain ($s_i = \frac{P_i}{\sum P_k}$).

#### B. Revealed Technological Advantage (RTA)
Measures the relative technological specialization of a firm $f$ in a technological sub-field $c$ (Patel & Pavitt, 1997):
$$RTA_{f, c} = \frac{\frac{P_{f, c}}{\sum_c P_{f, c}}}{\frac{\sum_f P_{f, c}}{\sum_{f, c} P_{f, c}}}$$
- $RTA > 1$: Relative specialization / competitive strength.
- $RTA < 1$: Relative under-representation.

#### C. Technological Generality and Originality Indexes
Measures whether a firm's inventions build upon or influence a broad range of technological domains (Trajtenberg, Henderson, & Jaffe, 1997; Squicciarini, Dernis, & Criscuolo, 2013):
$$Generality_i = 1 - \sum_{j=1}^J s_{ij}^2$$
Where $s_{ij}$ is the share of forward citations received by patent $i$ that belong to CPC technological class $j$.

---

### 6.2. Present Score Formulation ($X$-Axis)

The **Present Score** quantifies an organization's current competitive clout, technological influence, and execution capability:

$$PresentScore(f) = w_1 \cdot \widetilde{Volume}(f) + w_2 \cdot \widetilde{Influence}(f) + w_3 \cdot SuccessRate(f) + w_4 \cdot \widetilde{Scope}(f)$$

1. **Portfolio Volume ($Volume$):** Total active DOCDB patent families held by the firm.
2. **Normalized Forward Citations ($Influence$):** Following Hall, Jaffe, & Trajtenberg (2001), forward citations must be normalized to eliminate age bias and technological field bias:
   $$C_{norm}(p) = \frac{C_p}{\bar{C}_{t, c}}$$
   Where $C_p$ is the forward citation count for patent $p$, and $\bar{C}_{t, c}$ is the mean citation count for all patents filed in the same priority year $t$ and CPC subclass $c$.
3. **Grant-to-Filing Success Ratio ($SuccessRate$):** Following Guellec & van Pottelsberghe (2000):
   $$SuccessRate(f) = \frac{\text{Granted Applications}(f)}{\text{Total Applications}(f)}$$
4. **Geographical Scope ($Scope$):** Average family size across jurisdictions (number of patent offices where protection was sought, including EPO, USPTO, JPO, CNIPA, and WIPO/PCT).

---

### 6.3. Future Score Formulation ($Y$-Axis)

The **Future Score** measures technological novelty, structural centrality, and disruptive potential.

#### A. Semantic Novelty via EmbeddingGemma 2 (DeepMind)
Using Google DeepMind's open multimodal model **EmbeddingGemma 2** (mapping text into a 768-dimensional semantic embedding space):
1. Extract cleaned titles, abstracts, and claims from PATSTAT.
2. Generate dense vector representations $\mathbf{e}_p \in \mathbb{R}^{768}$ for each patent $p$.
3. Compute the semantic distance relative to all prior art (Arts, Hou, & Gomez, 2021):
   $$Novelty(p) = 1 - \max_{q \in \text{PriorArt}(p)} \cos(\mathbf{e}_p, \mathbf{e}_q) = 1 - \max_{q \in \text{PriorArt}(p)} \frac{\mathbf{e}_p \cdot \mathbf{e}_q}{\|\mathbf{e}_p\| \|\mathbf{e}_q\|}$$
   Patents with low cosine similarity to previous patents but high similarity to subsequent filings represent breakthrough "visionary" inventions.

#### B. Network Science & Graph Centrality
Construct a directed patent citation network $G = (V, E)$, where vertices $V$ are patent families and directed edges $E$ denote forward citation flows.
- **PageRank:** Identifies high-prestige, foundational patents that receive citations from other highly cited patents.
- **Eigenvector Centrality:** Quantifies connection to influential technological clusters.
- **Betweenness Centrality:** Detects structural bridges connecting disparate sub-technologies (e.g., bridging computer vision algorithms with hydraulic actuator hardware).
- **Node Embeddings (Node2Vec / GNN):** Generates structural graph embeddings to feed into a predictive model forecasting future technological velocity.

---

### 6.4. The 2D Strategic Magic Quadrant

Combining Present Score ($X$) and Future Score ($Y$) yields the strategic positioning matrix:

```
Future Score (Novelty, Topology, Disruption)
   ▲
   │
   │  ┌──────────────────────────────┬──────────────────────────────┐
   │  │                              │                              │
   │  │         VISIONARIES          │           LEADERS            │
   │  │                              │                              │
   │  │  High novelty / breakthrough │  High influence, massive IP  │
   │  │  patents; early-stage agile  │  portfolios, established     │
   │  │  startups & university labs  │  market presence             │
   │  │                              │                              │
   │  ├──────────────────────────────┼──────────────────────────────┤
   │  │                              │                              │
   │  │        NICHE PLAYERS         │         CHALLENGERS          │
   │  │                              │                              │
   │  │  Specialized component IP;   │  High volume / execution;    │
   │  │  narrow applications         │  incremental improvements;   │
   │  │  (e.g., specific grippers)   │  fast followers              │
   │  │                              │                              │
   │  └──────────────────────────────┴──────────────────────────────┘
   └─────────────────────────────────────────────────────────────────►
                                     Present Score (Volume, Influence, Success)
```

- **M&A Targets for Electrolux:** Target **Visionaries** with breakthrough patent claims in safe domestic actuation and spatial AI.
- **Partnership / Supply Chain:** Target **Niche Players** for specialized sub-assemblies (e.g., harmonic drives, haptic sensors).
- **Competitor Tracking:** Benchmark against **Leaders** and **Challengers** to establish Freedom to Operate (FTO).

---

## 7. Software Architecture & Course Reproducibility Rules

The course establishes strict guidelines for the project repository:
> **Course Rule:** *"Data: do not commit bulk PATSTAT extracts; commit the queries, a small sample, and a data dictionary."*  
> **Testing Rule:** *"Unit tests for every indicator function, on toy data with known answers."*

### Standard Repository Structure

```
team-XX-humanoid-robots/
├── README.md                          # Project documentation and setup instructions
├── requirements.txt                  # Python dependencies
├── .gitignore                         # Must include secret.txt and bulk data
├── config/
│   └── sector.yaml                    # Query definitions, CPC codes, time windows
├── src/
│   ├── __init__.py
│   ├── utils/
│   │   ├── __init__.py
│   │   └── sql_loader.py              # Jinja2 template renderer for SQL
│   ├── sql/                           # Modular Jinja2-templated SQL files
│   │   ├── extract_families.sql.j2    # Dynamic CPC & year parameterized query
│   │   ├── extract_cpc.sql.j2         # CPC technological distribution
│   │   ├── extract_citations.sql.j2   # Citation relationships
│   │   └── extract_applicants.sql.j2  # Harmonized entity resolution
│   ├── 01_extract.py                  # Orchestrates TIP PATSTAT extraction with Jinja2
│   ├── 02_clean.py                    # Families grouping, lag cutoff, normalization
│   ├── 03_landscape.py                # EDA, S-curve, technology mix, HHI
│   ├── 04_present_score.py            # Normalized citations, success, globalization
│   ├── 05_future_score.py             # EmbeddingGemma 2 novelty & graph metrics
│   ├── 06_magic_quadrant.py           # 2D quadrant generation and firm clustering
│   └── widgets_explorer.ipynb         # Interactive ipywidgets explorer for team
├── tests/
│   ├── test_indicators.py             # Unit tests for HHI, RTA, Generality
│   ├── test_cleaning.py               # Unit tests for lag filtering & grouping
│   └── data/
│       └── toy_families.csv           # 10-line synthetic test dataset
└── outputs/
    ├── figures/                       # S-curves, bar charts, Magic Quadrant
    ├── tables/                        # Clean indicator tables and rankings
    └── sample_data.csv                # Minimal sample dataset (<100 rows)
```

---

## 8. Practical Implementation Snippets from Transcript

### 8.1. Configuration File (`config/sector.yaml`)
```yaml
sector_name: "Humanoid Robots"
client_name: "Electrolux"

# Cooperative Patent Classification (CPC) codes
cpc_codes:
  - "B25J 9/00%"       # Program-controlled manipulators and robots
  - "B25J 9/0006%"     # Exoskeletons and human-like robotic systems
  - "B62D 57/032%"     # Bipedal walking robots
  - "B25J 11/00%"      # Specialized interactive & service robots

# Keyword filtering for titles & abstracts
keywords:
  - "humanoid robot"
  - "bipedal"
  - "degrees of freedom"
  - "actuator"
  - "end effector"

# Time window parameters
start_year: 2010
truncation_lag_years: 3  # 18-month lag requires dropping/flagging last 3 years
```

### 8.1.1. Project Dependencies (`requirements.txt`)
```text
pandas>=2.0.0
numpy>=1.24.0
pyyaml>=6.0
jinja2>=3.1.2
pytest>=7.4.0
networkx>=3.1
matplotlib>=3.7.0
seaborn>=0.12.0
scikit-learn>=1.3.0
ipywidgets>=8.1.0
```

### 8.2. Jinja2-Templated SQL Architecture (`src/sql/`)

To keep pure, clean SQL while allowing dynamic parameterization from `config/sector.yaml` (such as injecting CPC lists, keyword filters, and time windows), queries are structured as **Jinja2 SQL templates** (`.sql.j2`).

#### A. Jinja2 Template Loader (`src/utils/sql_loader.py`)
```python
from jinja2 import Template
import yaml

def render_query(template_path: str, config_path: str = "config/sector.yaml") -> str:
    """Reads a Jinja2-templated SQL file and renders it using configuration parameters."""
    with open(config_path, "r", encoding="utf-8") as cf:
        params = yaml.safe_load(cf)
    with open(template_path, "r", encoding="utf-8") as qf:
        template = Template(qf.read())
    return template.render(**params)
```

#### B. Family Bibliographic & Text Data (`src/sql/extract_families.sql.j2`)
```sql
-- Extracts core patent applications, priority dates, DOCDB families, English titles/abstracts, and applicants
SELECT DISTINCT
    t1.appln_id,
    t1.appln_auth,
    t1.earliest_filing_date,
    t1.earliest_filing_year,
    t1.docdb_family_id,
    t2.appln_title,
    t3.appln_abst,
    t4.psn_name AS applicant_name,
    t4.psn_ctry AS applicant_country
FROM tls201_appln t1
JOIN tls224_appln_cpc tc ON t1.appln_id = tc.appln_id
LEFT JOIN tls202_appln_title t2 ON t1.appln_id = t2.appln_id AND t2.appln_lang = 'en'
LEFT JOIN tls203_appln_abst t3 ON t1.appln_id = t3.appln_id AND t3.appln_lang = 'en'
LEFT JOIN tls207_pers_appin t5 ON t1.appln_id = t5.appln_id
LEFT JOIN tls206_person t4 ON t5.person_id = t4.person_id
WHERE (
    {% for cpc in cpc_codes %}
    tc.cpc_class_symbol LIKE '{{ cpc }}' {% if not loop.last %}OR{% endif %}
    {% endfor %}
)
AND t1.earliest_filing_year >= {{ start_year }};
```

#### C. Technological CPC Distribution (`src/sql/extract_cpc.sql.j2`)
```sql
-- Extracts all CPC classification symbols mapped to extracted applications for technology mix analysis
SELECT DISTINCT
    t1.docdb_family_id,
    tc.appln_id,
    tc.cpc_class_symbol
FROM tls201_appln t1
JOIN tls224_appln_cpc tc ON t1.appln_id = tc.appln_id
WHERE t1.appln_id IN (
    SELECT DISTINCT t_sub.appln_id
    FROM tls224_appln_cpc t_sub
    WHERE (
        {% for cpc in cpc_codes %}
        t_sub.cpc_class_symbol LIKE '{{ cpc }}' {% if not loop.last %}OR{% endif %}
        {% endfor %}
    )
)
AND t1.earliest_filing_year >= {{ start_year }};
```

#### D. Citation Linkages (`src/sql/extract_citations.sql.j2`)
```sql
-- Extracts forward and backward citation relationships to compute normalized influence and build citation graphs
SELECT 
    t1.docdb_family_id AS citing_family_id,
    t1.appln_id AS citing_appln_id,
    c.cited_appln_id,
    c.pat_publn_id,
    c.citn_origin
FROM tls201_appln t1
JOIN tls212_citation c ON t1.appln_id = c.appln_id
WHERE t1.earliest_filing_year >= {{ start_year }};
```

#### E. Harmonized Applicant Entities (`src/sql/extract_applicants.sql.j2`)
```sql
-- Extracts harmonized names, applicant types, and countries to support corporate portfolio aggregation
SELECT DISTINCT
    t1.docdb_family_id,
    t4.person_id,
    t4.psn_name AS harmonized_name,
    t4.psn_level,
    t4.psn_sector,
    t4.psn_ctry AS country
FROM tls201_appln t1
JOIN tls207_pers_appin t5 ON t1.appln_id = t5.appln_id
JOIN tls206_person t4 ON t5.person_id = t4.person_id
WHERE t1.earliest_filing_year >= {{ start_year }};
```

---

### 8.3. Unified Extraction Pipeline (`src/01_extract.py`)

This script dynamically renders SQL templates using `src/utils/sql_loader.py`, runs the queries via `PatstatClient`, exports bulk results to `outputs/` (gitignored), and automatically cuts a 50-row deterministic toy sample for offline development and testing:

```python
import os
import yaml
import pandas as pd
from epo.tipdata.patstat import PatstatClient
from src.utils.sql_loader import render_query

def run_extraction():
    # 1. Load sector parameters for logging
    with open("config/sector.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    print(f"[*] Starting extraction for sector: {config['sector_name']}...")

    # 2. Connect to TIP PATSTAT (use 'TEST' for rapid testing, 'PROD' for final extraction)
    patstat = PatstatClient(env="TEST")

    # 3. Render Jinja2-templated SQL query
    sql_query = render_query("src/sql/extract_families.sql.j2")
    
    # Flexible execution wrapper supporting different TIP client engine variants
    try:
        df = patstat.query(sql_query)
    except AttributeError:
        try:
            df = pd.read_sql(sql_query, patstat.engine)
        except AttributeError:
            df = pd.read_sql(sql_query, patstat.connection)

    # 4. Save bulk output (gitignored)
    os.makedirs("outputs", exist_ok=True)
    raw_path = "outputs/raw_extraction.csv"
    df.to_csv(raw_path, index=False)
    print(f"[✓] Bulk extraction saved to {raw_path} ({len(df)} records).")

    # 5. Export 50-row toy dataset for offline development and pytest suite
    os.makedirs("tests/data", exist_ok=True)
    toy_path = "tests/data/toy_extraction.csv"
    toy_df = df.head(50)
    toy_df.to_csv(toy_path, index=False)
    print(f"[✓] Toy dataset committed for team testing saved to {toy_path}.")

if __name__ == "__main__":
    run_extraction()
```

---

### 8.4. Unit Testing Framework with `pytest` on Toy Data

Meeting the course's explicit grading requirement:  
> *"Tests: unit tests for every indicator function, on toy data with known answers."*

#### A. Unit Tests for Cleaning & Preprocessing (`tests/test_cleaning.py`)
```python
import pytest
import pandas as pd
import numpy as np

def clean_families(df: pd.DataFrame, lag_years: int = 3) -> pd.DataFrame:
    """Consolidates records to unique DOCDB families and flags truncation lag."""
    df_clean = df.copy()
    df_clean['earliest_priority_year'] = pd.to_numeric(df_clean['earliest_filing_year'], errors='coerce')
    
    # 1. Deduplication to unique DOCDB family
    df_clean = df_clean.sort_values('earliest_priority_year').drop_duplicates(subset=['docdb_family_id'])
    
    # 2. Flag 18-month / 3-year publication lag
    max_year = df_clean['earliest_priority_year'].max()
    cutoff_year = max_year - lag_years
    df_clean['is_truncated'] = df_clean['earliest_priority_year'] > cutoff_year
    return df_clean

def test_family_deduplication():
    # Synthetic toy data: 3 application records belonging to 2 families
    toy_data = pd.DataFrame({
        'appln_id': [101, 102, 103],
        'docdb_family_id': [9001, 9001, 9002],  # 9001 has two applications
        'earliest_filing_year': [2018, 2019, 2020]
    })
    cleaned = clean_families(toy_data)
    assert len(cleaned) == 2, "DOCDB families must be deduplicated to unique inventions"
    assert set(cleaned['docdb_family_id']) == {9001, 9002}

def test_truncation_lag_flag():
    toy_data = pd.DataFrame({
        'appln_id': [1, 2, 3],
        'docdb_family_id': [10, 20, 30],
        'earliest_filing_year': [2018, 2022, 2024]  # max_year is 2024, cutoff is 2021
    })
    cleaned = clean_families(toy_data, lag_years=3)
    # 2018 <= 2021 -> False, 2022 > 2021 -> True, 2024 > 2021 -> True
    flags = dict(zip(cleaned['earliest_filing_year'], cleaned['is_truncated']))
    assert flags[2018] == False
    assert flags[2022] == True
    assert flags[2024] == True
```

#### B. Unit Tests for Mathematical Indicators with Known Answers (`tests/test_indicators.py`)
```python
import pytest
import numpy as np
import pandas as pd

def calculate_hhi(shares: np.ndarray) -> float:
    """Calculates Herfindahl-Hirschman Index: HHI = sum(s_i^2)."""
    assert np.isclose(shares.sum(), 1.0), "Shares must sum to 1.0"
    return float(np.sum(shares ** 2))

def calculate_generality(shares_forward_cpc: np.ndarray) -> float:
    """Generality Index: 1 - sum(s_ij^2)."""
    assert np.isclose(shares_forward_cpc.sum(), 1.0), "CPC citation shares must sum to 1.0"
    return float(1.0 - np.sum(shares_forward_cpc ** 2))

def calculate_normalized_citations(citations: float, cohort_mean: float) -> float:
    """Normalized Forward Citations: C_norm = C_i / mean(C_{t,c})."""
    if cohort_mean == 0:
        return 0.0
    return float(citations / cohort_mean)

def test_hhi_known_answers():
    # Case 1: Monopoly (1 firm with 100% share) -> HHI = 1.0^2 = 1.0
    monopoly_shares = np.array([1.0])
    assert calculate_hhi(monopoly_shares) == 1.0

    # Case 2: Duopoly with 60% and 40% shares -> HHI = 0.6^2 + 0.4^2 = 0.36 + 0.16 = 0.52
    duopoly_shares = np.array([0.6, 0.4])
    assert np.isclose(calculate_hhi(duopoly_shares), 0.52)

    # Case 3: Symmetric 4-firm oligopoly (25% each) -> 4 * 0.25^2 = 4 * 0.0625 = 0.25
    symmetric_shares = np.array([0.25, 0.25, 0.25, 0.25])
    assert np.isclose(calculate_hhi(symmetric_shares), 0.25)

def test_generality_known_answers():
    # Case 1: Narrow patent (all citations from same technological class) -> Generality = 1 - 1.0^2 = 0.0
    narrow_shares = np.array([1.0])
    assert calculate_generality(narrow_shares) == 0.0

    # Case 2: Broad general-purpose patent (citations evenly split across 2 classes) -> 1 - (0.5^2 + 0.5^2) = 0.5
    broad_shares = np.array([0.5, 0.5])
    assert np.isclose(calculate_generality(broad_shares), 0.5)

def test_normalized_citations_known_answers():
    # Patent with 15 citations in a cohort where the average is 5.0 -> C_norm = 3.0
    assert calculate_normalized_citations(citations=15.0, cohort_mean=5.0) == 3.0
    # Average patent with 5 citations in same cohort -> C_norm = 1.0
    assert calculate_normalized_citations(citations=5.0, cohort_mean=5.0) == 1.0
```

---

### 8.5. JupyterLab Native Git & Interactive Query Explorer (`src/widgets_explorer.ipynb`)

> [!NOTE] Native Version Control on EPO TIP
> The EPO TIP platform operates within a managed JupyterLab cloud environment equipped with native Git GUI integration and persistent authentication. There is **no need for manual bash token scripts** (`auth_setup.py`); teammates can clone, stage, commit, and push directly via the JupyterLab Git UI or terminal.

To empower non-coding teammates (business, PEST, and strategy analysts) to inspect queries and test extraction parameters without writing SQL:

```python
import os
import ipywidgets as widgets
from IPython.display import display, clear_output

sql_folder = "src/sql"
sql_files = [f for f in os.listdir(sql_folder) if f.endswith('.sql')] if os.path.exists(sql_folder) else []

file_dropdown = widgets.Dropdown(
    options=sql_files,
    description='SQL Query:',
    style={'description_width': 'initial'}
)
limit_slider = widgets.IntSlider(
    value=20, min=5, max=100, step=5,
    description='Preview Limit:'
)
run_button = widgets.Button(
    description='Inspect Query',
    button_style='primary',
    icon='play'
)
output_area = widgets.Output()

def on_run_clicked(b):
    with output_area:
        clear_output()
        selected_file = os.path.join(sql_folder, file_dropdown.value)
        with open(selected_file, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"=== File: {file_dropdown.value} ===")
        print(content[:500] + ("..." if len(content) > 500 else ""))

run_button.on_click(on_run_clicked)
display(widgets.VBox([file_dropdown, limit_slider, run_button, output_area]))
```

---

## 9. Team Governance & 5-Person Division of Labor

With a team of 5 members, tasks map directly onto repository modules and presentation slides:

```mermaid
classDiagram
    class Teammate1_ExtractionLead {
        +01_extract.py
        +sector.yaml
        +SQL Queries (src/sql/)
        +TIP Client & PATSTAT Connection
    }
    class Teammate2_DataCleaningLead {
        +02_clean.py
        +DOCDB Family Grouping
        +Priority Year Anchoring
        +Applicant Name Harmonization
        +Lag Truncation Flagging
    }
    class Teammate3_LandscapeAndPEST {
        +03_landscape.py
        +S-Curve & Annual Volume Plots
        +CPC Technology Mix Plots
        +PEST Desk Research for Electrolux
        +Deck Slides 1-6
    }
    class Teammate4_PresentScoreSpecialist {
        +04_present_score.py
        +Normalized Forward Citations
        +HHI & RTA Calculation
        +Success Ratio & Global Scope
        +Deck Slides 7-12
    }
    class Teammate5_FutureScoreAndStrategy {
        +05_future_score.py
        +EmbeddingGemma 2 Text Novelty
        +Graph Centrality & Network Metrics
        +06_magic_quadrant.py
        +Electrolux Strategy & Deck Slides 13-25
    }
```

### Detailed Role Descriptions:
1. **Teammate 1 — TIP & SQL Query Master:**  
   Manages the EPO TIP environment, ensures PATSTAT client connectivity (`env='TEST'` for staging, `env='PROD'` for final execution), and maintains SQL files in `src/sql/`.
2. **Teammate 2 — Data Cleaning & Harmonization Lead:**  
   Writes `02_clean.py`, handles relational merging, eliminates multi-filing duplicates via `docdb_family_id`, implements company name entity resolution, and sets up `tests/test_cleaning.py`.
3. **Teammate 3 — Landscape & PEST Analyst:**  
   Builds `03_landscape.py`, fits technological life-cycle S-curves (fluid vs. specific phase), calculates HHI concentration over time, and drafts the PEST contextual background.
4. **Teammate 4 — Present Score Specialist:**  
   Implements `04_present_score.py`, calculates normalized citation benchmarks (Hall et al., 2001), grant ratios, and firm-level specialization (RTA).
5. **Teammate 5 — Future Score & Strategic Architect:**  
   Integrates EmbeddingGemma 2 for text novelty and builds NetworkX citation graphs in `05_future_score.py`; generates the Magic Quadrant and crafts the M&A pitch for Electrolux.

---

## 10. Critical Milestones & Immediate Execution Checklist

- [ ] **EPO TIP Account Activation:** Ensure all 5 team members have registered and logged in to [https://tip.epo.org/hub/login](https://tip.epo.org/hub/login).
- [ ] **Academic Literature Grounding (OpenAlex API):**
  - Configure `pyalex.config.email` (Polite Pool) and credentials from `openalexAPI.json`.
  - Ingest $200\text{--}500$ papers ($50\text{--}100$ review papers + $150\text{--}250$ empirical papers with $FWCI \ge 1.5$, staying well within the $100,000/\text{day}$ limit).
  - Reconstruct abstracts from `abstract_inverted_index` and run KeyBERT with MMR ($\lambda = 0.65$).
  - Structure extracted terms into the 3 Project Search Pillars (Locomotion, Actuation, Perception).
- [ ] **Exit Gate Verification Before Patent Mining:**
  - Verify vocabulary saturation across sampled literature.
  - Ensure $10\text{--}15$ validated technical terms per pillar.
  - Enforce negative boundary demarcation separating humanoid robots from stationary factory arms and wheeled AGVs.
- [ ] **CPC Classification & CQL Search Formulation:** Intersect validated pillar keywords with CPC codes (`B62D 57/032`, `B25J 9/00`, `B25J 17/00`, `B25J 13/08`) into unified CQL query strings.
- [ ] **Book Tutor Sessions:** Utilize the **25 allocated support hours** with course tutor **Dott. Giacomo Masali** to review initial SQL extraction queries and database joins.
- [ ] **Initialize Shared GitHub Repository:** Set up repository with `.gitignore`, `config/sector.yaml`, and initial query templates.
- [ ] **Run Initial Smoke Test:** Verify `PatstatClient(env='TEST')` query execution and validate the first 100 extracted patent families.
- [ ] **Offline Mock Testing Setup:** Commit synthetic toy dataset (`tests/data/toy_families.csv`) to enable continuous development independent of the TIP cloud environment.
