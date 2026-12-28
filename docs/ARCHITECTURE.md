# Transit Lab architecture

**Purpose:** offline educational evidence-first astronomy analysis. The application is deliberately separate from ORION and has no language-model component. The approved benchmark base is 59b4117. No scientific behavior was changed for Windows review.

## Data and processing

1. Public Kepler long-cadence FITS from MAST/AWS contain flux, quality flags, times and metadata. Restore helpers read public URLs and verify recorded hashes. No account or API key.
2. Quality-filtered PDCSAP flux is normalized; local medians remove slowly varying brightness. The multi-quarter experiment splits at gaps and weights by noise. Positive outliers are removed without deliberately clipping transit dips.
3. Box Least Squares scans a fixed period/duration grid to find repeating downward boxes. It produces up to three ranked candidates using light-curve observations alone.
4. The candidate period and epoch align repeated measurements; global and zoomed views are binned and normalized for a small two-view NumPy CNN. The CNN assigns an uncalibrated shape score.
5. The optional physical-evidence vetter measures odd/even depths, potential secondary dips, quarter consistency and centroid proxies. Fixed hybrid scores and conservative abstention policy are experimental. None confirms a planet.
6. The local Python HTTP server returns JSON for candidate and known-signal views. A standalone HTML/JavaScript interface displays observations, folds, individual measurements, and deterministic explanations.
7. Source verification uses saved measured target-pixel difference images. It is separate from the classifier and provides coarse location diagnostics only.

## File map

| Component | Files |
| --- | --- |
| Data ingestion, training inputs | prepare.py, retrieval and restoration scripts |
| Transit search | search_transits.py, multiquarter.py |
| Model | numpy_cnn.py, trained weight files under results |
| Physical evidence | precision_features.py, precision_policy.py, precision_search.py |
| Known signals | vet_signal.py, inspect_signal.py |
| Local dashboard | dashboard.py, web/dashboard.html |
| Pixel source visualization | pixel_source.py, results/pixel_replay.json |
| Frozen benchmark | freeze_final_benchmark.py, run_final_benchmark.py, score_final_benchmark.py, results/final_* |
| Reproducibility | restore_final_benchmark.py, restore_final_predictions.py, manifests |
| Verification | test_*.py, test_explanations.js, saved test evidence |

## Benchmark separation

Search and screening are distinct from classification. Sealed predictions and their hashes are saved before reference ephemerides and catalog classes are compared. Only exactly matched labels are included in the comparative binary metric. Alias, miss, unavailable observations and unmatched peaks remain explicit. See the frozen protocol and result report.

## Further development

Separate exploratory PRF work is not automatically promoted into this checkpoint. Keep model and reference freezes, public source hashes, branch review and decision documentation. New experiments need new disjoint cohorts and user sign-off. Preserve the stable release and historical evidence rather than overwriting them.
