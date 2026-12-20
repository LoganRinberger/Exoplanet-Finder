# Changelog
- 2026-12-15 UTC • v0.1: Built the public-data Kepler pilot, period-matched and separated by star. Released the local code bundle, prepared arrays, NumPy 1D CNN weights, split manifest, results, exact example sources and visual checks. No GitHub repository has been created or updated.

## December 17, 2026 — agent foundation branch
- Added offline catalog resolution, known-event evidence/scoring, trace and explicit stop states.
- Tested two observed light curves, a cache miss, an ambiguous host, a missing model and an unknown target. All 11 tests passed.

## December 20, 2026 — tool-selection review branch
- Added optional OpenAI function routing for lookup, known-event vetting or no action. Kept stage traces and exact evidence in Python output.
- Added nine offline tests (20 total passed). The live model was not called; training, weights and baseline CLI were not changed.

## December 20, 2026 — Ollama review branch
- Added an optional no-key local Ollama backend for the same read-only tools.
- Added five tests and verified two CLI paths against a loopback fixture. Live inference not yet verified.
