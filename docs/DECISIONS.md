# Decisions
- EXO-001 — User request: build an Exoplanet Finder inspired by Kepler transit vetting. Use publicly available **real NASA data**, not simulated training observations. This is a separate new project; ORION is unchanged.
- EXO-002 — First-build engineering choice, not a permanent constraint: vet already-detected events with a two-view 1D CNN, quality-filtered Q14 PDCSAP flux, and external archive labels. Separate stars across splits and reserve the Kepler-10 and Kepler-90 hosts entirely. Use all actual observations for training and evaluation. Unit tests may use tiny invented numeric fixtures to test the math only.
- EXO-003 — The proposed next stage adds a blind period search, multi-quarter preprocessing and a broader test population. No discovery or planet-confirmation claim has been approved.

- EXO-005 — Logan asked to resume Exoplanet Finder on December 17. First working branch uses an offline evidence-first baseline around the existing classifier. Engineering choice: keep archive disposition separate from scores, stop on ambiguous inputs or missing local data, and leave main unchanged. LLM routing and scientific expansion are proposed, not implemented.
