"""Exploratory Kepler target-pixel comparison, not a PRF fit or planet verdict.

For each predicted event, average good cadences in the dip and in two
nearby baseline windows. Linearly interpolate the baseline at the mean
dip time, then subtract the measured dip image. Average equally over
matched events; use event-to-event scatter for a descriptive SEM.
Supports real long-cadence Kepler TPFs; no catalog disposition is used
in the pixel arithmetic.
"""
import argparse
import hashlib
import gzip
import json
from pathlib import Path
import warnings

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning

ROOT = Path(__file__).resolve().parent
MIN_EVENTS = 5


def compare_frames(time, flux, quality, period, epoch, duration_hours, mask):
    """Return matched stacks. Internal fixture tests use invented arrays only."""
    t = np.asarray(time, float)
    f = np.asarray(flux, float)
    q = np.asarray(quality)
    mask = np.asarray(mask, bool)
    if not (np.isfinite([period, epoch, duration_hours]).all() and period > 0
            and 0 < duration_hours / 24 < period / 5):
        raise ValueError("Invalid period/duration or overlapping comparison windows.")
    if f.ndim != 3 or f.shape[0] != len(t) or q.shape != t.shape or mask.shape != f.shape[1:]:
        raise ValueError("Invalid time/flux/quality/aperture dimensions.")
    if not mask.any():
        raise ValueError("No observed pixels.")
    good = np.isfinite(t) & (q == 0) & np.isfinite(f[:, mask]).all(axis=1)
    t, f = t[good], f[good]
    if not len(t):
        return {"status": "insufficient_data", "events": 0, "good_cadences": 0}
    d = duration_hours / 24
    cycles = np.rint((t - epoch) / period).astype(np.int64)
    phase = (t - epoch - cycles * period) / d
    stacks = []
    counts = np.zeros(3, dtype=int)
    profiles = []
    for n in np.unique(cycles):
        idx = cycles == n
        # symmetric baseline bands separated from transit edges
        bands = [idx & (phase >= -2) & (phase < -.75),
                 idx & (np.abs(phase) <= .5),
                 idx & (phase > .75) & (phase <= 2)]
        if min(np.count_nonzero(x) for x in bands) < 2:
            continue
        a, b, c = [f[x][:, mask].mean(axis=0) for x in bands]
        ta, tb, tc = [t[x].mean() for x in bands]
        w = (tb - ta) / (tc - ta)
        diff = (1 - w) * a + w * c - b
        stacks.append(np.stack([a, b, c, diff]))
        counts += [np.count_nonzero(x) for x in bands]
        profiles.append([float((tb - epoch - n * period)*24),float(np.sum(diff))])
    if len(stacks) < MIN_EVENTS:
        return {"status": "insufficient_data", "events": len(stacks), "good_cadences": len(t)}
    stacked = np.stack(stacks)
    mean = stacked.mean(axis=0)
    sem = stacked[:, 3].std(axis=0, ddof=1) / np.sqrt(len(stacked))
    def image(a):
        arr = np.full(mask.shape, np.nan)
        arr[mask] = a
        return [[round(float(v), 6) if np.isfinite(v) else None for v in row] for row in arr]
    peak_i = int(np.argmax(mean[3]))
    peak_y, peak_x = np.argwhere(mask)[peak_i]
    strength = float(mean[3, peak_i] / sem[peak_i]) if sem[peak_i] > 0 else 0.0
    return {"status": "measured", "events": len(stacks), "good_cadences": len(t),
            "cadences": counts.tolist(), "before": image(mean[0]), "during": image(mean[1]),
            "after": image(mean[2]), "difference": image(mean[3]), "difference_sem": image(sem),
            "peak": {"x": int(peak_x), "y": int(peak_y), "loss": float(mean[3, peak_i]),
                     "descriptive_strength": strength},
            "flux_unit": "electrons/second",
            "windows_duration_units": [[-2,-.75],[-.5,.5],[.75,2]],
            "matched_event_loss": profiles}


def analyze_tpf(path, period, epoch, duration_hours):
    path = Path(path)
    if path.suffix == '.gz':
        with gzip.open(path,'rb') as stream: stream.read()  # CRC check
    with fits.open(path, checksum=False, memmap=False) as h:
        # Read metadata from the same observed pixel stamp, not a chart center.
        header, aperture, data = h[0].header, h[2].data, h[1].data
        if h[1].header.get("BJDREFI") != 2454833 or h[1].header.get("BJDREFF") != 0:
            raise ValueError("Expected Kepler BKJD timestamps.")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FITSFixedWarning)
            wcs = WCS(h[2].header).celestial
        if not wcs.has_celestial:
            raise ValueError("No celestial WCS in aperture header.")
        ra, dec = float(header["RA_OBJ"]), float(header["DEC_OBJ"])
        x, y = [float(v) for v in wcs.world_to_pixel_values(ra, dec)]
        if not np.isfinite([x,y]).all() or not (-.5 <= x <= aperture.shape[1]-.5 and -.5 <= y <= aperture.shape[0]-.5):
            raise ValueError("Catalog target is outside recorded stamp.")
        result = compare_frames(data["TIME"], data["FLUX"], data["QUALITY"],
                                period, epoch, duration_hours, (aperture & 1) != 0)
        result.update({"kic": int(header["KEPLERID"]), "quarter": int(header["QUARTER"]),
                       "filename": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                       "period_days": period, "epoch_bkjd": epoch, "duration_hours": duration_hours,
                       "target": {"x": x, "y": y, "ra_deg": ra, "dec_deg": dec},
                       "aperture": ((aperture & 2) != 0).tolist(),
                       "shape": list(aperture.shape),
                       "hdu_checksum_results": [x.verify_checksum() for x in h]})
        if result["status"] == "measured":
            p = result["peak"]
            p["distance_pixels"] = float(np.hypot(p["x"]-x,p["y"]-y))
            p["distance_arcsec"] = float(wcs.pixel_to_world(p["x"],p["y"]).separation(wcs.pixel_to_world(x,y)).arcsec)
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    p.add_argument("--period",type=float,required=True)
    p.add_argument("--epoch",type=float,required=True)
    p.add_argument("--duration",type=float,required=True,help="hours")
    args=p.parse_args()
    print(json.dumps(analyze_tpf(args.file,args.period,args.epoch,args.duration),allow_nan=False,indent=2))


if __name__ == "__main__":
    main()
