# Assets and sources

- Logan's Instagram screenshot is the project inspiration, not source data or an instruction to claim discoveries.
- Public catalog: NASA Exoplanet Archive DR25 and cumulative KOI tables; joined by candidate ID. The archive query is in prepare.py; its source responses used for the pilot are in cache/catalog.csv and cache/showcase.csv in the ZIP.
- Observations: MAST long-cadence Kepler Q14 PDCSAP FITS. Every accepted file URL is in results/split_manifest.csv. The two raw FITS bundled with the starter are KIC 11904151 (Kepler-10 b) and KIC 3547091 (KOI K01177.01, a catalog eclipse false positive).
- The ZIP contains results/pilot.npz (exact 208-target vetted inputs), showcase.npz, transit_cnn.npz (model weights), metrics.json, test_predictions.csv and exclusions.csv. An unavailable file or a low-coverage candidate is excluded, not imputed as an observation.
- Kepler-Planet-vs-Eclipse.png shows two labeled observed curves; Kepler-Pilot-Test.png shows every held-out prediction. Kepler-10b-Pilot-Score.png shows the separately reserved showcase example.
- Kepler-90 i showcase catalog ephemeris: NASA Planetary Systems table, Shallue & Vanderburg 2018 solution (period 14.44912 d, epoch BJD-TDB 2455644.3488, duration 2.8 h). Not included as an evaluated test target.

- Offline dashboard assets: `web/dashboard.html`, `dashboard.py`, and the generated standalone replay, derived from the bundled observations only.

- Discovery assets: search_transits.py, evaluate_search.py, results/blind_frozen_targets.csv, results/blind_evaluation.json, six additional Q14 FITS, and updated dashboard/replay.

- Transit Lab: approved hybrid mockup and actual render are in examples/; specification and verification in docs/TRANSIT-LAB.md.

- Current offline replay: `examples/Exoplanet-Finder-Transit-Lab-Replay.html`; desktop and narrow-width browser evidence in `examples/Transit-Lab-Actual.jpg` and `examples/Transit-Lab-Phone.jpg`. Previous replay kept for comparison.

- Multi-quarter experimental assets: frozen cohort, source URL/hash acquisition manifest, separate prepared dataset and CNN weights, training manifest, paired benchmark, tests and restoration script. Full public FITS set preserved in working copy; exact successful acquisitions can be restored from MAST.

- Saved complete public observations in private Project Documentation / Exoplanet Finder as Kepler-Q13-Verified-FITS.zip (49), Kepler-Q14-Verified-FITS.zip (51), Kepler-Q15-Verified-FITS.zip (51). Extract each into project root; each contains cache/ exact FITS and same acquisition manifest. No download needed after restoring all three.

- Consistent training experiment: exact 647-observation hash manifest, 244-host frozen cohort, 8-host frozen blind audit, prepared folds, initial/corrected weights, metrics, integrity failure evidence, tests and comparison chart. Public raw files can be restored via restore_consistent.py; the packaged demo contains the earlier diagnostic FITS subset, not all 647 acquisitions.

- Precision hard-negative experiment: new catalog snapshot and exact source query, frozen 144-host cohort plus blind audit subset, 384 byte-exact public FITS saved as twelve private quarter-part ZIPs, feature reports, model/threshold hashes, tests, comparison figure and portable replay. Full raw snapshot restored with restore_precision.py or extracting 12 archives into project root.

- Source verification: results/pixel_download.json records MAST TPF URLs and SHA-256, results/pixel_replay.json exact measured arrays, examples/Transit-Lab-Pixel-Comparison.png benchmark illustration, examples/Exoplanet-Finder-Source-Verification.html offline replay; see PIXEL-SOURCE.md. Restore originals with restore_pixels.py. No generated images or simulation used for astronomy evidence.

- Final blind benchmark: docs/FINAL-BENCHMARK.md (frozen protocol) and FINAL-BENCHMARK-RESULTS.md; results/final_freeze.json, final_reference_answers.csv, final_blind_ids.json, final_excluded_hosts.json, final_observation_manifest.json, final_prediction_freeze.json, final_benchmark.json. The original lossless prediction archive is stored as verified ordered parts under results/final_prediction_archive/; restore_final_predictions.py validates the archive and all 34 exact prediction hashes. Source files freeze_final_benchmark.py, run_final_benchmark.py, score_final_benchmark.py, restore_final_benchmark.py. Transit-Lab-Blind-Benchmark.png and .html are the review outputs, not production dashboard changes. Raw public observations are reproducible from recorded URLs and SHA-256, not committed.


## Windows release review
Windows verification: docs/WINDOWS-VERIFICATION.md, ARCHITECTURE.md, HISTORICAL-README.md; results/windows_fresh_benchmark.json, windows-fresh-comparison.json, windows_fresh_prediction_freeze.json, windows-http-verification.json, windows-unit-tests*.txt, windows-fresh-restore.txt, windows-fresh-search.txt. No duplicate raw downloads committed.


## Approved release
Preserve original Windows test logs privately; public copies redact only the local Windows home-directory prefix. All original scientific results and predicted records remain unchanged.
