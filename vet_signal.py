"""Offline entry point around the existing known-transit vetter."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

CATALOG_URL = "https://exoplanetarchive.ipac.caltech.edu/docs/PurposeOfKOITable.html"
LIMIT = "Known-event vetting only; no discovery or confirmation. Score is uncalibrated."


def select_signal(query, cache):
    """Match an exact Kepler name, KOI, or host ID in the bundled snapshot."""
    key = query.strip().casefold().removeprefix("kic ").strip()
    matches = {}
    for name in ("catalog.csv", "showcase.csv"):
        with (cache / name).open(newline="", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                keys = {row[k].strip().casefold() for k in
                        ("kepid", "kepoi_name", "kepler_name") if row[k].strip()}
                if key in keys:
                    matches[row["kepoi_name"]] = (row, name)
    return [matches[k] for k in sorted(matches)]


def report(query, cache=Path("cache"), weights=Path("results/transit_cnn.npz"), *, include_curves=False):
    trace = []
    outcome = {"query": query, "trace": trace, "score": None, "scope": LIMIT}
    try:
        matches = select_signal(query, cache)
    except (OSError, ValueError, KeyError, csv.Error):
        trace.append({"tool": "catalog_lookup", "result": "unavailable"})
        return {**outcome, "status": "catalog_unavailable"}
    trace.append({"tool": "catalog_lookup", "matches": len(matches)})
    if len(matches) != 1:
        return {**outcome, "status": "ambiguous" if matches else "not_in_snapshot",
                "matches": [r["kepoi_name"] for r, _ in matches]}
    row, snapshot = matches[0]
    outcome["archive"] = {
        "catalog": CATALOG_URL, "snapshot": snapshot, "koi": row["kepoi_name"],
        "kepid": int(row["kepid"]), "name": row["kepler_name"] or None,
        "disposition": row["koi_disposition"] or None,
        "stellar_eclipse_flag": row["koi_fpflag_ss"] == "1"
            if row["koi_fpflag_ss"] in ("0", "1") else None,
    }
    from prepare import target
    try:
        event = target(row, cache, offline=True)
    except FileNotFoundError:
        trace.append({"tool": "inspect_fits", "result": "missing_local_fits"})
        return {**outcome, "status": "missing_local_fits",
                "detail": "Not in this local cache; availability in MAST was not checked."}
    except (OSError, ValueError, KeyError) as error:
        trace.append({"tool": "inspect_fits", "result": "unusable_fits"})
        return {**outcome, "status": "unusable_fits", "detail": str(error)}
    outcome["evidence"] = {
        "mast": event["sources"], "period_days": event["period"],
        "epoch_bkjd": event["epoch_bkjd"], "duration_hours": event["duration_h"],
        "global_coverage": event["global_coverage"], "local_coverage": event["local_coverage"],
    }
    if include_curves:
        outcome["curves"] = {name: event[f"{name}_curve"].tolist() for name in ("global", "local")}
    trace.append({"tool": "inspect_fits", "result": "ok"})
    import io
    import numpy as np
    from numpy_cnn import TinyCNN, views, sigmoid
    model = TinyCNN()
    try:
        data = weights.read_bytes()
        with np.load(io.BytesIO(data), allow_pickle=False) as w:
            model.params = {k: w[k] for k in model.params}
        parts = views({k: np.asarray([event[k]]) for k in
                       ("noise", "global_curve", "local_curve")})
        score = sigmoid(model.forward(*parts)).item()
        if not np.isfinite(score):
            raise ValueError("nonfinite score")
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        trace.append({"tool": "score_known_signal", "result": "unavailable"})
        return {**outcome, "status": "model_unavailable"}
    trace.append({"tool": "score_known_signal", "result": "ok"})
    return {**outcome, "status": "scored", "score": score,
            "weights_sha256": hashlib.sha256(data).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="Exact Kepler name, KOI, or KIC host ID")
    parser.add_argument("--cache", type=Path, default=Path("cache"))
    parser.add_argument("--weights", type=Path, default=Path("results/transit_cnn.npz"))
    args = parser.parse_args()
    result = report(args.query, args.cache, args.weights)
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result["status"] == "scored" else 2


if __name__ == "__main__":
    raise SystemExit(main())
