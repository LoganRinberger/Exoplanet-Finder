"""Timing-blind search of a Kepler Q14 star, followed by optional CNN vetting."""
import argparse
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares

from prepare import MAST, QUARTERS, fetch, preprocess, fold
from numpy_cnn import TinyCNN, views, sigmoid

ROOT = Path(__file__).resolve().parent
SCOPE = ("Experimental periodic candidate search, not planet discovery or confirmation. "
         "BLS strength is an uncalibrated screening statistic; CNN trained on catalog-timed "
         "curves, not search-selected events. Aliases and eclipses may be returned.")
DURATIONS_H = np.array([1., 1.5, 2., 3., 4., 6.])
BANDS = [(0.4, 1.), (1., 4.), (4., 16.)]
MIN_SNR = 7.0
MIN_POINTS = 10
MIN_EVENTS = 3
MAX_CANDIDATES = 3


def parse_kic(query):
    query = str(query).strip().casefold().removeprefix("kic ").strip()
    if not query.isascii() or not query.isdigit() or not 1 <= int(query) <= 999999999:
        raise ValueError("Enter a numeric Kepler star ID (KIC), not a planet name.")
    return int(query)


def read_star(kic, cache, download=False):
    """Read the real time series; no catalog or event timing is consulted."""
    kid = f"{kic:09d}"
    name = f"kplr{kid}-{QUARTERS[0]}_llc.fits"
    path = cache / name
    url = f"{MAST}{kid[:4]}/{kid}/{name}"
    if not path.exists():
        if not download:
            raise FileNotFoundError(name)
        cache.mkdir(parents=True, exist_ok=True)
        fetch(url, path)
    with fits.open(path, memmap=False) as h:
        if int(h[0].header["KEPLERID"]) != kic:
            raise ValueError("FITS star ID mismatch")
        d = h["LIGHTCURVE"].data
        hdr = h["LIGHTCURVE"].header
        zero = float(hdr["BJDREFI"]) + float(hdr.get("BJDREFF", 0)) - 2454833.
        good = ((d["SAP_QUALITY"] == 0) & np.isfinite(d["TIME"]) &
                np.isfinite(d["PDCSAP_FLUX"]))
        t = np.asarray(d["TIME"][good], dtype=float) + zero
        y = np.asarray(d["PDCSAP_FLUX"][good], dtype=float)
    order = np.argsort(t)
    t, y = t[order], y[order]
    if len(t) < 500 or not np.isfinite(np.median(y)) or np.median(y) <= 0:
        raise ValueError("Not enough usable brightness measurements")
    if np.any(np.diff(t) <= 0):
        raise ValueError("Duplicate observation times")
    return t, y / np.median(y), url, hashlib.sha256(path.read_bytes()).hexdigest()


def detrend(t, y):
    """Divide by a centered two-day running median for the search only."""
    lo = np.searchsorted(t, t - 1.)
    hi = np.searchsorted(t, t + 1., side="right")
    trend = np.array([np.median(y[a:b]) for a, b in zip(lo, hi)])
    if (trend <= 0).any() or not np.isfinite(trend).all():
        raise ValueError("Invalid detrending baseline")
    return y / trend - 1.


def frequency_grid(lo, hi, span):
    # Bound accumulated timing drift by roughly half the shortest trial duration.
    step = (DURATIONS_H[0] / 24) / (2 * span * hi)
    n = max(2, int(np.ceil((1 / lo - 1 / hi) / step)) + 1)
    return 1 / np.linspace(1 / hi, 1 / lo, n)


def strongest(t, flat, noise):
    """Find strongest trial among fixed search bands using BLS, no catalog timing."""
    model = BoxLeastSquares(t, flat, dy=np.full_like(flat, noise))
    best = None
    for lo, hi in BANDS:
        periods = frequency_grid(lo, hi, float(np.ptp(t)))
        durations = DURATIONS_H[DURATIONS_H / 24 < lo / 4] / 24
        fit = model.power(periods, durations, objective="snr", oversample=10)
        metric = np.asarray(fit.power)
        valid = np.isfinite(metric) & (np.asarray(fit.depth) > 0)
        if not valid.any():
            continue
        i = int(np.argmax(np.where(valid, metric, -np.inf)))
        trial = {k: float(getattr(fit, k)[i]) for k in
                 ("period", "transit_time", "duration", "depth", "depth_snr")}
        if best is None or trial["depth_snr"] > best["depth_snr"]:
            best = trial
    return best


def cnn_score(t, y, candidate, weights):
    """Use the original unflattened normalized flux, as in existing training."""
    try:
        g, l, n, gc, lc = preprocess(t, y, candidate["period_days"],
                                     candidate["epoch_bkjd"], candidate["duration_hours"]/24)
    except ValueError as error:
        return {"cnn_score": None, "cnn_status": "unusable_fold", "detail": str(error)}
    curves = {"global": g.tolist(), "local": l.tolist()}
    try:
        data = weights.read_bytes()
        net = TinyCNN()
        with np.load(io.BytesIO(data), allow_pickle=False) as w:
            net.params = {k: w[k] for k in net.params}
        parts = views({"noise": np.array([n]), "global_curve": g[None,:],
                       "local_curve": l[None,:]})
        score = sigmoid(net.forward(*parts)).item()
        if not np.isfinite(score):
            raise ValueError("Nonfinite model score")
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return {"cnn_score": None, "cnn_status": "model_unavailable", "curves": curves}
    return {"cnn_score": score, "cnn_status": "scored", "curves": curves,
            "global_coverage": gc, "local_coverage": lc,
            "weights_sha256": hashlib.sha256(data).hexdigest()}


def scan(t, y, weights, count=MAX_CANDIDATES):
    flat = detrend(t, y)
    noise = max(float(1.4826*np.median(np.abs(flat - np.median(flat)))), 1e-7)
    keep = np.ones(len(t), dtype=bool)
    candidates = []
    for rank in range(1, count+1):
        if keep.sum() < 500:
            break
        trial = strongest(t[keep], flat[keep], noise)
        if trial is None:
            break
        phase = fold(t, trial["period"], trial["transit_time"])
        inside = np.abs(phase) <= trial["duration"]/2
        used = inside & keep
        events = len(np.unique(np.rint((t[used]-trial["transit_time"])/trial["period"])))
        reasons = []
        if trial["depth_snr"] < MIN_SNR:
            reasons.append("below experimental strength cutoff")
        if used.sum() < MIN_POINTS or events < MIN_EVENTS:
            reasons.append("too few observed in-transit cadences or events")
        c = {"rank": rank, "period_days": trial["period"], "epoch_bkjd": trial["transit_time"],
             "duration_hours": trial["duration"]*24, "depth_ppm": trial["depth"]*1e6,
             "bls_depth_snr": trial["depth_snr"], "in_transit_samples": int(used.sum()),
             "observed_events": events, "screen_status": "screened_in" if not reasons else "below_screen",
             "screen_reasons": reasons, "cnn_score": None, "cnn_status": "not_scored"}
        if not reasons:
            # Vet this candidate using the same unmasked, unflattened curve contract as training.
            c.update(cnn_score(t,y,c,weights))
        candidates.append(c)
        if reasons:
            break
        # Mask the fitted events; residual peaks can still be aliases or secondary eclipses.
        keep &= np.abs(phase) > .75*trial["duration"]
    return flat, candidates


def search(query, cache=ROOT/"cache", weights=ROOT/"results/transit_cnn.npz", *,
           download=False, count=MAX_CANDIDATES, include_series=False):
    kic = parse_kic(query)
    if not 1 <= count <= MAX_CANDIDATES:
        raise ValueError("Choose 1 to 3 candidates")
    base = {"kic":kic, "scope":SCOPE, "candidates":[],
            "period_range_days":[.4,16.], "trial_durations_hours":DURATIONS_H.tolist(),
            "screen_min_depth_snr":MIN_SNR}
    try:
        t,y,url,sha = read_star(kic,cache,download)
    except FileNotFoundError:
        return {**base,"status":"missing_local_fits",
                "detail":"No Q14 observation saved locally. Online availability was not checked."}
    except (OSError, ValueError, KeyError, IndexError) as error:
        return {**base,"status":"observation_unavailable","detail":str(error)}
    try:
        flat, candidates = scan(t,y,weights,count)
    except (ValueError, RuntimeError) as error:
        return {**base,"status":"search_unavailable","detail":str(error)}
    report = {**base,"status":"searched","samples":len(t),"baseline_days":float(np.ptp(t)),
              "source":url, "fits_sha256":sha, "candidates":candidates}
    if include_series:
        report["series"] = {"time_bkjd":t.tolist(), "flux_ppm":((y-1)*1e6).tolist(),
                            "detrended_ppm":(flat*1e6).tolist()}
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("kic",help="Kepler host star ID (not a catalog signal)")
    p.add_argument("--cache",type=Path,default=ROOT/"cache")
    p.add_argument("--weights",type=Path,default=ROOT/"results/transit_cnn.npz")
    p.add_argument("--download",action="store_true",help="Explicitly retrieve missing public Q14 file from MAST")
    p.add_argument("--count",type=int,default=MAX_CANDIDATES,choices=range(1,4))
    p.add_argument("--include-series",action="store_true")
    a=p.parse_args()
    try:
        r=search(a.kic,a.cache,a.weights,download=a.download,count=a.count,include_series=a.include_series)
    except ValueError as e:
        p.error(str(e))
    print(json.dumps(r,indent=2,allow_nan=False))
    return 0 if r["status"]=="searched" else 2

if __name__=="__main__":
    raise SystemExit(main())
