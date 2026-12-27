"""No reference ephemerides or labels are read during retrieval or search."""
import concurrent.futures as cf, hashlib, io, json, time, os
from pathlib import Path
from urllib.request import urlopen
from astropy.io import fits
from retrieve_multiquarter import QUARTER_STAMPS, retrieve
from precision_search import search
from search_transits import cnn_score
import numpy as np
ROOT=Path(__file__).resolve().parent;R=ROOT/'results';CACHE=ROOT/'final-observations'
def sha(b):return hashlib.sha256(b).hexdigest()
def download(pair):
    k,q=pair;kid=f'{k:09d}';name=f'kplr{kid}-{QUARTER_STAMPS[q]}_llc.fits'
    url=f'https://stpubdata.s3.amazonaws.com/kepler/public/lightcurves/{kid[:4]}/{kid}/{name}'
    path=CACHE/name
    err=None
    for attempt in range(2):
        try:
            if path.exists():b=path.read_bytes()
            else:
                with urlopen(url,timeout=25) as response:b=response.read(4_000_001)
            if len(b)>4_000_000:raise ValueError('unexpected size')
            with fits.open(io.BytesIO(b),memmap=False) as h:
                assert int(h[0].header['KEPLERID'])==k and int(h[0].header['QUARTER'])==q
                assert str(h[0].header['OBSMODE']).lower()=='long cadence'
                assert 'PDCSAP_FLUX' in h['LIGHTCURVE'].columns.names
            if not path.exists():path.write_bytes(b)
            return dict(kepid=k,quarter=q,filename=name,url=url,status='verified',sha256=sha(b),bytes=len(b))
        except Exception as e:
            err=str(e)
            if getattr(e,'code',None) in (403,404):break
    # Both official archive routes attempted before calling file unavailable.
    fallback=retrieve(k,q,CACHE);fallback['aws_error']=err
    return fallback
def one(k):
    r=search(k,CACHE,include_series=True)
    if r['status']=='searched':
        series=r['series'];t=np.asarray(series['time_bkjd']);f=1+np.asarray(series['detrended_ppm'])/1e6
        for c in r['candidates']:
            c['default_cnn_score']=None
            if c['screen_status']=='screened_in':
                c['default_cnn_score']=cnn_score(t,f,c,R/'multiquarter_cnn.npz').get('cnn_score')
    return r
def run():
    freeze=json.loads((R/'final_freeze.json').read_text())
    for p,v in freeze['sha256'].items():
        if p.endswith('final_reference_answers.csv'):continue  # do not read label file in blind stage
        assert sha((ROOT/p).read_bytes())==v,p
    ids=json.loads((R/'final_blind_ids.json').read_text());CACHE.mkdir(exist_ok=True)
    if not (R/'final_observation_manifest.json').exists():
        with cf.ThreadPoolExecutor(max_workers=16) as pool:
            records=[]
            for r in pool.map(download,[(k,q) for k in ids for q in QUARTER_STAMPS]):
                records.append(r);print('download',r['kepid'],r['quarter'],r['status'],r.get('error',''),flush=True)
        (R/'final_observation_manifest.json').write_text(json.dumps(records,indent=2))
    else:records=json.loads((R/'final_observation_manifest.json').read_text())
    for r in records:
        if r['status']=='verified':assert sha((CACHE/r['filename']).read_bytes())==r['sha256']
    d=R/'final_predictions';d.mkdir(exist_ok=True)
    pending=[k for k in ids if not (d/f'{k}.json').exists()]
    with cf.ProcessPoolExecutor(max_workers=6) as pool:
        futures={pool.submit(one,k):k for k in pending}
        for future in cf.as_completed(futures):
            k=futures[future]
            r=future.result()
            p=d/f'{k}.json';p.write_text(json.dumps(r,allow_nan=False))
            print('blind',k,r['status'],len(r['candidates']),flush=True)
    manifest={p.name:sha(p.read_bytes()) for p in sorted(d.glob('*.json'))}
    assert len(manifest)==len(ids)
    (R/'final_prediction_freeze.json').write_text(json.dumps(manifest,indent=2))
    print('Predictions sealed',len(manifest),flush=True)
if __name__=='__main__':run()
