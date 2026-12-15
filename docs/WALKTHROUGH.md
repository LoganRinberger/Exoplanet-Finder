# Code walkthrough: follow Kepler-10 b

Open [README.md](../README.md) for the install and rerun commands. This tour starts
from one of the raw NASA FITS files included with the project.

## 1. What the telescope actually recorded

[prepare.py](../prepare.py), function target(), reads Kepler Quarter 14's
time stamps and PDCSAP_FLUX (brightness corrected by the Kepler pipeline).
It throws out flagged or nonfinite measurements and normalizes the
quarter's flux. This step gives us brightness versus time, not a planet
label. Separately, catalog() uses the NASA archive to provide training
labels and a known candidate's period, transit midpoint, and duration.

## 2. Line up the repeated dips

Also in [prepare.py](../prepare.py), fold() maps every sample to time
relative to the nearest predicted transit center. Kepler-10 b's catalog period is
0.837491225 days, so measurements one period apart land at the same phase.
At zero we're at the expected dip; negative and positive phases fall before and
after it. We take the median of the stacked samples in each bin to tame noise.

preprocess() gives us two views of the same event:
- 101 bins across the whole orbit. An eclipsing system may show another dip away from the primary one.
- 41 bins around the main dip. The shape of the dip and how it enters or exits can help, but neither alone proves a planet.

## 3. What learns instead of being hard-coded

[numpy_cnn.py](../numpy_cnn.py), TinyCNN.forward(), slides 12 trainable
seven-bin filters across each view. Think of one filter as seven
learnable weights shared across the light curve. At each position it takes
a weighted sum of seven neighboring points. It can respond to a downward
edge or another local pattern without us supplying a template.
The model averages filter responses in six regions per view, preserving
rough position. A small final classifier combines both views and produces
one number. The sigmoid puts it on a zero-to-one “planet-like” scale;
that number is not a calibrated probability.

## 4. How we know what worked

[train.py](../train.py) fits weights on 124 stars and picks a checkpoint
using 42 different validation stars. It then reports once on 42 other
stars. No star appears in multiple splits. At the default 0.50 cutoff the
CNN got 34/42 right: 22/23 planets and 12/19 eclipse false positives.
A logistic regression ranked this small test set slightly better by
ROC-AUC, despite one fewer correct decision at 0.50. See
[test_predictions.csv](../results/test_predictions.csv) for every held-out
score, and [split_manifest.csv](../results/split_manifest.csv) for the
archive links and split assignments.

## 5. Try the same path

From the project root, with requirements installed:

    python inspect_signal.py --kepid 11904151 --period 0.837491225 --epoch 131.574858 --duration 1.796 --weights results/transit_cnn.npz --output kepler10b.png

[inspect_signal.py](../inspect_signal.py) prepares the two views, loads
the bundled weights, gives a score and saves the plot. For this example
the saved pilot prints a planet-like score of about 0.615. Kepler-10 b's
host was excluded entirely from training, validation, and the test
set: this example is for explanation, not another test-set data point.

Notice that you supply the period, midpoint (BKJD, in days), and duration
(hours). That's the boundary of v0.1: it **vets an existing signal**.
A blind transit search would have to estimate the timing before calling the model.
