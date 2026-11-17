# Exploration & Prototyping Workspace (`exploration/`)

Use this directory for rapid EPO TIP (`TEST` $\to$ `PROD`) prototyping notebooks across Steps 0–4 before promoting clean, tested functions into `src/`.

## Guidelines
- **Prototype on `env="TEST"` first**, then validate final cohort counts and embeddings on `env="PROD"`.
- **Keep raw PATSTAT/EPAB extracts out of Git** (only commit clean notebooks/scripts and compact verified summaries).
- **Clear heavy binary outputs** before committing notebooks.
