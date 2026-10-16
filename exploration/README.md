# Exploration & Draft Notebooks

This directory is a dedicated experimental sandbox on `matteo_branch`. 

### Purpose
- **Interactive Prototyping:** Run ad-hoc queries, test hypotheses, and visualize intermediate results.
- **PATSTAT Learning:** Experiment with the EPO TIP database (`epo.tipdata.patstat`) in both `TEST` and `PROD` environments.
- **Step 0 Iteration:** Refine CPC codes and keyword combinations for Humanoid Robotics before baking them into `config/sector.yaml` and `src/`.

### Guidelines
- **Not for Production Pipelines:** Production scripts live under `src/` and automated tests live under `tests/`.
- **Git Hygiene:** Clear notebook outputs (`Kernel -> Restart & Clear All Outputs`) before committing large datasets to keep diffs fast and lightweight.
