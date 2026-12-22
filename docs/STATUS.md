# Status | Exoplanet Finder v0.1

**Verified:** A complete local run from public Kepler Quarter 14 FITS and NASA archive labels through quality filtering, folding, training, held-out evaluation, and single-target scoring. No simulated observations were used in model training or evaluation.

- Initial eligible table: 3,152 catalog rows. Pilot attempted 240 period-bucket-matched stellar targets; 208 met availability and coverage checks (113 confirmed planets, 95 stellar-eclipse false positives).
- 124 training, 42 validation, 42 held-out targets; no KepID overlap. One signal each. Kepler-10 and Kepler-90 systems excluded from all three.
- CNN at 0.50: **34/42 right**. 22/23 confirmed planets recovered; 12/19 eclipses rejected. One missed planet and seven false alerts. This is 81.0% accuracy on this sample only.
- Comparison: regularized logistic regression gets 33/42 right at the same cutoff but ranks the set better (ROC-AUC **0.860** vs. **0.831** for the CNN; AP **0.883** vs. **0.838**). The always-planet accuracy baseline is 23/42. These differences on 42 stars do not establish a superior model.
- Showcase scores (not test-set statistics): Kepler-10 b 0.615; Kepler-90 i 0.744. Known catalog period/epoch supplied. Not probabilities or discoveries.
- Five unit tests passed, including finite-difference checks of filter and classifier gradients. The two direct example FITS and exact binned training snapshot are bundled to support local reproduction.

**Not implemented:** blind transit search, multi-quarter stacking, calibration, TESS transfer, an interactive dashboard. Expanded evaluation and a review of the seven eclipse errors are next. Keep this project separate from ORION.

## Agent foundation branch (December 17)
The offline catalog-to-evidence baseline is implemented and verified on the two bundled FITS observations, a recorded cache miss, and an ambiguous catalog host. Eleven tests passed (five original and six workflow tests). No changes to the CNN, datasets, or metrics. LLM routing remains proposed. See [replay and limits](AGENT-FOUNDATION.md).

## LLM tool-selection review branch (December 20)
**Implemented:** optional one-call Responses API router with read-only catalog lookup, known-event vetting and no-action outcomes. **Tested:** all 20 tests pass; the provider is mocked in the router tests, with real saved catalog and FITS replays for tool execution. **Not yet verified:** live LLM tool selection (no API key in the test environment). The fixed CLI, datasets, classifier and scores are unchanged. See [router checks](AGENT-ROUTER.md).

## Ollama review branch (December 20)
**Implemented:** optional Ollama provider over localhost, no OpenAI key or fallback, no classifier changes. **Tested:** all 25 tests passed, and two CLI cases passed over real loopback HTTP with a fixture server and the actual saved catalog. **Pending:** a real Ollama model run; the tagged Linux release download was too slow to complete in the cloud test. No model behavior is inferred from fixture results.

## Dashboard update (2026-12-21 UTC)

The interactive cached-data dashboard is implemented locally, superseding the older dashboard status above. See [dashboard handoff](OFFLINE-DASHBOARD.md). The live local-model test remains deferred.

## Experimental search (2026-12-22 UTC)
Implemented locally; 1/3 unseen planet signals and 3/3 eclipse signals recovered. 38 unit tests passed. See [blind search](BLIND-SEARCH.md) for boundaries and failure evidence.

## GitHub checkpoint
This review branch includes both dashboard modes, prior tool router, existing tests, six new MAST FITS, frozen evaluation and exact saved replay. The earlier dashboard-only replay layout was verified in desktop and phone-width Chrome (see EXOPLANET-BROWSER-VERIFICATION.md). New search replay worked in desktop Chrome; no physical iPhone test. Live Python search tested via HTTP. This checkpoint does not change main or the trained weights.

## Transit Lab
Approved visual redesign implemented locally; 38 Python tests passed and desktop/phone-width Chrome replay verified. Existing science and LLM status unchanged.

## Current checkpoint (December 22 UTC)
Transit Lab is the designated next development checkpoint on private branch `feature/transit-lab`. Previous discovery checkpoint `ac65ab9` and main remain intact. Live local-model inference is pending; timing recovery and classification limitations remain unchanged.

## Multi-quarter experiment (December 22 UTC)
Implemented and tested locally. Verified 151 real Q13–15 files; 48 new frozen hosts attempted, 43 eligible for known-event folds, 22 new training hosts. Fresh paired planet recovery 2/7→4/7, eclipse recovery 6/7→6/7. Old and retrained weights both 14/15 correct on identical unseen known-timing views; original ranks better. 44 Python tests and live local HTTP and browser replay checked. Earlier GitHub checkpoint feature/transit-lab remains unchanged. Full data archives preserved in private project documentation. See MULTIQUARTER.md.

Designated checkpoint: private feature/multi-quarter, based on the preserved Transit Lab commit 83c8696. Includes the runnable diagnostic FITS subset, complete prepared datasets and both models, exact raw acquisition manifest and restore script, benchmarks, replay, and documentation. All 151 raw observations independently archived in three private quarter ZIPs; do not treat all files as vendored in Git. Main unchanged.
