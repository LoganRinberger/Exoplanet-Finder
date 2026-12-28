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
Implemented and tested locally, not pushed. Verified 151 real Q13–15 files; 48 new frozen hosts attempted, 43 eligible for known-event folds, 22 new training hosts. Fresh paired planet recovery 2/7→4/7, eclipse recovery 6/7→6/7. Old and retrained weights both 14/15 correct on identical unseen known-timing views; original ranks better. 44 Python tests and live local HTTP and browser replay checked. Earlier GitHub checkpoint feature/transit-lab remains unchanged. Full data archives preserved in private project documentation. See MULTIQUARTER.md.

## Consistent-model experiment (December 22 UTC)
Private GitHub checkpoint feature/multi-quarter f40f2e3 verified. Subsequent consistent-model experiment locally implemented; 183 eligible training hosts after documented diagnostic exclusion, 14 validation and 29 eligible of 32 fresh test stars; corrected CNN AUC .876 vs original .724 on identical folds, 19/29 vs 20/29 at .50. Not promoted. Corrective test uses same held-out cohort as first evaluation. See CONSISTENT-MODEL.md.

## Precision evidence experiment (December 22 UTC)
Implemented locally after corrected consistent-model experiment. 384 verified public FITS, 144 newly frozen hosts, 67 train and 36 calibration measured; untouched test 34/36 measured. Hybrid fixed .50 reduced false alerts 7/23→2/23 while retaining 11/11 planets. Strict policy rejected 13/23 negatives but advanced zero planets; no promotion. Blind audit recovered only 1/2 planet timings, routed that to review; rejected 3/5 recovered negatives. 56 tests and actual HTTP/browser replay verified. See PRECISION-VETTER.md; GitHub checkpoint f40f2e3 unchanged.

## Evidence-first update (2026-12-27 UTC)
User approved eliminating the conversational API and offline LLM track. Active router and provider-specific tests removed from the new copy; no need for local-model inference. CNN/BLS and optional precision experiment unchanged. New Field guide and context-specific explanations implemented; verification recorded in EVIDENCE-ONLY.md. Target-pixel localization remains proposed. Latest GitHub checkpoint remains f40f2e3; prior precision experiment preserved.
Verified all 42 retained Python tests, nine Node explanation checks, four localhost HTTP checks and Chrome replay interactions. No new mobile or model training claim.

## Approval (2026-12-27 UTC)
Evidence-only checkpoint approved for private feature/evidence-only branch. The next independently reviewed implementation will visualize target-pixel observations and explain what is shown. No source-location result or automatic change to vetting policy has been approved yet.

## Checkpoint and visualization (December 27 UTC)
Private feature/evidence-only commit 06e4462c verified 213 exact files and published with Logan's approval; main unchanged. Source verification implemented and tested in separate review copy; 12 measured TPFs across five diagnostic hosts, three unavailable. Four observed-image panels, target/peak markers and deterministic explanations, per-quarter selection, failure and checksum warnings. No model changes. See PIXEL-SOURCE.md; Logan signed off on the visualization on December 27; checkpoint designated feature/source-verification. Prior evidence-only branch and main remain unchanged.

## Independent benchmark (approved December 27)
Source-verification checkpoint 42276d72 is the explicit base. The separate PRF localization experiment is diagnostic and does not affect these benchmark decisions. 34 fresh catalog-reference hosts attempted, 90/102 real Q13–15 FITS verified, 33 usable, 10/12 planet timings recovered at rank 1, 13/22 negative timings exact, one alias-only. Fixed hybrid .50 flagged 9/10 recovered planets and 1/13 exact negative references vs default CNN 8/10 and 7/13. 21/23 correct on exact matched signals only; 45 unmatched screened peaks are unverified. Strict hybrid advances zero planets and is not promoted. No new scientific parameters or model files. 51 Python tests and 9 explanation checks passed; standalone report filter code checked, actual browser not verified. Logan approved the new private feature/final-blind-benchmark checkpoint. See FINAL-BENCHMARK-RESULTS.md. Next: Windows end-to-end verification, portability and final README before v1.0 review.


## Windows release review
Windows release verification complete: exact saved replay reproduced all 34 records; fresh independent rerun downloaded and verified 90 FITS, all 34 new predictions sealed, 88 candidate rows compared, exact periods/epochs and matching decisions, max score delta 2.22e-16. All 51 Python tests pass after test-only portability corrections. Live browser discovery/known/source tabs and missing data tested, precision HTTP passed. Standalone report UI filter not verified on Windows; cloud Node filter previously passed. See WINDOWS-VERIFICATION.md. Review candidate documentation prepared; awaiting Logan's sign-off, no push/merge.


## Approved release
The final Windows-verified release and documentation were approved for publication on December 27 EST. Main is the intended v1.0 entry point. The prior benchmark and all diagnostic branches are retained. No classifier or PRF promotion.
