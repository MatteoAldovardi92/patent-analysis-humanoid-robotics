### 1. Diagnosis: Why Your Current YAML is "Unusable" and How to Fix It

  In 03_unsupervised_taxonomy_and_keyword_discovery.ipynb (cells 23–26), the
  script extracted 31 candidate Main Groups from a Lens export
  (ranking.most_common()), read the official EPO title files (cpc-section-
  *.txt), and appended every single official subgroup under each group into
  cpc_taxonomy[clean_group]["subgroups"].

#### Why it feels unusable

  1. Unfiltered Code Dump: Main groups like B25J 9/00 (programme-controlled
  manipulators), G06F 40/00 (text processing), or G10L 15/00 (speech
  recognition) contain hundreds of deep subgroups. Dumping all of them
  creates thousands of lines of raw text containing spray-painting nozzles,
  industrial welding arms, car cruise controls, and telecom codecs.
  2. Missing Operational Metadata: A patent taxonomy YAML cannot just be a
  copy of the official CPC dictionary. To be actionable in Step 0 and Step 1,
  it must specify:
      • Retrieval Tiers: Which codes are intrinsically humanoid vs. which are
      generic robotics requiring keyword intersections.
      • Pruning Rules: Which specific subgroups must be explicitly excluded.
      • WIPO Concordance: Which macroeconomic sector each technology belongs
      to.

#### How to Improve the YAML Architecture

  Instead of dumping raw strings, structure the YAML into Mechatronic Pillars
  with explicit query operationalization:
    sector_name: "Humanoid Robotics & Bipedal Systems"
    pillars:
      bipedal_locomotion:
        wipo_field_nr: 32           # Transport
        wipo_field: "Transport"
        tier_1_unconditional:       # Intrinsic bipedal codes (No keywords
        needed)
          - symbol: "B62D 57/032"
            description: "Two-legged stepping vehicles / dynamic bipedal
            gait"
        tier_2_conditional:         # Broader codes requiring humanoid
        keywords
          - symbol: "B62D 57/02"
            description: "Articulated stepping members"
            required_keywords: ["biped*", "humanoid*", "two-legged", "dynamic
            walking"]
        prune_subgroups:            # Explicitly excluded noise
          - symbol: "B62D 57/024"   # Climbing / vacuum crawlers

      manipulation_and_kinematics:
        wipo_field_nr: 25           # Handling
        wipo_field: "Handling"
        tier_1_unconditional:
          - symbol: "B25J 9/0006"   # Humanoid morphology robots
        tier_2_conditional:
          - symbol: "B25J 9/16"     # Control systems (huge noise if
          unconditioned!)
            required_keywords: ["whole-body control", "zero moment point",
            "ZMP", "bimanual"]
  ──────

### 2. Did You Guess the Level of Aggregation You Need?

  In patent intelligence, the required level of aggregation depends strictly
  on the phase of the pipeline:

  │ Diagram exceeds terminal width (196 > 79 cols)
  │ Displayed as code block. Widen terminal to view inline.
    flowchart TD
        subgraph Step 0: Retrieval & Delimitation
            A["Deep Subgroups (2-dot / Level 2)<br/><code>B62D 57/032</code>,
            <code>B25J 9/0006</code>"]
            B["Main Groups + Keyword Intersections<br/><code>B25J 9/16</code>
            ∩ 'ZMP' / 'bipedal'"]
        end
        subgraph Step 1: Econometric & Strategic Landscape
            C["Main Groups (4-digit)<br/><code>B25J 9/00</code>, <code>B62D
            57/00</code>"]
            D["WIPO 35 Technological Fields<br/>Handling, Control, Computer
            Tech"]
            E["Fractional Counting: <code>w = 1 / K</code>"]
        end
        A --> C
        B --> C
        C --> D
        D --> E

  • For Step 0 (Retrieval & Filtering): Main Group is too broad, but Subgroup
  alone is too narrow.
      • If you query PATSTAT at the Main Group level (B25J 9/00 or G05D 1/00),
      precision collapses below 10% because you pull in every 6-axis
      automotive assembly arm and autonomous highway vehicle.
      • If you query only at specific Subgroups (B62D 57/032), recall
      collapses because patent attorneys deliberately file under broader
      parent codes to obfuscate claims.
      • The Solution: Use Subgroups for Tier 1 (unconditional), and Main
      Groups ∩ Lexical Anchors for Tier 2.
  • For Step 1 (Reporting, Trends, and Econometrics): You MUST aggregate to
  Main Groups or WIPO 35 Fields.
      • Reporting metrics (such as Herfindahl-Hirschman Index HHI, Revealed
      Technological Advantage RTA, or Compound Annual Growth Rate CAGR) at
      the deep subgroup level causes severe statistical noise due to
      excessive categories with 1–2 patents each.
  ──────

### 3. How Can You Add the WIPO Sector?

  The WIPO 35 Technology Fields concordance (developed by Ulrich Schmoch /
  Fraunhofer ISI) aggregates all IPC/CPC classification symbols into 5 Macro
  Sectors (Electrical Engineering, Instruments, Chemistry, Mechanical
  Engineering, Other) and 35 Technology Fields.
  You do not need to map thousands of CPC codes by hand. You have two
  sanctioned routes:

#### A. In SQL / PATSTAT (The Standard Econometric Route)

  PATSTAT pre-computes this exact concordance for every single patent
  application:
  • TLS230_APPLN_TECHN_FIELD: Contains techn_field_nr (1 … 35) and pre-
  calculated fractional weight (∑ w = 1.0 per application).
  • TLS901_TECHN_FIELD_IPC: Master lookup table with techn_sector (the 5
  sectors) and techn_field (the 35 fields).

  When querying your cohort on TIP/PATSTAT:
    SELECT
        t201.docdb_family_id,
        t901.techn_sector,      -- e.g., 'Mechanical engineering'
        t901.techn_field,       -- e.g., 'Handling', 'Control', 'Transport'
        SUM(t230.weight) AS fractional_families
    FROM TLS201_APPLN t201
    JOIN TLS230_APPLN_TECHN_FIELD t230 ON t201.appln_id = t230.appln_id
    JOIN TLS901_TECHN_FIELD_IPC t901 ON t230.techn_field_nr =
    t901.techn_field_nr
    WHERE t201.appln_id IN (<your_step0_cohort>)
    GROUP BY t201.docdb_family_id, t901.techn_sector, t901.techn_field;

#### B. In Your YAML Taxonomy (For Conceptual Labeling)

  Assign each mechatronic pillar to its canonical WIPO sector and field:

  • B25J (Manipulators, Exoskeletons, Grippers): Sector: Mechanical
  Engineering → Field 25 (Handling).
  • B62D 57/00 (Walking/Stepping Vehicles): Sector: Mechanical Engineering →
  Field 32 (Transport).
  • G05D 1/00 (Autonomous Navigation, SLAM): Sector: Instruments → Field 12
  (Control).
  • G06N 3/00, G06V 10/00 (Embodied AI, Neural Networks, Vision): Sector:
  Electrical Engineering → Field 6 (Computer technology).
  • B25J 13/08 (Sensory Controls, E-Skin, Force/Torque): Sector: Instruments
  → Field 10 (Measurement).
  ──────

### 4. A Specific Tech is at Level of Subgroup? Then Why Are CPCs "Too

  Detailed"?
  Yes, a specific mechanical or algorithmic implementation lives at the
  Subgroup level (e.g., B25J 9/1615 is specifically balance control / ZMP,
  and B62D 57/032 is specifically bipedal stepping).

  When your professor (Prof. Ascione / Prof. Raiteri) cautioned that "CPCs
  are too detailed", they were referring to four well-documented hazards in
  patent landscaping and econometrics:

#### 1. The Dimensionality & Sparsity Trap

  The CPC hierarchy has over 250,000 distinct classification symbols
  (compared to ~70,000 in the IPC). If an analyst attempts to run econometric
  regressions, sector shares, or trend matrices at the deep subgroup level:
  • The data shatters into thousands of micro-bins with 1, 2, or 3 patent
  families each.
  • The empirical variance explodes (Var(p̂) = p(1 - p)/n), rendering
  statistical tests powerless and market share visualizations unreadable.

#### 2. Examiner Discrepancy & Inter-Office Subjectivity

  Patents are classified by human examiners at different patent offices (EPO,
  USPTO, CNIPA, JPO):
  • While examiners generally agree on the Main Group (B25J 9/00), the choice
  among deep 3-dot to 6-dot subgroups is highly subjective.
  • One examiner reading a patent on humanoid balance recovery may assign it
  to B62D 57/032 (legged vehicle), another to B25J 9/1615 (programme control:
  balance), and a third to G05D 1/02 (autonomous navigation).
  • If your search or analysis depends on a single narrow subgroup, you
  suffer massive omission bias (false negatives) due to examiner
  arbitrariness.

#### 3. Cross-Classification Multiplication

  In modern technologies, a single patent family f is routinely tagged with
  15 to 30 distinct CPC subgroups by examiners aiming for exhaustive
  coverage.
  • If you join tables at the subgroup level without fractional weighting,
  you duplicate that patent family 30 times in your SQL result set (PATSTAT
  Relational Join Multiplication).

#### 4. Classification Lag vs. Technological Frontier

  Administrative classification committees update the CPC system with years
  of lag. Breakthrough technologies (e.g., end-to-end diffusion policies for
  humanoid manipulation or visuomotor transformers) do not have a dedicated
  2026 CPC subgroup. They are filed under broad legacy codes (like B25J 9/16
  or G06N 3/08). If you insist on looking only for hyper-specific subgroups,
  you systematically miss the newest wave of innovation.
  ──────

### Summary Recommendation for Your Project

  1. Prune your YAML: Reduce the 31 raw groups to the 8 core groups / 5
  mechatronic pillars defined in cpc_taxonomy.yaml.
  2. Enforce Tiering: In each group, separate Tier 1 (Unconditional Humanoid
  Subgroups) from Tier 2 (Broad Robotics Subgroups requiring Keyword
  Intersections).
  3. Use the Funnel:
      • Use Subgroups + Keywords in Step 0 to retrieve a clean, high-
      precision (≥ 80%) dataset.
      • Aggregate up to Main Groups and WIPO 35 Fields (using TLS230  
      fractional weights) in Step 1 to analyze market growth, RTA, and
      competitive maturity.
