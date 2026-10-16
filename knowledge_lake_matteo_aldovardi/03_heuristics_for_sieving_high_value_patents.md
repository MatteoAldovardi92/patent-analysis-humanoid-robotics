# Heuristics for Sieving High-Value Patents in Patent Analytics

> **Context**: M.Sc. Data Science & Engineering — *Innovation Management* (Politecnico di Torino)  
> **Course Instructors**: Prof. Marco Cantamessa & Dott. Giacomo Masali  
> **Target Client**: Electrolux AB | **Domain**: Humanoid Robotics & Bipedal Systems  
> **Primary Data Engine**: EPO PATSTAT on Technology Intelligence Platform (TIP)  

---

## Executive Summary & Purpose

In patent analytics and technology intelligence, **patent counts are notoriously noisy and deceptive**:
- The vast majority of patents ($\approx 80\text{--}90\%$) possess near-zero private economic value, represent incremental defensive padding, or lapse prematurely due to non-payment of maintenance fees.
- Enterprise market value in high-tech sectors is heavily concentrated in a tiny fraction ($\approx 5\text{--}10\%$) of "breakthrough" or "crown jewel" patents.

This guide provides an end-to-end, econometrically grounded reference of the **heuristics, quality proxies, and database filtering rules** emphasized across lectures, lab sessions, and academic literature. It is structured specifically to enable AI agents and human analysts to rapidly sieve, rank, and extract high-probability valuable patents from massive PATSTAT corpora.

```mermaid
flowchart TD
    Raw["Raw Patent Corpus (PATSTAT / TIP)<br/>Thousands of noisy applications"] --> Step0["Data Sanitization & Deduplication<br/>(Family level, 2022 cutoff, space-trimming)"]
    Step0 --> Filter1["Macro Legal & Economic Filters<br/>• Family Size & Triadic filings (Cost commitment)<br/>• Renewal fee persistence (Survival)<br/>• Substantive Grant vs Abandonment"]
    Step0 --> Filter2["Impact & Network Filters<br/>• Cohort-normalized Forward Citations (Hall et al.)<br/>• Examiner X/Y Citations vs Applicant citations<br/>• Citation Graph Centrality (PageRank)"]
    Step0 --> Filter3["Strategic & Quality Stress Tests<br/>• Post-Grant Oppositions (EPO 9-month trial by fire)<br/>• Broad Independent Claims & FTO leverage<br/>• Non-Patent Literature (Science-linkage)"]
    Filter1 & Filter2 & Filter3 --> Gold["High-Probability 'Crown Jewel' Inventions<br/>Ready for Magic Quadrant & Valuation Scoring"]
```

---

## 1. Core Econometric & Legal Heuristics (The Quality Proxies)

### 1.1. Patent Family Size & International Geographic Breadth
* **The Mechanism:** Patent protection is strictly territorial. Securing protection across multiple national patent offices (e.g., USPTO, EPO, JPO, CNIPA) requires paying compounding translation fees, foreign attorney retainers, local filing charges, and annual maintenance fees per jurisdiction.
* **The Heuristic Rule:** 
  $$\text{Family Size} = |\text{Unique Patent Authorities in DOCDB Family}|$$
  - **Size = 1:** Local filing only. High probability of low commercial expectation or purely defensive/regulatory compliance filing.
  - **Size } \ge 3\text{--}4:** Strong indicator that the applicant anticipates cross-border commercial exploitation, export markets, or significant international licensing revenues.
  - **Triadic Families:** Inventions protected simultaneously at the **EPO (Europe), USPTO (United States), and JPO (Japan)** represent the gold standard in econometric literature (OECD, Squicciarini et al., 2013) for high-value technologies.
* **The PCT Route (`WO` Filings) Heuristic:**
  - Filings via the Patent Cooperation Treaty (PCT) grant the applicant **30 months** from priority to enter national phases (compared to $< 20$ months under regional EPC).
  - Applicants use the PCT route to *buy time* to test market demand, raise venture funding, or negotiate licensing agreements before committing major capital. A high proportion of PCT applications in a portfolio indicates deliberate, global commercialization strategy.

---

### 1.2. Cohort-Normalized Forward Citations (Technological Impact)
* **The Mechanism:** Forward citations quantify how frequently subsequent inventors and patent examiners cite a patent as relevant prior art. Foundational inventions force subsequent technological trajectories to build upon or work around them.
* **The Critical Traps:**
  1. **Age Bias (Truncation):** A patent filed in 2005 has had 20 years to accumulate citations; a breakthrough filed in 2021 has had only a few years.
  2. **Disciplinary Citation Intensity:** Mechanical engineering typically has lower baseline citation densities than biotechnology or computer software.
* **The Heuristic Formulation (Hall, Jaffe, & Trajtenberg, 2001):**
  Never use raw forward citation counts. Always normalize against the citation benchmark of patents within the identical priority year $t$ and technological subclass $c$:
  $$C_{\text{norm}}(p) = \frac{C_p}{\bar{C}_{t, c}}$$
  Where $\bar{C}_{t, c}$ is the mean forward citations for all patents in priority cohort $(t, c)$.
* **Sieving Rule:**
  - $C_{\text{norm}}(p) \ge 3.0$: Highly influential invention (top percentile of its technological generation).
  - $C_{\text{norm}}(p) \approx 1.0$: Baseline technological progress.
  - $C_{\text{norm}}(p) < 0.2$: Incremental or overlooked invention.

---

### 1.3. Examiner Citations vs. Applicant Citations ($X, Y, A$ Codes)
* **The Lecture Insight:** Patent citations in European and international search reports originate from two distinct sources:
  1. *Applicant citations:* Documents declared by the company's patent attorney (often biased towards self-citations or exhaustive lists to satisfy duty of disclosure).
  2. *Examiner citations:* Injected by the Ph.D. patent examiner during the official prior art search.
* **The Search Report Letter Code Heuristics:**
  - **$X$ Code Citation:** The cited document, **taken completely on its own**, destroys the novelty or inventive step of the later application. 
    - *Heuristic:* If Patent $A$ is cited as an **$X$ reference** against dozens of subsequent competitor applications, Patent $A$ is a **foundational technological bottleneck** that actively blocks competitors from patenting in that space.
  - **$Y$ Code Citation:** The cited document destroys inventive step when **combined with another document**. Indicates high relevance for cumulative architectural combinations.
  - **$A$ Code Citation:** General technological background; not legally threatening.
* **Sieving Rule:** Prioritize patents that frequently appear as **$X$ or $Y$ examiner-added citations** against rival firms.

---

### 1.4. Grant Status & Examination Attrition (Examiner Vetting)
* **The Mechanism:** Patent offices subject applications to substantive examination by domain-specialized examiners (typically holding doctorates in the specific field). A granted patent has survived rigorous verification of novelty and non-obviousness.
* **The Heuristic Rule:**
  - **Granted (`appln_auth` grant event):** The patent survived examination and possesses enforceable legal claims.
  - **Withdrawn / Abandoned Post-Search:** Approximately 18 months after priority, applicants receive their official Search Report. If the search report reveals multiple blocking $X$ citations, rational applicants **abandon or withdraw** their application rather than pay the expensive substantive examination fee.
  - **The Grant Success Ratio Metric (Guellec & van Pottelsberghe, 2000):**
    $$\text{SuccessRate}(f) = \frac{\text{Granted Applications}(f)}{\text{Total Applications}(f)}$$
    *Achtung on Cohort Maturity:* Substantive examination takes **3 to 5 years**. Do **not** penalize recent applications ($< 4$ years old) for not being granted yet. Calculate the grant ratio only on cohorts that have had sufficient maturation time.

---

### 1.5. Renewal Fee Persistence & Survival Curve (Annuities)
* **The Mechanism:** To keep a patent in force over its 20-year statutory lifespan, the patentee must pay periodic maintenance/renewal fees (annuities) to national patent offices. These fees increase exponentially over time.
* **The Heuristic Rule:**
  - If a patent ceases to generate commercial revenue, justify licensing fees, or block a direct competitor, the company stops paying annuities, causing the patent to **lapse into the public domain**.
  - Over $50\%$ of granted patents are allowed to lapse before reaching year 10.
  - A patent actively maintained into **Years 8, 12, or 16+** is empirical proof that the owner's management and financial accountants have continuously evaluated the asset and verified its positive economic or defensive value.

---

### 1.6. Post-Grant Opposition & Litigation (Adversarial Validation)
* **The Lecture Insight:** At the European Patent Office (EPO), third parties have a strict **9-month window** post-grant to lodge a formal opposition.
* **The Dual-Nature of Oppositions:**
  Patents that face opposition are either:
  1. *Very bad patents:* Granted in error due to examiner oversight; competitors move quickly to invalidate them.
  2. *Extremely valuable patents ("Crown Jewels"):* High-profit inventions that "scare people in the industry." Rivals spend tens of thousands of euros in legal retainers to narrow or break the patent's claims because it blocks their Freedom-to-Operate (FTO).
* **The "Trial by Fire" Heuristic:**
  If a patent was opposed by competitors at the EPO and **survived** (either fully upheld or maintained with minor claim amendments), it is one of the strongest, most economically valuable, and legally defensible patents in existence.

---

### 1.7. Claims Scope: Independent vs. Dependent Claims
* **The Mechanism:** The claims section constitutes the sole legally enforceable perimeter of the patent. In court proceedings and licensing disputes, judges interpret the text of the claims—not the abstract or marketing descriptions.
* **The Heuristic Rule:**
  - **Independent Claims:** Stand alone without referencing preceding claims. They define the broadest legal monopoly perimeter. Fewer words and broader phrasing in Independent Claim 1 indicate wide defensive coverage.
  - **Total Number of Claims:** Correlates with patent value, legal expenditure, and patentee sophistication. A high claim count provides multiple fallback layers if primary claims are challenged during litigation.

---

### 1.8. Non-Patent Literature (NPL) Citations (Science-Linkage)
* **The Mechanism:** Citing scientific peer-reviewed papers (IEEE, Nature, ACM, arXiv) rather than only existing patents.
* **The Heuristic Rule:**
  - High NPL count indicates that the invention is closely anchored to the **basic science frontier** and university research.
  - In deep-tech and emerging robotics (e.g. reinforcement learning locomotion, novel soft actuators), high NPL citations signal disruptive, radical inventions rather than routine incremental machine shop improvements.

---

### 1.9. Generality & Originality Indexes (Knowledge Spillovers)
Formulated by Trajtenberg, Henderson, & Jaffe (1997) and standardized by OECD (Squicciarini et al., 2013):

1. **Originality Index (Backward Citation Diversity):**
   $$Originality_i = 1 - \sum_{j=1}^J s_{ij}^2$$
   Where $s_{ij}$ is the share of backward citations made by patent $i$ that belong to technological class $j$.
   *High Originality:* The invention synthesizes ideas across diverse scientific disciplines (e.g., combining biomechanics, electrical actuators, and computer vision).

2. **Generality Index (Forward Citation Diversity):**
   $$Generality_i = 1 - \sum_{k=1}^K s_{ik}^2$$
   Where $s_{ik}$ is the share of forward citations received by patent $i$ that belong to technological class $k$.
   *High Generality:* The patent serves as a foundational platform technology adopted across completely unrelated industries (e.g., a humanoid balancing algorithm applied to industrial cranes and aerospace landing gear).

---

## 2. Practical PATSTAT / TIP Database Implementation Rules

When applying these heuristics to the PATSTAT relational database on the Technology Intelligence Platform (TIP), enforce these concrete data engineering rules:

| Rule / Issue | Database Field & Table | Pitfall / Trap | Correct Implementation / Heuristic |
| :--- | :--- | :--- | :--- |
| **Unit of Analysis** | `docdb_family_id`<br/>(`tls201_appln`) | Counting applications inflates numbers for multi-country filings (e.g. 1 invention filed in 15 offices = 15 applications). | **Always group by `docdb_family_id`**. Treat the simple DOCDB family as the single unit of technological invention. |
| **Time Anchoring** | `earliest_filing_year`<br/>(`tls201_appln`) | Publication date lags filing by 18+ months; local filing date obscures original invention date. | **Anchor all time series to `earliest_filing_year`** (the true priority timestamp when invention occurred). |
| **18-Month Truncation** | Filing dates $> 2022$<br/>(`tls201_appln`) | Recent years appear to show technological collapse due to 18-month publication lag + EPO ingestion delay. | **Apply hard cutoff at 2022** for historical trends and volume metrics. Flag recent years as incomplete. |
| **Applicant Filtering** | `applt_seq_nr`<br/>(`tls207_pers_appln`) | Mixing up inventors and assignees corrupts firm-level ownership portfolios. | **Filter `applt_seq_nr > 0`** for corporate assignees ($> 99\%$ companies). Use `applt_seq_nr = 0 AND invt_seq_nr > 0` for inventors. |
| **Name Disambiguation** | `person_name` vs `psn_name`<br/>(`tls206_person`) | Large firms (e.g. Samsung, Honda, Sony) have thousands of spelling typos and subsidiary variations. | **Use harmonized identifiers (`psn_name` / `han_id`)**, complemented by custom regex mapping for key robotics players. |
| **CPC Space Padding** | `cpc_class_symbol`<br/>(`tls224_appln_cpc`) | CPC symbols in PATSTAT are fixed-width and space-padded (e.g. `'B25J   9/0006'`). | **Always `TRIM()` or replace spaces** when writing SQL join / `LIKE` conditions (`REPLACE(cpc_class_symbol, ' ', '')`). |
| **Unknown Countries** | `person_ctry_code`<br/>(`tls206_person`) | Empty strings `''` and `NULL` represent unknown origins and distort geographic distributions. | **Filter `person_ctry_code IS NOT NULL AND person_ctry_code != ''`** before computing national shares. |
| **Fractional Counting** | Cross-firm & cross-class joins | Co-patented inventions or multi-class patents multiply row counts during SQL joins. | **Apply fractional weights**: If a family has 2 applicants and 4 classes, each receives its proportional fraction ($1/2$, $1/4$). |

---

## 3. High-Recall vs. High-Precision Query Sieving for Humanoid Robotics

In emerging fields like **Humanoid Robotics**, patent offices do not provide a single, dedicated classification code. Simple keyword searches miss synonyms, while broad robotics codes include millions of irrelevant industrial factory arms.

```mermaid
flowchart LR
    subgraph BroadCPC["Broad Robotics CPC Codes"]
        C1["B25J 9/00 (Manipulators)"]
        C2["B25J 11/00 (Specialized/Service)"]
        C3["B62D 57/032 (Walking & Bipedal)"]
        C4["B25J 9/0006 (Exoskeletons & Morphological)"]
    end

    subgraph SemanticFilter["Keyword Dictionaries (Title & Abstract)"]
        K1["'humanoid' OR 'bipedal'"]
        K2["'degrees of freedom' OR 'actuator'"]
        K3["'end effector' OR 'dexterous manipulation'"]
        K4["'locomotion' OR 'balance control'"]
    end

    subgraph QualityCheck["Quality Control Audit"]
        A1["Sample 100 Random DOCDB Families"]
        A2["Manually inspect precision"]
        A3["Filter false positives (e.g., auto welding arms)"]
    end

    BroadCPC --> SemanticFilter
    SemanticFilter --> QualityCheck
```

### The 100-Sample Verification Protocol (Prof. Cantamessa's Rule)
Before locking in the final dataset for the Magic Quadrant:
1. Extract a preliminary candidate dataset combining targeted CPC classes and keywords.
2. Draw a **random stratified sample of 100 DOCDB patent families**.
3. Manually inspect titles and abstracts to compute the **Precision Rate**:
   $$\text{Precision} = \frac{\text{True Humanoid / Bipedal Patents}}{100}$$
4. If precision is below $80\%$, refine negative keyword filters (e.g. excluding dedicated automotive spot-welding machine tools or semiconductor wafer transfer arms).

---

## 4. Multi-Criteria Patent Scoring Matrix

To sieve and rank patents within a portfolio, combine these heuristics into a single **Composite Patent Quality Score ($PQS$)**:

$$PQS(p) = w_1 \cdot \widetilde{C}_{\text{norm}}(p) + w_2 \cdot \widetilde{\text{FamilySize}}(p) + w_3 \cdot \mathbb{I}_{\text{Grant}}(p) + w_4 \cdot \mathbb{I}_{\text{Opposed\&Surv}}(p) + w_5 \cdot \widetilde{NPL}(p)$$

| Indicator Dimension | PATSTAT Source Tables | Weight ($w_i$) | Rationale |
| :--- | :--- | :---: | :--- |
| **Normalized Citations ($\widetilde{C}_{\text{norm}}$)** | `tls212_citation`, `tls201_appln` | $0.35$ | Primary proxy for direct technological impact and industry lock-in. |
| **Family Size ($\widetilde{\text{FamilySize}}$)** | `tls201_appln` (`COUNT(DISTINCT appln_auth)`) | $0.25$ | Empirical proxy for applicant's private commercial market expectation. |
| **Examiner Grant ($\mathbb{I}_{\text{Grant}}$)** | `tls201_appln`, legal status tables | $0.15$ | Validated statutory novelty and inventive step by technical examiner. |
| **Opposition Survival ($\mathbb{I}_{\text{Opposed\&Surv}}$)** | `tls231_inpadoc_legal_event` | $0.15$ | Binary boost ($+1.0$) if challenged by competitors and legally maintained. |
| **Science-Linkage ($\widetilde{NPL}$)** | `tls212_citation` (`citn_id` linking NPL) | $0.10$ | Proximity to scientific frontier and breakthrough potential. |

*(All continuous indicators are normalized via min-max or percentile ranking $\widetilde{X} \in [0, 1]$ within the target technology domain).*

---

## 5. Strategic Framing for Electrolux AB

When translating high-value patents into strategic recommendations for Electrolux:

1. **Horizon 1 — Industrial Automation & Assembly Line Ergonomics:**
   - Focus on patents with high scores in **dexterous manipulation, modular compliant grippers, and human-safe torque-controlled actuators**.
   - *Strategic Action:* Partnerships or licensing to upgrade appliance manufacturing lines without bearing full R&D development risk.
2. **Horizon 2 — Smart Domestic Living & Elder Care:**
   - Focus on patents with high scores in **bipedal balance recovery, dynamic indoor navigation, and intuitive human-robot interaction (HRI)**.
   - *Strategic Action:* Targeted **M&A of nimble Visionary startups** (high Future Score, moderate portfolio size) holding unencumbered foundational claims before tech giants lock up the domestic robotics space.
