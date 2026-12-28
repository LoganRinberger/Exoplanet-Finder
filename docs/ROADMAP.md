# Roadmap
1. Pilot: Fetch and plot observed Kepler signals, verify preprocessing, train a small transit vetter and report comparison on held-out stars.
2. Proposed: Build a multi-quarter corpus. Lock star-grouped splits before tuning; add near-threshold eclipsing binaries, contaminated sources, stellar variability and instrumental false alarms. Audit misses and selection bias; assess calibration on realistic class prevalence.
3. Proposed: Add Box Least Squares or a comparable periodic transit search upstream of the classifier, then test it on unseen light curves end to end. Report recovery of known injected/known catalog events and false triggers separately from the real-data-only vetter. Ask before introducing injected data into training or changing the real-data constraint.
4. Proposed: Build a visual review interface with period, global/local curve, archive label, score and links. Keep the optional interface separate from ORION unless requested.

Historical, superseded agent track: the offline baseline and optional LLM tool-selection interface are implemented. Next: run the live model cases in [the router walkthrough](AGENT-ROUTER.md), measure correct and unnecessary tool calls, and compare against the fixed CLI on the same saved data. An evidence plot is still proposed. Keep blind search separate.

Historical local provider: implemented and fixture-tested, later removed per EXO-017. No live model test is required.

5. Implemented locally: readable cached-data dashboard. Next: review the dashboard in use, with contextual explanations; local LLM work is retired.

6. Implemented: first timing-blind BLS search and CNN vetting. Next: fresh independent validation after improved detrending, alias rejection, and wider coverage.

7. Implemented locally: approved responsive Transit Lab redesign. Next scientific step remains independent recovery evaluation.

8. Current checkpoint: `feature/transit-lab` is the starting point for subsequent development; keep the existing review branches intact.

9. Approved and implemented experiment: Q13–15 detrending and stitched BLS plus expansion of CNN training. Results and caveats in MULTIQUARTER.md; model promotion requires evidence of an improvement, and fresh test targets are needed for any subsequent tuning.
10. Future projects, after Exoplanet Finder is finished: biblical project first, then computer vision gesture project. Not part of this codebase.

11. Consistent multi-quarter training completed experimentally; do not promote. Corrected model ranks known-timing samples better but 0.50 cutoff and matched blind audit show eclipse false alerts. Next use a new calibration cohort, choose threshold on validation only, and test decisions/physical evidence on wholly new hosts.

12. Implemented experiment: precision vetter hard negatives, physical checks and validation-only abstention. Fixed hybrid reduces false alerts; strict guard too conservative. Next use new calibration and test data for practical operating point and stronger contamination localization.

13. Approved December 27: remove conversational AI and replace it with deterministic educational evidence explanations. Keep CNN, BLS, optional precision experiment, and all measured results. Next scientific step: target-pixel difference images and fresh independent tests; do not promote the strict hybrid without evidence.
14. Implemented and tested locally: target-pixel source visualization (12 measured Q13–15 observations, 5 hosts). Logan approved the review on December 27; save as feature/source-verification. Next improve data-integrity verification and calibrated PRF localization, then evaluate on independent stars.
15. Separate archive integrity/PRF localization experiment completed as a diagnostic; not promoted or merged into this benchmark.
16. Independent timing-blind benchmark approved and completed. See FINAL-BENCHMARK-RESULTS.md. Recommendation: retain optional hybrid comparison, not automatic promotion; strict mode too conservative.
17. Next: review portability with Windows end-to-end run, provide installation and architecture/README polish and a stable checkpoint for Logan's review.


## Windows release review
18. Windows end-to-end verification completed with test-only fixes. Final documentation and review candidate prepared. Next: Logan's sign-off, publish reviewed checkpoint and merge approved branch into Main, then consider v1.0 stable milestone.


## Approved release
19. v1.0 final review approved for release and public repository visibility. Remaining scientific improvements, such as source localization and larger validation, are future enhancements; no promotion based on the frozen evaluation.
