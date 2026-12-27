"""Get Q13–15 public FITS for the new frozen precision experiment."""
import csv,json,concurrent.futures
from pathlib import Path
from retrieve_multiquarter import retrieve,QUARTER_STAMPS
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    with (ROOT/'results/precision_cohort.csv').open() as f:rows=list(csv.DictReader(f))
    pairs=[(int(r['kepid']),q) for r in rows for q in QUARTER_STAMPS]
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool,(ROOT/'results/precision_download.jsonl').open('w') as log:
        for future in concurrent.futures.as_completed([pool.submit(retrieve,k,q,ROOT/'cache') for k,q in pairs]):
            r=future.result();print(r['kepid'],r['quarter'],r['status'],r.get('error',''),flush=True);log.write(json.dumps(r)+'\n');log.flush()
