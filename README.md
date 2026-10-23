# Patent Landscaping & Valuation: Humanoid Robotics for Electrolux

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Academic Project](https://img.shields.io/badge/Course-Innovation%20Management-informational.svg)](https://www.polito.it/)
[![Data Source](https://img.shields.io/badge/Data-EPO%20PATSTAT-red.svg)](https://www.epo.org/searching-for-patents/business/patstat.html)

An end-to-end econometric and machine learning pipeline for technological intelligence, patent landscaping, and strategic portfolio valuation in the **Humanoid Robotics & Bipedal Systems** domain, developed for **Electrolux AB**.

---

## 1. Executive Summary & Academic Context

* **Institution:** Politecnico di Torino (M.Sc. Data Science and Engineering)
* **Course:** Innovation Management
* **Supervisors:** Prof. Marco Cantamessa & Dott. Giacomo Masali (Teaching Assistant / Tutor)
* **Assigned Sector:** Humanoid Robotics & Bipedal Systems
* **Client Organization:** Electrolux AB
* **Primary Data Source:** European Patent Office (EPO) PATSTAT via the Technology Intelligence Platform (TIP)

### Strategic Client Mandate (Electrolux)
Electrolux is a global leader in home appliances and consumer experience products. Venturing into humanoid and adaptive robotics represents a multi-horizon strategic initiative:
1. **Horizon 1 (Industrial Automation):** Deploying modular manipulation, compliant actuators, and flexible assembly robotics across global appliance manufacturing plants to enhance ergonomic safety and operational throughput.
2. **Horizon 2 (Smart Domestic Ecosystem):** Pioneering domestic bipedal navigation, assistive home robotics, and human-robot interaction (HRI) in home living spaces.
3. **M&A & Partner Scouting:** Distinguishing between entrenched incumbents (**Leaders**), fast-moving agile startups (**Visionaries**), specialized component suppliers (**Niche Players**), and fast followers (**Challengers**) to inform capital allocation and secure Freedom to Operate (FTO).

---

## 2. Scientific Grounding & Dual-Corpus Keyword Bridging (Stage 0)

To resolve the **$18\text{--}36$ month science-to-patent publication lag** and overcome **patent attorney circumlocution** (defensive legalese), the pipeline grounds patent search strategies in peer-reviewed scientific literature:

1. **Targeted OpenAlex Ingestion:**
   - Ingests **$200\text{--}500$ papers** ($50\text{--}100$ review papers as semantic hubs, $150\text{--}250$ empirical papers with $FWCI \ge 1.5$ from 2020–2026) using the **Polite Pool** ($< 100$ requests consumed out of the $100,000/\text{day}$ free budget).
2. **Text Reconstitution & KeyBERT Extraction:**
   - Reconstructs abstracts from `abstract_inverted_index` and extracts diverse engineering keyphrases via KeyBERT with Maximal Marginal Relevance (MMR, $\lambda = 0.65$) using citation-informed embeddings (`allenai/specter`).
3. **Structuring into 3 Analytical Search Pillars:**
   - **Pillar A: Locomotion & Balance:** `bipedal locomotion`, `zero moment point`, `capture point`, `linear inverted pendulum`.
   - **Pillar B: Actuation & Kinematics:** `series elastic actuator`, `quasi-direct drive`, `harmonic drive`, `strain wave gearing`.
   - **Pillar C: Perception & Manipulation:** `whole-body control`, `model predictive control`, `visuomotor policy`, `tactile sensing array`.
4. **Exit Gate Check & CPC Bridging:**
   - Validates **vocabulary saturation**, achieves **$10\text{--}15$ terms per pillar**, and enforces **negative boundary demarcation** (separating humanoids from stationary factory arms and AGVs).
   - Intersects validated terms with CPC codes (`B62D 57/032`, `B25J 9/00`, `B25J 17/00`, `B25J 13/08`) into unified CQL queries for EPO PATSTAT.

---

## 3. Mathematical & Econometric Valuation Framework

### 3.1. Foundational Data Protocols
* **Unit of Analysis:** The **DOCDB Patent Family** (`docdb_family_id`). Aggregates multiple national filings of the same invention into a single unit, eliminating jurisdiction-filing inflation.
* **Time Anchor:** `earliest_filing_year` (priority date), reflecting the true moment of invention.
* **18-Month Publication Lag:** The most recent 3 years are programmatically flagged (`is_truncated = True`) to prevent confusing administrative publication delays with technological decline.

### 3.2. Classical Econometric Indicators
* **Market Concentration (Herfindahl-Hirschman Index):**
  $$HHI = \sum_{i=1}^K s_i^2$$
  Where $s_i$ is the share of firm $i$ in total DOCDB families.
* **Technological Generality (Trajtenberg, Henderson, & Jaffe, 1997):**
  $$Generality_i = 1 - \sum_{j=1}^J s_{ij}^2$$
  Where $s_{ij}$ is the share of forward citations received belonging to CPC class $j$.

### 3.3. The 2D Strategic Magic Quadrant
* **Present Score ($X$-Axis):** Combines normalized forward citations (Hall, Jaffe, & Trajtenberg, 2001), portfolio volume, grant-to-filing success ratio, and geographical family scope.
  $$PresentScore(f) = w_1 \cdot \widetilde{Volume}(f) + w_2 \cdot \widetilde{Influence}(f) + w_3 \cdot SuccessRate(f) + w_4 \cdot \widetilde{Scope}(f)$$
* **Future Score ($Y$-Axis):** Integrates text semantic novelty (via DeepMind's EmbeddingGemma 2 / lexical distance to prior art), citation graph centrality (PageRank, Betweenness), and technological generality.
* **Strategic Quadrants:**
  * **Visionaries (Top-Left):** Prime M&A targets holding high-novelty, breakthrough IP.
  * **Leaders (Top-Right):** Dominant incumbents with extensive portfolios and high technological centrality.
  * **Niche Players (Bottom-Left):** Specialized component vendors (actuators, harmonic reducers, grippers).
  * **Challengers (Bottom-Right):** High-volume fast followers.

---

## 4. Repository Architecture

```text
patent-analysis-humanoid-robotics/
├── README.md                          # Project documentation and setup instructions
├── LICENSE                            # MIT License
├── requirements.txt                  # Python dependencies
├── .gitignore                         # Bulk data & credentials exclusion
├── config/
│   └── sector.yaml                    # Sector definitions, CPC codes, time windows
├── src/
│   ├── __init__.py
│   ├── clean.py                       # Family deduplication & publication lag handling
│   ├── extract.py                     # EPO TIP PATSTAT connection & query runner
│   ├── landscape.py                   # Macro dynamics, S-curve, HHI concentration
│   ├── present_score.py               # Normalized citation influence & execution score
│   ├── future_score.py                # Graph centrality & novelty metrics
│   ├── magic_quadrant.py              # 2D Magic Quadrant generation & plotting
│   ├── 01_extract.py                  # Step 1 script wrapper
│   ├── 02_clean.py                    # Step 2 script wrapper
│   ├── 03_landscape.py                # Step 3 script wrapper
│   ├── 04_present_score.py            # Step 4 script wrapper
│   ├── 05_future_score.py             # Step 5 script wrapper
│   ├── 06_magic_quadrant.py           # Step 6 script wrapper
│   ├── utils/
│   │   ├── __init__.py
│   │   └── sql_loader.py              # Jinja2 template renderer for dynamic SQL
│   └── sql/                           # Parameterized Jinja2 SQL query templates
│       ├── extract_families.sql.j2
│       ├── extract_cpc.sql.j2
│       ├── extract_citations.sql.j2
│       └── extract_applicants.sql.j2
├── tests/
│   ├── __init__.py
│   ├── test_cleaning.py               # Unit tests for deduplication & lag flagging
│   ├── test_indicators.py             # Unit tests for HHI, Generality, Normalized Citations
│   └── data/
│       └── toy_families.csv           # Synthetic 10-row dataset for offline testing
├── docs/
│   └── MASTERPLAN.md                  # Comprehensive course masterplan and roadmap
└── outputs/
    ├── figures/                       # S-curves, bar charts, Magic Quadrant (.png)
    ├── tables/                        # Clean indicator tables and rankings (.csv)
    └── sample_data.csv                # Minimal sample dataset (<100 rows)
```

---

## 5. Quickstart & Installation

### 5.1. Setup Environment
```bash
git clone https://github.com/MatteoAldovardi92/patent-analysis-humanoid-robotics.git
cd patent-analysis-humanoid-robotics

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 5.2. Run the Full Analysis Pipeline
You can execute the pipeline end-to-end (which automatically utilizes mock/sample data if running outside the EPO TIP cloud platform):

```bash
# 1. Clean and deduplicate patent families
python3 src/02_clean.py

# 2. Compute macro landscape dynamics & HHI
python3 src/03_landscape.py

# 3. Calculate Present Scores
python3 src/04_present_score.py

# 4. Calculate Future Scores
python3 src/05_future_score.py

# 5. Generate 2D Strategic Magic Quadrant
python3 src/06_magic_quadrant.py
```

All generated charts will be saved to `outputs/figures/` and metrics tables to `outputs/tables/`.

### 5.3. Run Unit Tests
To run the automated test suite on synthetic toy datasets with verified analytical solutions:
```bash
python3 -m unittest discover -s tests
# or with pytest
pytest tests/
```

---

## 6. Compliance, Copyright & Data Terms

* **EPO PATSTAT Database Terms:** The raw European Patent Office PATSTAT database is subject to EPO terms of use. In accordance with database rules and course guidelines (*"Do not commit bulk PATSTAT extracts; commit the queries, a small sample, and a data dictionary"*), this repository **does not contain bulk extracts of raw PATSTAT data**. All extraction queries are transparently documented as parameterized Jinja2 templates in `src/sql/`.
* **Academic Fair Use Disclaimer:** This project is an independent academic study conducted for the *Innovation Management* course at Politecnico di Torino. It is not commissioned, sponsored, or endorsed by Electrolux AB. Patent data analyzed is strictly derived from public patent disclosures published by international patent authorities.
* **Code License:** The code and pipeline architecture in this repository are released under the [MIT License](LICENSE).
