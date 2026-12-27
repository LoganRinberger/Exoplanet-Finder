# Final blind benchmark results — 2026-12-27
**Implemented and tested; awaiting Logan's sign-off, not pushed.** See frozen protocol FINAL-BENCHMARK.md (its SHA is part of the original freeze).
## Data and method
34 previously unused KICs: 12 confirmed planets, 8 catalog stellar eclipses, 8 centroid/ephemeris-contaminated false positives, 6 non-transit-like false positives. 548 prior hosts excluded, including IDs from the preserved PRF replay. Exact NASA DR25+cumulative snapshot, SHA matching previous source manifest. Certified FP and complete cumulative/stellar endpoints timed out, so these are catalog-flagged negatives rather than independently certified cases; no reference-free control group. Sampling is stratified, not representative of sky prevalence. 
102 requested real Q13–15 FITS; 90 verified, 12 absent (404 both AWS and MAST). 23 hosts have 3 usable quarters; 10 have 2; 1 only one and unavailable. Existing BLS, CNN and hybrid weights/policy unchanged, no training, no synthetic science observations. 34 prediction records saved and sealed with SHA-256 before scoring. Reference-match test uses period and alignment at first/middle/last predicted events over observed baseline. Match half/double separately. All 23 exact matches were scored by all three numerical comparators.
## Results
| Group | Attempted | Available | Exact rank 1 | Exact ranks 1–3 | Alias only |
|---|---:|---:|---:|---:|---:|
| Planets | 12 | 12 | 10 | 10 | 0 |
| Stellar eclipses | 8 | 7 | 5 | 6 | 1 |
| Contamination | 8 | 8 | 5 | 5 | 0 |
| Non-transit-like | 6 | 6 | 0 | 2 | 0 |
| Total | 34 | 33 | 20 | 23 | 1 |

10/12 planets recovered (83.3%), all ranked first; 2 missed despite enough data. 13/22 negative reference signals recovered exactly (13/21 available), 1 alias-only, 7 available without exact/alias and 1 unavailable. 45 screened-in unmatched peaks across the corpus; their disposition is unknown, not a false-positive count. They received planet-like scores at .50 from default CNN 34/45, corrected CNN 22/45, hybrid 11/45; this is alert burden, not false-positive rate. Aliases tracked separately.

| On exact recovered signals only | Planet-like of 10 | False alerts of 13 | Correct binary of 23 |
|---|---:|---:|---:|
| Default multi-quarter CNN >= 0.50 | 8 | 7 | 14 |
| Corrected CNN >= 0.50 | 10 | 5 | 18 |
| Fixed hybrid >= 0.50 | 9 | 1 | 21 |
| Strict hybrid (promising) | 0 | 0 | Not comparable (abstains) |

Fixed hybrid vs default: false alerts 7/13 (53.8%) → 1/13 (7.7%), six fewer, 85.7% relative reduction in observed count; recovered planet-like 8/10 → 9/10. 21/23 (91.3%) correct **on exact-matched labeled reference signals**, not all detected peaks or all stars and not calibrated probability. Corrected CNN retains all ten recovered planets but flags five of thirteen negatives. On all attempted planet hosts, default flags 8/12, corrected 10/12, hybrid 9/12, strict 0/12. Strict rejects 9/13 matched negatives, reviews 4/13; reviews all 10 matched planets. It does not pass the usefulness bar. Hybrid is the recommended practical experimental option for review, not automatically promoted; retain CNN comparators and uncertainty. No assertion of zero false positives or planet confirmation.

Examples: Kepler-1173 b KIC9221517 catalog .769854899 d, recovered .769863928 d (rank 1), hybrid .692. Kepler-1379 b KIC6129524 recovered .881885751 d vs .88184263 d but hybrid .417, missed by fixed hybrid. Kepler-1037 b KIC10153855 (1.06378861 d) not found; Kepler-1953 b KIC9702006 (6.24564633 d) not found. KIC9842906 contaminated catalog reference 4.9883873 d, recovered 4.98759026 d; hybrid .809 false alert, strict reviews. Inspect that signal separately rather than tuning on this cohort. Chart shows actual detrended observed samples and binned median, with reference fold for missed example only after reveal.
## Tests and preservation
51 Python tests passed including alias/drift/coverage tests; 9 deterministic explanation checks passed. Confirmed all existing model/science files unchanged and the freeze manifest exact. All 34 sealed prediction JSON texts compressed losslessly for preservation; verified each restored SHA. Generated standalone review HTML contains all 34 records, verified extracted filter code against actual rows in Node; real Chromium binary missing in this environment, no device/browser verification claimed for this report. PNG inspected visually. No changes to existing web dashboard. 
Reproduce: restore_final_benchmark.py retrieves exact verified FITS per manifest; run_final_benchmark.py performs KIC-only search, then score_final_benchmark.py reveals and matches answers. Keep frozen manifest and protocol unchanged. Run examples/plot_final_benchmark.py and examples/render_final_benchmark.py. The archive may change; stop on hash mismatch. Source checkpoint 42276d72 unchanged; benchmark is separate from PRF localization and does not use PRF in decision. 
References: NASA [DR25 KOI reference](https://exoplanetarchive.ipac.caltech.edu/docs/Q1Q17-DR25-KOIcompanion.html), [catalog columns](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html), [MAST public mirror](https://registry.opendata.aws/mast-kepler/).

## Sign-off and repository preservation (December 27)
Logan approved the benchmark checkpoint. Earlier "awaiting sign-off" status above records the review state when the results were first produced. The exact original compressed prediction archive is preserved in Git as ordered parts with an overall SHA-256 and per-part hashes. Run `python restore_final_predictions.py` to reconstruct the 34 original prediction JSON files; then `python score_final_benchmark.py` to reproduce the saved result without a new detection run. All 34 hashes and byte-identical regenerated score verified during checkpoint preparation. This approval does not promote a classifier or approve the separate PRF diagnostic code for publication.
