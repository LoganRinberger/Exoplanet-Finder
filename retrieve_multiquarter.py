"""Download and verify individual public Kepler observations (no label input to search)."""
import csv, hashlib, io, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
from astropy.io import fits
from prepare import MAST
ROOT=Path(__file__).resolve().parent
QUARTER_STAMPS={13:'2012179063303',14:'2012277125453',15:'2013011073258'}
def retrieve(kic,quarter,cache):
    kid=f'{int(kic):09d}'
    name=f'kplr{kid}-{QUARTER_STAMPS[quarter]}_llc.fits'
    url=f'{MAST}{kid[:4]}/{kid}/{name}'
    p=cache/name
    row={'kepid':kic,'quarter':quarter,'filename':name,'url':url}
    try:
        if p.exists(): b=p.read_bytes()
        else:
            with urlopen(url,timeout=28) as resp: b=resp.read(4_000_001)
        if len(b)>4_000_000: raise ValueError('unexpected FITS size')
        with fits.open(io.BytesIO(b),memmap=False) as h:
            if int(h[0].header['KEPLERID'])!=int(kic) or int(h[0].header['QUARTER'])!=quarter: raise ValueError('identity mismatch')
            if 'PDCSAP_FLUX' not in h['LIGHTCURVE'].columns.names: raise ValueError('missing photometry')
            if str(h[0].header.get('OBSMODE','')).lower()!='long cadence': raise ValueError('not long cadence')
        if not p.exists():
            tmp=p.with_suffix('.part'); tmp.write_bytes(b); tmp.replace(p)
        return {**row,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'status':'verified'}
    except Exception as e: return {**row,'status':'unavailable','error':str(e)}
if __name__=='__main__':
    rows=list(csv.DictReader((ROOT/'results/multiquarter_cohort.csv').open()))
    old=list(csv.DictReader((ROOT/'results/blind_frozen_targets.csv').open()))
    ids=[11904151,3547091]+[int(r['kepid']) for r in old]+[int(r['kepid']) for r in rows]
    pairs=[(k,q) for k in ids for q in QUARTER_STAMPS]
    with ThreadPoolExecutor(max_workers=12) as pool, (ROOT/'results/multiquarter_download.jsonl').open('w') as log:
        for r in pool.map(lambda p:retrieve(*p,ROOT/'cache'),pairs):
            print(r['kepid'],r['quarter'],r['status'],r.get('error',''),flush=True)
            log.write(json.dumps(r)+'\n');log.flush()
