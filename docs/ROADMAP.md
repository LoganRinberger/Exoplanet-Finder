# Roadmap
1. Pilot: Fetch and plot observed Kepler signals, verify preprocessing, train a small transit vetter and report comparison on held-out stars.
2. Proposed: Build a multi-quarter corpus. Lock star-grouped splits before tuning; add near-threshold eclipsing binaries, contaminated sources, stellar variability and instrumental false alarms. Audit misses and selection bias; assess calibration on realistic class prevalence.
3. Proposed: Add Box Least Squares or a comparable periodic transit search upstream of the classifier, then test it on unseen light curves end to end. Report recovery of known injected/known catalog events and false triggers separately from the real-data-only vetter. Ask before introducing injected data into training or changing the real-data constraint.
4. Proposed: Build a visual review interface with period, global/local curve, archive label, score and links. Keep the optional interface separate from ORION unless requested.

Agent track (in parallel): the offline baseline and optional LLM tool-selection interface are implemented. Next: run the live model cases in [the router walkthrough](AGENT-ROUTER.md), measure correct and unnecessary tool calls, and compare against the fixed CLI on the same saved data. An evidence plot is still proposed. Keep blind search separate.

Local provider: implemented and fixture-tested. Next, run the [two local model cases](OLLAMA.md) before building conversational follow-ups.

5. Implemented locally: readable cached-data dashboard. Next: review the dashboard in use, and test local LLM routing separately when a computer is available.

6. Implemented: first timing-blind BLS search and CNN vetting. Next: fresh independent validation after improved detrending, alias rejection, and wider coverage.

7. Implemented locally: approved responsive Transit Lab redesign. Next scientific step remains independent recovery evaluation.

8. Current checkpoint: `feature/transit-lab` is the starting point for subsequent development; keep the existing review branches intact.

9. Approved and implemented experiment: Q13–15 detrending and stitched BLS plus expansion of CNN training. Results and caveats in MULTIQUARTER.md; model promotion requires evidence of an improvement, and fresh test targets are needed for any subsequent tuning.
10. Future projects, after Exoplanet Finder is finished: biblical project first, then computer vision gesture project. Not part of this codebase.
