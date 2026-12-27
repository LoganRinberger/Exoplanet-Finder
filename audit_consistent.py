"""Frozen fresh blind-search audit: compare scores at matched searched timings."""
import csv,json,hashlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from multiquarter import search
from search_transits import cnn_score
from evaluate_multiquarter import compare
ROOT=Path(__file__).resolve().parent
def audit(row):
    k=int(row['kepid']); out=ROOT/'results'
    r=search(k,weights=out/'consistent_cnn.npz',include_series=True)
    # Timings were selected before using catalog ephemerides.
    ref=compare(row,r)
    item={'kepid':k,'label':row['koi_disposition'],'catalog_period':float(row['koi_period']),'timing':ref,'scores':None}
    if ref['hit']:
        cand=next(c for c in r['candidates'] if c['rank']==ref['rank'])
        t=np.asarray(r['series']['time_bkjd']);y=1+np.asarray(r['series']['detrended_ppm'])/1e6
        item['scores']={name:cnn_score(t,y,cand,out/weights)['cnn_score'] for name,weights in [('original','transit_cnn.npz'),('prior_multi','multiquarter_cnn.npz'),('consistent','consistent_cnn.npz')]}
        item['candidate']=cand
    return item
if __name__=='__main__':
    p=ROOT/'results/consistent_blind_audit.csv'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==(p.parent/'consistent_blind_audit.sha256').read_text().split()[0]
    rows=list(csv.DictReader(p.open()))
    output=[]
    with ProcessPoolExecutor(max_workers=3) as pool:
        for r in pool.map(audit,rows):
            output.append(r);print(r['kepid'],r['label'],r['timing']['status'],r['timing']['hit'],r['scores'],flush=True)
    (p.parent/'consistent_blind_audit.json').write_text(json.dumps(output,indent=2,allow_nan=False))
