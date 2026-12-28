# Exoplanet Finder

A standalone, CPU-friendly astronomy lab using **real NASA Kepler photometry** to search for repeating transit-like signals and score them with a CNN. It does not simulate training observations, claim discoveries, or confirm planetary status. Discovery and known-timing vetting are distinct workflows.

## Try it yourself

Requires Python 3.10+ and an ordinary laptop. No account or API key.

    python -m venv .venv
    # macOS/Linux: source .venv/bin/activate
    # Windows PowerShell: .venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python -m unittest -v
    python train.py --data results/pilot.npz --output rerun
    python inspect_signal.py --kepid 11904151 --period 0.837491225 --epoch 131.574858 --duration 1.796 --weights rerun/transit_cnn.npz --output kepler10b.png

The starter ZIP includes curated arrays, run evidence, trained weights, and two example FITS files. The above example works from its cached FITS file after dependency installation. For a new target, provide its Kepler Input Catalog ID and an independently obtained period in days, center epoch in BKJD (BJD-TDB minus 2454833), and duration in hours. The command downloads the matching Q14 long-cadence file if absent. A missing file or inadequate phase coverage is an explicit error, not a prediction.

To rebuild from source observations:

    python prepare.py --cache new-cache --output fresh --per-class 120
    python train.py --data fresh/pilot.npz --output fresh

A live rebuild can differ if the upstream catalog or file availability changes. The exact pilot arrays and split manifest are bundled for reproducibility without re-downloading the entire archive. Full raw training FITS are not bundled; the per-target MAST URLs are listed in the manifest.

## How it works

1. Join Kepler DR25 KOIs to NASA's cumulative archive by KOI identifier. Positives are archive-confirmed objects with no DR25 stellar-eclipse flag. Negatives are archive false positives flagged as stellar eclipses in DR25. Unresolved candidates are not labeled. Prefer similar period ranges for the two classes; take one signal per star.
2. Read quality-filtered PDCSAP flux and timestamps from MAST Q14 FITS. Center and align repeats at the catalog epoch and period (“phase folding”). Bin a full-orbit and a zoomed-in view, reject low coverage and account for missing bins. The model sees only the flux shapes scaled by out-of-event noise, not archive labels, catalog scores, fitted depth, or other vetting metrics.
3. A small trainable 1D convolution learns short patterns in each view. Its filters slide along the light curve, then a joint classifier combines features from the two views. This version uses NumPy and a checked gradient implementation; it needs no GPU or PyTorch.
4. Separate train, validation and final test **by star** before model fitting. Select the checkpoint on validation. Keep the entire Kepler-10 and Kepler-90 systems outside the pilot splits. Compare against logistic regression on the same views and a constant-score baseline.

## Pilot result

On 42 untouched stars: 34/42 correct at a 0.50 cutoff (22/23 confirmed planets caught, seven of 19 eclipses incorrectly flagged). Logistic regression ranked this small test set better: ROC-AUC 0.860 vs. the CNN's 0.831. See docs/STATUS.md for the split and interpretation.

## Sources and scientific limits

- [NASA Exoplanet Archive: KOI tables](https://exoplanetarchive.ipac.caltech.edu/docs/PurposeOfKOITable.html)
- [NASA Exoplanet Archive: Kepler data products](https://exoplanetarchive.ipac.caltech.edu/docs/Kepler_Data_Products_Overview.html)
- [MAST: Kepler mission archive](https://archive.stsci.edu/kepler/)
- [Shallue & Vanderburg, 2018](https://arxiv.org/abs/1712.05044), inspiration for the two-view design and Kepler-90i example. This implementation is not AstroNet reproduced.
- [NASA: Kepler-90 system and planets](https://exoplanetarchive.ipac.caltech.edu/overview/Kepler-90)

This is a one-quarter pilot for a restricted sample of known short-period signals and one false-positive category. Scores are uncalibrated; performance on noise, background contamination, unseen duration/period regimes, TESS or new targets is not established. Catalog ephemerides are assumed to be given. The split does not make the catalog ephemeris a blind discovery. An astronomy-grade evaluation should rerun on a larger multi-quarter dataset with new stellar and target-disjoint checks and broader negatives. See docs/ for the record of what's done and what remains proposed.

## Evidence-first analysis (no conversational AI)

The former experimental LLM router and its provider-specific tests are removed from this version. Previous checkpoints retain those experiments. There is no OpenAI API key, Ollama installation, conversational model, or remote inference requirement. The dashboard's local HTTP endpoint only serves scientific calculations from this computer.

Use the **Field guide** for plain-language definitions, and **Understand this result** in each candidate or known-signal report for explanations derived deterministically from actual measurements. The CNN remains the default classifier; the separate precision-evidence experiment is optional and unchanged. See [Evidence-only design](docs/EVIDENCE-ONLY.md).

## Offline dashboard

With Python 3.10+ and the project's dependencies installed, run `python dashboard.py`
from this folder. Open **http://127.0.0.1:8765** in a browser. Use `--port 8766` if
8765 is busy. Stop the server with Ctrl+C. The app binds to loopback only and does not
use an API key, Ollama, or download new observations; explicit evidence links open
the original sources online if clicked.

- **List signals** checks the saved catalog without reading a FITS file or using the model.
- **Vet signal** uses cached FITS, known transit timing and the existing CNN. If a star
  has multiple catalog signals, pick an exact KOI before any observation is read.
- **Compare planet and eclipse** contrasts Kepler-10 b and K01177.01. The stellar eclipse
  scores higher, an example of why the raw score is not a planet probability.
- Toggle **Transit close-up** or **Full orbit**; expand **Data and run details** for inputs
  and sources. The curves are the preprocessed flux used for the model before its
  noise normalization, and each chart uses its own vertical scale.

To regenerate the no-install demo: `python dashboard.py --export-replay Exoplanet-Finder-Replay.html`.
Open that file in your browser to explore saved results without Python. It cannot vet fresh
targets; the normal dashboard can look up other cached-catalog targets and score them if
their observations are already saved.

## Experimental search for unknown transit timings

In the local dashboard, choose **Search a star**, enter a KIC star ID, and run the
search. This searches the brightness measurements for periodic dips without NASA's
catalog timing. The existing CNN then vets candidate-shaped curves. Searches do not
confirm planets. The top candidate may be wrong and later candidates may be aliases.

Command-line equivalents:

```sh
python search_transits.py 11904151
python search_transits.py 3547091 --include-series
# Explicitly fetch missing public MAST Kepler Q14 data if available:
python search_transits.py YOUR_NUMERIC_KIC --download
```

Eight real Q14 host observations are bundled. Read [the method and results](docs/BLIND-SEARCH.md)
before interpreting the search or scores. All six new evaluation targets were selected
before the search and excluded from the existing CNN splits. The known-signal dashboard continues to work; the search does not call an LLM.

The earlier portable replay is preserved in the private blind-search checkpoint; the updated Transit Lab replay is in `examples/Exoplanet-Finder-Transit-Lab-Replay.html`.
The branch preserves the complete source and observations; use GitHub's Download ZIP or clone this branch.

## Transit Lab dashboard

The approved design opens in Discovery with an eight-star library, a selectable
candidate table, and a signal inspector. Known signals and Evaluation are separate
tabs. For a no-install demo, open `examples/Exoplanet-Finder-Transit-Lab-Replay.html`
in a browser. The live local Python dashboard is still launched with `python dashboard.py`.
See [Transit Lab](docs/TRANSIT-LAB.md) for scope, approval and verification.

Historical design checkpoint: `feature/transit-lab` extends `ac65ab9`. Latest verified GitHub checkpoint is `feature/multi-quarter` (f40f2e3); subsequent experiments and this evidence-only update are preserved locally, not pushed.

## Multi-quarter experiment

Choose Q13–15 experiment in Discovery to try the new search. At least two saved quarters required; the previous Q14 workflow remains default. The new mode uses quarter-wise detrending, gap-aware search, noise weighting, diagnostic odd/even and quarter depths, and separate experimental weights. The original proven classifier remains unchanged. Run python multiquarter.py NUMERIC_KIC for CLI, python restore_multiquarter.py to restore the exact recorded public FITS snapshot, and python train_multiquarter.py for an explicitly new training run in a copy of this checkpoint. See [method and evidence](docs/MULTIQUARTER.md).

## Consistent training experiment
The separate candidate CNN uses only gap-aware, multi-quarter training folds. The corrected train split excludes a previous demo star. Use python consistent_search.py NUMERIC_KIC to opt in; dashboard default search/weights stay unchanged. See docs/CONSISTENT-MODEL.md. Recreate public observations with python restore_consistent.py, which verifies hashes against the acquisition manifest.

## Precision vetting experiment
Select Precision vetting in Discovery (Q13–15), then choose a Vetting example. New classifier uses fixed CNN output and measured evidence; separate calibrated thresholds yield promising, likely false positive or needs further investigation. The strict hybrid policy advanced zero planets on its initial frozen test, so it is deliberately experimental. The previous modes remain unchanged. CLI: python precision_search.py NUMERIC_KIC. Reproduce downloaded data with python restore_precision.py. See docs/PRECISION-VETTER.md and the Evaluation tab.

### Source verification (approved checkpoint)
Open **Source verification** to compare real Kepler target-pixel observations before, during and after predicted dips, then inspect the difference map. It provides a coarse peak-to-catalog-target distance, not a calibrated source-location verdict. Twelve measured observations, three missing quarters; archive FITS CHECKSUM warnings are shown. No effect on CNN weights or existing vetting results. See [source verification](docs/PIXEL-SOURCE.md).

### Independent blind benchmark (approved review checkpoint)
34 previously unused observed Kepler hosts, 90 verified Q13–15 files, 33 usable; 10/12 known planet timings recovered, all rank one. On exact-matched reference signals only, the fixed hybrid flagged 9/10 planet signals and 1/13 negatives (21/23 correct), versus 8/10 and 7/13 for the default CNN; strict mode advanced zero planets. These are selected catalog references, not sky-wide accuracy. Unmatched peaks are unverified. No thresholds or weights changed; this is a separate benchmark, not a promoted model.

Open [the results](docs/FINAL-BENCHMARK-RESULTS.md) or download/open `Transit-Lab-Blind-Benchmark.html` for the complete filterable table. To reproduce the exact already-sealed scoring without a data download:
```bash
python restore_final_predictions.py
python score_final_benchmark.py
```
To repeat the timing-blind run from observed FITS files, use a clean separate checkout and run `python restore_final_benchmark.py` followed by `python run_final_benchmark.py` before revealing/scoring. The frozen reference and method hashes must remain unchanged; the archived prediction replay is deterministic evidence, not a new detection run.
