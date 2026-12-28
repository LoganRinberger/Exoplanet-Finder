# Decisions
- EXO-001 — User request: build an Exoplanet Finder inspired by Kepler transit vetting. Use publicly available **real NASA data**, not simulated training observations. This is a separate new project; ORION is unchanged.
- EXO-002 — First-build engineering choice, not a permanent constraint: vet already-detected events with a two-view 1D CNN, quality-filtered Q14 PDCSAP flux, and external archive labels. Separate stars across splits and reserve the Kepler-10 and Kepler-90 hosts entirely. Use all actual observations for training and evaluation. Unit tests may use tiny invented numeric fixtures to test the math only.
- EXO-003 — The proposed next stage adds a blind period search, multi-quarter preprocessing and a broader test population. No discovery or planet-confirmation claim has been approved.

- EXO-005 — Logan asked to resume Exoplanet Finder on December 17. First working branch uses an offline evidence-first baseline around the existing classifier. Engineering choice: keep archive disposition separate from scores, stop on ambiguous inputs or missing local data, and leave main unchanged. LLM routing and scientific expansion are proposed, not implemented.
- EXO-006 — Logan approved the tool-selection example on December 20. Engineering choice: one call, read-only tools, deterministic reports, and an explicit lookup-only override; keep the original vetting workflow and main intact. No blind search or classifier change in this scope.
- EXO-007 — Logan asked to try Ollama as a no-key provider. Add it as an option, keep OpenAI and the offline baseline available, and do not change the transit classifier or add conversational follow-ups in this scope.

- EXO-008 — Approved: prioritize the readable dashboard while deferring the computer connection and live local-model test. The dashboard runs without an LLM.

- EXO-009 — Approved: add timing-blind search of real Kepler stellar photometry, reusing CNN if useful. Candidate discovery is not confirmation; no training changes. See [blind search](BLIND-SEARCH.md).

- EXO-010 — Approved December 22 UTC: preserve the current dashboard and blind search in private GitHub; use separate review branch rather than main at Tars's discretion. Existing Ollama branch and main stay unchanged.

- EXO-011 — Approved 2026-12-22: replace dashboard presentation with Transit Lab layout and Signal Station charcoal/amber/violet palette. No scientific model or search changes.

- EXO-012 — Approved December 22 UTC: preserve the Transit Lab version as the new GitHub checkpoint. Keep the earlier blind-search checkpoint and main unchanged.

- EXO-013 — Approved December 22 UTC: expand real Kepler training observations, improve noise removal and add multi-quarter detection. Preserve Transit Lab and original weights; keep new retrieval/search/training evidence separate.

- EXO-014 — Approved December 22 UTC: preserve multi-quarter experiment as the new GitHub checkpoint; retain Transit Lab and main. Next experiment: consistent multi-quarter preprocessing and larger training cohort, separately evaluated.

- EXO-015 — Approved next experiment: train on substantially larger consistently detrended public multi-quarter data. Keep weights separate; do not promote using a held-out test alone. Preserve original and corrected splits and document demo overlap.

- EXO-016 — Approved December 22 UTC: add new real false-positive groups, physical diagnostic checks, validation-only cutoffs and explicit uncertain category. Train a second-stage model with preserved CNN; retain all prior weights and checkpoint.

- EXO-017 — Approved 2026-12-27: remove the API conversationalist/local LLM layer. Use CNN and deterministic scientific analyses with accessible, evidence-derived explanations; preserve optional precision checks and historical checkpoints, no new classification thresholds or model training. Target-pixel visual comparison remains the next proposed science feature.
- EXO-018 — Approved 2026-12-27: save the evidence-only checkpoint to private GitHub before starting an annotated real Kepler target-pixel visualization. Preserve earlier branches and main. Show changes and test results; wait for Logan's sign-off before pushing subsequent modifications. Routine project ZIP deliveries are discontinued unless explicitly requested (Emerald Reborn is the exception).

- EXO-019 — Logan signed off on the tested source verification visualization on 2026-12-27. Preserve it as a new private GitHub checkpoint on feature/source-verification, retaining feature/evidence-only and earlier checkpoints. No model or vetting-policy changes approved by this sign-off.

- EXO-020 — Approved December 27: independently cross-check archives and test official PRF source localization with sampling uncertainty. Experimental diagnostic separate from the benchmark; no policy promotion.
- EXO-021 — Approved December 27: conduct an independent timing-blind benchmark on a frozen cohort of previously unused observed Kepler hosts, keeping models and thresholds unchanged. Distinguish recovery, matched classification, aliases and unverified peaks.
- EXO-022 — Logan signed off on the completed independent benchmark on December 27. Publish the measured benchmark, visual report, code and exact sealed predictions in a new private feature/final-blind-benchmark checkpoint, preserving feature/source-verification and main. This approves the benchmark checkpoint, not a policy promotion or the separate PRF implementation.


## Windows release review
EXO-023 — Logan connected the Windows laptop for final testing on December 27. Two isolated copies of approved 59b4117; preserve raw frozen bytes. Three Windows test portability failures fixed without altering science. Final README and architecture review proposed; no main merge or push before sign-off.


## Approved release
EXO-024 — Approved final Windows-tested v1.0 review on December 27, 2026 EST; publish all reviewed changes, merge the approved branch into main, and make the repository public. Keep earlier checkpoints and frozen methodology unchanged.
