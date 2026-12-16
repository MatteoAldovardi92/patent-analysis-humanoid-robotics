# Source Modules (`src/`)

This package starts clean for the greenfield **Step 0 $\to$ Step 5** rebuild (`step3/` Present Valuation, `step4/` Future Scoring & Magic Quadrant, `step5/` Strategic Synthesis) on the **EPO Technology Intelligence Platform (TIP)**.

## Implementation Rules

1. **Query via EPO TIP Official Clients:** Use `epo.tipdata.patstat.PatstatClient` (SQLAlchemy ORM models `TLS201_APPLN`..`TLS231_INPADOC_LEGAL_EVENT`) and `epo.tipdata.epab.EPABClient`.
2. **Mandatory SQL Hygiene:**
   - Exclude dummy applications (`TLS201_APPLN.appln_id < 900_000_000`) and unknown date sentinels (`earliest_filing_year < 9999`).
   - Filter to Patents of Invention (`TLS201_APPLN.ipr_type == "PI"`).
   - Strip internal CPC padding spaces via `func.replace(TLS224_APPLN_CPC.cpc_class_symbol, " ", "")`.
   - Use `.outerjoin(...)` when querying `TLS202_APPLN_TITLE` / `TLS203_APPLN_ABSTR` and propagate matched `docdb_family_id`s across all family members.
   - Separate applicants (`applt_seq_nr > 0`) from inventors (`invt_seq_nr > 0`) in `TLS207_PERS_APPLN`.
3. **NLP & Valuation:** Keep raw natural English text for `graziasveva93/sbert-adapt-ub` (`384`-dim, `max_seq_length=512`, $L_2$-normalized) and implement the Clarivate 4D Present Value Score (`mean` & `rrf` + LOO sensitivity audit) cleanly without hardcoded mock constants.
