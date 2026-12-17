# Roadmap
1. Pilot: Fetch and plot observed Kepler signals, verify preprocessing, train a small transit vetter and report comparison on held-out stars.
2. Proposed: Build a multi-quarter corpus. Lock star-grouped splits before tuning; add near-threshold eclipsing binaries, contaminated sources, stellar variability and instrumental false alarms. Audit misses and selection bias; assess calibration on realistic class prevalence.
3. Proposed: Add Box Least Squares or a comparable periodic transit search upstream of the classifier, then test it on unseen light curves end to end. Report recovery of known injected/known catalog events and false triggers separately from the real-data-only vetter. Ask before introducing injected data into training or changing the real-data constraint.
4. Proposed: Build a visual review interface with period, global/local curve, archive label, score and links. Keep the optional interface separate from ORION unless requested.

Agent track (in parallel): the offline router is implemented and tested. Proposed next: put a small LLM router over read-only tools, compare against the fixed route, and show the trace alongside the transit plot. Keep blind search separate.
