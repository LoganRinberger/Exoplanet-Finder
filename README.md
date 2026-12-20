# Exoplanet Finder

A standalone, CPU-friendly project that uses **real NASA Kepler photometry** to vet already-detected transit candidates. It does not simulate training observations, search blindly for transits, discover planets, or confirm planetary status.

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

## Agent foundation preview

After installing dependencies, run `python vet_signal.py "Kepler-10 b"` for a known-event evidence report. This offline baseline does not use an LLM. See [the agent foundation replay](docs/AGENT-FOUNDATION.md) for the eclipse, cache-miss and ambiguous-host examples.

## Optional LLM tool-selection preview

The [router walkthrough](docs/AGENT-ROUTER.md) shows how to list known signals or ask for vetting in plain English. The live router needs an OpenAI API key; the original offline commands and automated tests still do not.

For a no-key alternative, install Ollama and use `--provider ollama`. See [local setup and verification](docs/OLLAMA.md).
