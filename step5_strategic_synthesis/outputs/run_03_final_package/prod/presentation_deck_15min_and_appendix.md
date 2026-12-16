# 15-Minute Board Presentation Deck & Technical Appendix Blueprint (`Lecture 29` Two-Tier Rule)

> **Mandatory Lecture 29 Rule:** Main presentation slides contain **zero raw mathematical formulas**. Present & Future Scores, correlation diagnostics, privacy/cost trade-offs, and entry modes are framed strictly in managerial business language; all equations and LOO robustness tables reside in the **Technical Appendix**.

## Part A — Main Managerial Deck (Slides 1-12, 15 Minutes)

1. **Slide 1 — Executive Thesis for Electrolux AB:** Why Humanoid Robotics matters now across Horizon 1 (Factories) & Horizon 2 (Homes).
2. **Slide 2 — Defining the Perimeter Rigorously (Step 0):** How we isolated genuine humanoid inventions and filtered quadruped/industrial-arm noise.
3. **Slide 3 — Sector Momentum & Maturity Map (Step 1):** Growth outpacing global patenting; hot vs. emerging mechatronic subfields.
4. **Slide 4 — Global Battlegrounds: Where Protection Is Sought vs. Invented (Step 1):** IP5 commercial markets vs. R&D talent hubs.
5. **Slide 5 — Shifting Technical Frontiers in Full-Text Claims & Abstracts (Step 1):** Transition from classical gait mechanics to visuomotor control & compliant hands.
6. **Slide 6 — Market Fragmentation & Wave of New Entrants (Step 2):** Pre-dominant-design structure (*de novo* startups vs. diversifying tech/auto giants).
7. **Slide 7 — Who Learns from Whom & European Robotics Clusters (Step 2):** Hidden upstream component specialists & hyper-local European R&D hubs.
8. **Slide 8 — Evaluating Today's Strongest Portfolios vs. Tomorrow's Pioneers (Steps 3-4):** Managerial meaning of *Ability to Execute* (Present Score) and *Completeness of Vision* (Future Score), and **why they diverge**.
9. **Slide 9 — The Humanoid Robotics Magic Quadrant (Step 4):** Leaders, Visionaries, Challengers, and Emerging Startup Watchlist.
10. **Slide 10 — External Forces (PEST) & Make-Buy-Ally Competence Roadmap (Step 5):** Leveraging Electrolux's safety, appliance, and service assets while avoiding the Winner's Curse.
11. **Slide 11 — Business Model & $e^3\text{value}$ Ecosystem Design (Step 5):** H1 Factory RaaS SLA & H2 Smart-Appliance Data-Flywheel protection.
12. **Slide 12 — Concrete M&A, CVC, JV & FTO Action Plan (Step 5):** Prioritized target shortlist, post-deal autonomy (*Preservation/Symbiosis*), and staged budget.

---

## Part B — Technical Appendix (Backup Slides A1-A6 for Q&A)

- **Appendix A1 — PATSTAT & EPAB Hygiene Ledger:** `ipr_type='PI'`, `appln_id < 900_000_000`, `EPC Art. 93` truncation, DOCDB family borrowing, `NUTS 2021` `EPSG:3035` validation.
- **Appendix A2 — Fractional Counting, SRTA & Relative Recency Formulas:** Equal CPC4 split ($1/K$), rescaled `TLS230` WIPO weights, $R = \frac{\sum w_i \cdot i}{n \sum w_i}$, `BERTopic` (`sbert-adapt-ub`, `UMAP(random_state=42)`, no `min_df`).
- **Appendix A3 — Entity Resolution (`PATSTAT_500` $P/R/F_1$) & 6 Concentration Metrics:** $CR_4, HH, 1/HH, CV, \text{Gini}, \text{Lotka } L$, Kendall's $\tau_b$.
- **Appendix A4 — Clarivate 4D Present Value Specification & LOO Sensitivity:** Ratio-to-Mean ($S^{\text{mean}}_f = 100 \sum w_k x_{f,k}/\bar{x}_k$) vs. RRF ($S^{\text{RRF}}_f = 100 \sum w_k \frac{c+1}{c+\text{pos}_{f,k}}$), `TLS231` `PG25` `NON-PAYMENT` filter, and LOO Spearman $r_s$ table.
- **Appendix A5 — Zero-Leakage *Ex Ante* Future Score & Legal Readability:** Global-PATSTAT Recombination Novelty (`NR`), HJT bias-corrected Originality, Claim 1 All-Elements breadth, SMOG & Coleman-Liau formulas, OLS/Logit elasticities, and ML PR-AUC / Lift@$K$ benchmark.
- **Appendix A6 — Quantitative $e^3\text{value}$ Surplus Equations:** Actor-level cash/data reciprocity $\Pi_i > 0 \;\forall i$.
