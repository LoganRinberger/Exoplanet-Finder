"""Retrieve and log verified Q13–15 for the frozen consistent-model cohort."""
import csv,json,concurrent.futures
from pathlib import Path
from retrieve_multiquarter import retrieve,QUARTER_STAMPS
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    rows=list(csv.DictReader((ROOT/'results/consistent_cohort.csv').open()))
    pairs=[(int(r['kepid']),q) for r in rows for q in QUARTER_STAMPS]
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool,(ROOT/'results/consistent_download.jsonl').open('w') as log:
        tasks={pool.submit(retrieve,k,q,ROOT/'cache'):(k,q) for k,q in pairs}
        for task in concurrent.futures.as_completed(tasks):
            r=task.result()
            log.write(json.dumps(r)+'\n');log.flush()
            print(r['kepid'],r['quarter'],r['status'],r.get('error',''),flush=True)
