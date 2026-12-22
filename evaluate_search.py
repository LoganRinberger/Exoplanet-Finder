"""Evaluate already-frozen discovery search; catalog used only after searching."""
import csv
import json
from pathlib import Path
from search_transits import search

ROOT=Path(__file__).resolve().parent
def evaluate(rows):
    results = []
    # Search all host series first, without supplying a label or ephemeris.
    for row in rows:
        kic=int(row["kepid"])
        output=search(kic, include_series=False)
        results.append((row,output))
        print("searched", kic, output["status"], flush=True)
    checks=[]
    for row, output in results:
        period=float(row["koi_period"])
        epoch=float(row["koi_time0bk"])
        dur=float(row["koi_duration"])/24
        entries=[]
        for c in output["candidates"]:
            p=c["period_days"]
            delta=abs(p/period-1)
            # A timing comparison at the same cycle as the inferred epoch.
            phase_error=abs(((c["epoch_bkjd"]-epoch+period/2)%period)-period/2)
            match=delta<=.01 and phase_error<=max(dur/2,c["duration_hours"]/48)
            alias=any(abs(p/period-ratio)/ratio<=.01 for ratio in (.5,2.))
            entries.append({"rank":c["rank"], "period_days":p,"epoch_bkjd":c["epoch_bkjd"],
                            "period_error_pct":delta*100,"center_error_hours":phase_error*24,
                            "timing_match":match,"period_alias":alias,
                            "screen_status":c["screen_status"],"cnn_score":c["cnn_score"],
                            "bls_depth_snr":c["bls_depth_snr"]})
        recovered=[c for c in entries if c["timing_match"] and c["screen_status"]=="screened_in"]
        checks.append({"kic":int(row["kepid"]),"koi":row["kepoi_name"],
                       "catalog_disposition":row["koi_disposition"],"catalog_period_days":period,
                       "status":output["status"],"top1_timing_match":bool(recovered and recovered[0]["rank"]==1),
                       "top3_timing_match":bool(recovered),"matched_candidate_cnn_score":recovered[0]["cnn_score"] if recovered else None,
                       "candidates":entries})
    return checks

if __name__=="__main__":
    rows=list(csv.DictReader((ROOT/"results/blind_frozen_targets.csv").open()))
    pilot_ids={"11904151","3547091"}
    pilot_rows=[r for r in csv.DictReader((ROOT/"cache/catalog.csv").open()) if r["kepid"]=="3547091" and r["kepoi_name"]=="K01177.01"]
    pilot_rows += [r for r in csv.DictReader((ROOT/"cache/showcase.csv").open()) if r["kepid"]=="11904151" and r["kepler_name"]=="Kepler-10 b"]
    result={"criteria":"period within 1%, center within half the larger duration, screened in; no catalog timing used by search. Alias not counted. Six preselected stars excluded from CNN train/validation/test and showcases; enriched planet/eclipses, not blind survey sample.","pilot":evaluate(pilot_rows),"fresh":evaluate(rows)}
    (ROOT/"results/blind_evaluation.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    for group in ("pilot","fresh"):
        print(group, sum(r["top1_timing_match"] for r in result[group]),sum(r["top3_timing_match"] for r in result[group]),len(result[group]))
        for r in result[group]:
            print(r["kic"],r["catalog_disposition"],r["catalog_period_days"], [(round(c["period_days"],5),c["timing_match"],c["cnn_score"]) for c in r["candidates"]])
