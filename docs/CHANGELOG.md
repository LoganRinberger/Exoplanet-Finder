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

- 2026-12-21 UTC: Implemented local dashboard and portable replay. No model, data, GitHub branch, or deployed service changes. See [dashboard handoff](OFFLINE-DASHBOARD.md).

- 2026-12-22 UTC: Implemented offline search, six new real Q14 FITS, frozen evaluation, dashboard mode, and replay. See [blind search](BLIND-SEARCH.md).

## December 22, 2026 — discovery review checkpoint
- Preserve dashboard and timing-blind search, eight actual FITS observations, portable replay, screenshot, 38-test output, HTTP checks, and six-star frozen evaluation.
- Preserve previous agent/router/Ollama documentation and existing trained model; no live LLM or new discovery claims. Main stays unchanged.

- 2026-12-22 UTC: implemented Transit Lab responsive workspace, candidate inspector, known-signal and evaluation tabs. Existing analysis and replay results unchanged. See [Transit Lab](TRANSIT-LAB.md).

- 2026-12-22 UTC: Transit Lab checkpoint includes approved design, actual browser renders, standalone replay, test evidence and current project documentation. Previous discovery checkpoint retained.

- 2026-12-22 UTC: multi-quarter search experiment, frozen new 48-host cohort, Q13–15 public FITS acquisition and separate CNN retraining; 44 automated tests passed. Old Q14/search and known vetting remain available.

- 2026-12-22 UTC: consistently processed training experiment, 647 verified files for 244 frozen hosts, fresh held-out evaluation, demo overlap integrity finding and corrective rerun. Experimental weights remain opt-in; current default unchanged.

- 2026-12-22 UTC: new precision vetting experiment using 144 fresh host IDs and 384 verified FITS, learned hybrid model, independent cutoff calibration, blind audit and optional dashboard verdicts; 56 tests passed. Strict policy unpromoted.

- 2026-12-27: removed active LLM router and its provider-specific test files; added contextual explanations and Field guide to Transit Lab. Preserved science, prior models and results, and historical checkpoints.

- 2026-12-27: Logan signed off on the evidence-only checkpoint; next approved work is annotated target-pixel visualization. No routine ZIP deliveries; review subsequent changes before pushing.
- 2026-12-27: Verified private evidence-only checkpoint 06e4462c. Implemented Source verification with actual before/during/after/difference camera pixels, explicit measured/missing states and explanations. Added retrieval/restoration, source calculation, replay, regression checks and comparison figure. Logan signed off December 27; preserve on private feature/source-verification checkpoint.

- 2026-12-27: Completed and approved the 34-host independent timing-blind benchmark, including frozen method and cohort, hashed original predictions, reference scoring, observation manifest, tests, standalone visual report and exact archive restoration. 10/12 planet timings recovered; hybrid 9/10 matched positives and 1/13 matched negative false alerts. No production dashboard or scientific model changes. Separate review branch; preserve main.


## Windows release review
December 27 Windows verification: explicit UTF-8 test reader, copy FITS rather than symlink test fixture, byte-preserving Git attributes proposed. Exact original replay and genuine fresh Windows search reproduced approved results. Final README, architecture and verification evidence added in review copy; no science changes.


## Approved release
December 27 EST: approved v1.0 release and Windows compatibility fixes; update installation links for Main, retain exact science evidence. Redact private Windows home-directory prefixes from public test logs only.
