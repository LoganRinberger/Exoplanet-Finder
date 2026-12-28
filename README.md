# Transit Lab | Exoplanet Finder

**v1.0 — Windows-verified educational release.**

An offline, CPU-friendly educational exoplanet transit analysis application built on real NASA Kepler observations. Search a star's measured brightness for periodic dips, inspect candidates with a small convolutional neural network (CNN), and compare physical evidence. No fabricated training observations, API key, GPU, or conversational AI required. A candidate is not a confirmed planet.

![Independent benchmark](Transit-Lab-Blind-Benchmark.png)

## Quick start

Use a clean copy of the approved project. Git is optional: an authorized repository download works too. The archive must preserve the original file bytes for the frozen benchmark.

**Windows (tested on Python 3.14.0):**

```powershell
git clone -c core.autocrlf=false https://github.com/LoganRinberger/Exoplanet-Finder.git transit-lab
cd transit-lab
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe dashboard.py
```

Windows Git is optional for the runtime; the observed Windows test used a byte-verified authorized repository snapshot since Git was not installed. No changes to PowerShell execution policy or administrator privileges are needed.

**macOS/Linux:**

```bash
git clone -c core.autocrlf=false https://github.com/LoganRinberger/Exoplanet-Finder.git transit-lab
cd transit-lab
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python dashboard.py
```

Open http://127.0.0.1:8765. The server binds only to this computer. Stop it with Ctrl+C. Set --port 8766 if the default port is occupied. If viewing offline only, open the saved replay in examples or Transit-Lab-Blind-Benchmark.html; saved reports do not run new searches.

## Explore the application

| Workspace | What you can do |
| --- | --- |
| Discovery | Enter a Kepler Input Catalog (KIC) ID, search measured brightness without catalog timing, inspect the ranked candidate periods, dip depth, duration, folded light curves and CNN score. |
| Known signals | Look up a catalog signal and compare known-timing vetting for a confirmed planet and a stellar eclipse. Labels and scores remain distinct. |
| Evaluation | Review recorded training, held-out and experimental results rather than inferred accuracy. |
| Source verification | Compare recorded before/during/after/difference pixel stamps and a coarse target/peak distance; exploratory, not precise source localization. |
| Field guide | Understand measurements and limitations with deterministic explanations. |

The normal discovery mode uses cached Q14 photometry. Multi-quarter Q13–15 and precision vetting are optional experiments. The dashboard never silently downloads observations: missing files or insufficient quarters are reported. See [the workflow](docs/ARCHITECTURE.md) and the [technical walkthrough](docs/WALKTHROUGH.md).

## System architecture

```mermaid
flowchart LR
    A[Public NASA Kepler FITS] --> B[Quality filtering and gap-aware detrending]
    B --> C[Box Least Squares period search]
    C --> D[Ranked candidate periods and dip windows]
    D --> E[Phase-folded global and local views]
    E --> F[1D CNN shape score]
    D --> G[Physical evidence checks]
    F --> H[Experimental hybrid vetter]
    G --> H
    D --> I[Local dashboard and signal inspector]
    F --> I
    H --> I
    J[Saved target-pixel FITS replay] --> I
    K[NASA catalog references] --> L[Known-signal review and frozen benchmark scoring]
    D --> L
```

The search receives observed photometry and a KIC ID, not the reference period or disposition. Catalog answers are used separately for known-signal review and for scoring sealed benchmark results. Model outputs are not calibrated planet probabilities. The hybrid uses physical evidence and is a demonstrated experimental comparator; strict hybrid intentionally abstains and is not the default.

## Independent blind benchmark

34 new host stars, 90 verified public Kepler FITS files across Q13-15, 33 usable targets. Recovered 10 of 12 confirmed planet timings (83.3%); all ten ranked first. On the 23 exactly matched labeled signals only:

| Model / policy | Planet-like (10 matched planets) | False alerts (13 matched negatives) |
| --- | ---: | ---: |
| Default multi-quarter CNN at 0.50 | 8 | 7 |
| Corrected CNN at 0.50 | 10 | 5 |
| Fixed hybrid at 0.50 | 9 | 1 |
| Strict hybrid promising | 0 | 0 |

The fixed hybrid correctly classified 21/23 exactly matched reference signals (91.3%), not 91.3% of all stars or all detections. Across attempted planet hosts, it flagged 9/12 end to end. Two confirmed signals were missed by blind search, one reference had insufficient data, and 45 unmatched screened peaks are unverified (11 hybrid scores above cutoff). Catalog false-positive flags are not an independent human-certified truth set in this test. No threshold or model promotion was made after observing this holdout.

The complete 34-host benchmark was freshly reproduced on Windows with identical candidate periods, epochs and classifications (maximum score difference about 2.22 × 10⁻¹⁶). See [Windows verification](docs/WINDOWS-VERIFICATION.md).

Read [benchmark methodology and limitations](docs/FINAL-BENCHMARK-RESULTS.md). The standalone HTML contains every host, including failures.

## Reproduce the evidence

Use the Python executable from the virtual environment in place of python below. Keep separate clean copies for replay and a fresh search.

**Exact saved-result replay** (no observation download):
```bash
python restore_final_predictions.py
python score_final_benchmark.py
```

**Fresh search** (about 45 MB of public FITS; requires network; takes several minutes on CPU):
```bash
python restore_final_benchmark.py
python run_final_benchmark.py
python score_final_benchmark.py
```

Start the fresh run with no results/final_predictions directory. The runner skips records it finds; restoring sealed predictions first would not be a new search. The manifests verify original source, data and model SHA-256 hashes. Do not rewrite the frozen files or change line endings. If public archive bytes change, the restore stops. Do not tune on the final holdout.

**Tests:**
```bash
python -m unittest discover -v
```
Optional JavaScript explanation tests require Node: node test_explanations.js.

## Project documentation

- [Architecture and components](docs/ARCHITECTURE.md)
- [Status](docs/STATUS.md), [Decisions](docs/DECISIONS.md), [Changelog](docs/CHANGELOG.md), [Roadmap](docs/ROADMAP.md), [Assets](docs/ASSETS.md)
- [Benchmark frozen protocol](docs/FINAL-BENCHMARK.md) and [results](docs/FINAL-BENCHMARK-RESULTS.md)
- [Windows verification](docs/WINDOWS-VERIFICATION.md)
- [Historical README](docs/HISTORICAL-README.md) preserves earlier experiments and instructions.

## References and limits

- [NASA Exoplanet Archive Kepler data](https://exoplanetarchive.ipac.caltech.edu/docs/Kepler_Data_Products_Overview.html)
- [MAST Kepler mission](https://archive.stsci.edu/kepler/)
- [Public MAST archive mirror](https://registry.opendata.aws/mast-kepler/)
- [Shallue & Vanderburg 2018](https://arxiv.org/abs/1712.05044), two-view CNN inspiration; this is not a reproduction of AstroNet.

Restricted to observed Kepler data, selected period/duration regimes and recorded examples. This educational pipeline does not establish generalization to TESS, the wider sky, calibrated probabilities or independent confirmation. Centroid/peak evidence is exploratory; the separate PRF experiment is not included in this checkpoint. False positives and missed candidates remain possible. Keep catalog comparisons, new discoveries and model predictions clearly distinct.
