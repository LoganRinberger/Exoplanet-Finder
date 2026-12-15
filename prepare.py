"""Fetch the public Kepler pilot and produce phase-folded NumPy arrays."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import random
import time
from urllib.parse import urlencode
from urllib.request import urlopen
import numpy as np

ARCHIVE = 'https://exoplanetarchive.ipac.caltech.edu/TAP/sync?'
MAST = 'https://archive.stsci.edu/missions/kepler/lightcurves/'
CAT = '''select d.kepid,d.kepoi_name,d.koi_period,d.koi_time0bk,d.koi_duration,
d.koi_pdisposition,d.koi_fpflag_ss,c.koi_disposition,c.kepler_name
from q1_q17_dr25_koi d join cumulative c on d.kepoi_name=c.kepoi_name
where d.koi_period between 0.4 and 16 and d.koi_duration between 0.3 and 15
and ((c.koi_disposition='CONFIRMED' and d.koi_fpflag_ss=0)
or (c.koi_disposition='FALSE POSITIVE' and d.koi_fpflag_ss=1))'''
SHOW = '''select kepid,kepoi_name,kepler_name,koi_period,koi_time0bk,koi_duration,
koi_disposition,koi_fpflag_ss from cumulative
where kepler_name='Kepler-90 i' or kepler_name='Kepler-10 b' '''
QUARTERS = ('2012277125453',)  # Kepler Q14, long cadence.
SEED = 439
EPS = 1e-10

def fetch(url, dest):
    if not dest.exists():
        for attempt in range(2):
            try:
                with urlopen(url, timeout=20) as response:
                    payload = response.read()
                if not payload or payload.startswith((b'<?xml', b'<!DOCTYPE', b'<html')):
                    raise ValueError('Archive did not return the requested file')
                dest.write_bytes(payload)
                break
            except Exception as e:
                if getattr(e, 'code', None) == 404 or attempt == 1:
                    raise
                time.sleep(1.0)
    return dest

def catalog(cache):
    for name, query in [('catalog', CAT), ('showcase', SHOW)]:
        p = cache / (name + '.csv')
        fetch(ARCHIVE + urlencode({'query':query, 'format':'csv'}), p)
        with p.open() as f:
            rows = list(csv.DictReader(f))
            if not rows or not {'kepid','kepoi_name','koi_disposition'} <= rows[0].keys():
                raise ValueError('Unexpected Archive catalog schema')
        yield rows

def select_rows(rows, exclude, per_class):
    """Sample overlapping period buckets, one candidate per stellar target."""
    rng = random.Random(SEED)
    rows = sorted(rows, key=lambda x: (int(x['kepid']),x['kepoi_name']))
    rng.shuffle(rows)
    by_kic={}
    for r in rows:
        k=int(r['kepid'])
        if k not in exclude and r['koi_time0bk'] and r['koi_duration']:
            by_kic.setdefault(k,r)
    selected=[]
    for lo,hi in zip([.4,1.2,3,6,10],[1.2,3,6,10,16.0001]):
        sub=[[r for r in by_kic.values() if lo<=float(r['koi_period'])<hi and
              (r['koi_disposition']=='CONFIRMED')==bool(label)] for label in (0,1)]
        n=min(per_class//5, *map(len,sub))
        for g in sub:
            selected.extend(rng.sample(g,n))
    rng.shuffle(selected)
    return selected

def fold(t, period, epoch):
    if not np.isfinite(period) or period <= 0:
        raise ValueError('period must be positive')
    return ((t - epoch + period/2) % period) - period/2

def bin_view(x, y, lo, hi, count):
    edges=np.linspace(lo,hi,count+1)
    center=(edges[1:]+edges[:-1])/2
    ix=np.searchsorted(edges,x,side='right')-1
    values=np.full(count,np.nan)
    for i in np.unique(ix[(ix>=0)&(ix<count)]):
        values[i]=np.median(y[ix==i])
    good=np.isfinite(values)
    if np.mean(good)<.66:
        raise ValueError(f'insufficient coverage: {good.sum()}/{count} bins')
    return center,np.interp(center,center[good],values[good]),float(np.mean(good))

def preprocess(t, y, period, epoch, duration_d):
    good=np.isfinite(t)&np.isfinite(y)
    t,y=t[good],y[good]
    if len(t)<500 or np.ptp(t)/period<3 or not 0<duration_d<period/4:
        raise ValueError('insufficient data or invalid ephemeris')
    phase=fold(t,period,epoch)
    outside=np.abs(phase)>duration_d
    base=np.median(y[outside])
    if not np.isfinite(base) or base<=0:
        raise ValueError('invalid flux baseline')
    relative=y/base-1
    # Normalize the model inputs by a single out-of-transit noise estimate.
    # Keep relative flux in the plot; scaling is shared by both model branches.
    out=relative[outside]
    noise=max(1.4826*np.median(np.abs(out-np.median(out))), 1e-5)
    _,global_flux,gcov=bin_view(phase/period,relative,-.5,.5,101)
    _,local_flux,lcov=bin_view(phase/duration_d,relative,-2.5,2.5,41)
    return global_flux,local_flux,noise,gcov,lcov

def target(row, cache, offline=False):
    from astropy.io import fits
    kid=f"{int(row['kepid']):09d}"
    files = []
    times, fluxes = [], []
    for stamp in QUARTERS:
        name=f'kplr{kid}-{stamp}_llc.fits'
        src=MAST+f'{kid[:4]}/{kid}/{name}'
        p=cache/name
        if offline and not p.exists():raise FileNotFoundError(f"{name} was not in the cached archive snapshot")
        p=fetch(src,p)
        with fits.open(p, memmap=False) as h:
            if int(h[0].header['KEPLERID'])!=int(kid):
                raise ValueError('target ID mismatch')
            d=h['LIGHTCURVE'].data
            hdr=h['LIGHTCURVE'].header
            zero=float(hdr['BJDREFI']) + float(hdr.get('BJDREFF',0))-2454833.0
            good=(d['SAP_QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME'])
            flux=np.asarray(d['PDCSAP_FLUX'][good],dtype=float)
            if len(flux)==0 or not np.median(flux)>0:
                raise ValueError('no usable flux')
            times.append(np.asarray(d['TIME'][good],dtype=float)+zero)
            fluxes.append(flux/np.median(flux))
            files.append(src)
    period,epoch,duration=map(float,(row['koi_period'],row['koi_time0bk'],row['koi_duration']))
    g,l,n,cg,cl=preprocess(np.concatenate(times),np.concatenate(fluxes),period,epoch,duration/24)
    return {'kepid':int(kid),'koi':row['kepoi_name'].strip(),'name':row['kepler_name'].strip(),
        'label':int(row['koi_disposition']=='CONFIRMED'), 'period':period,'duration_h':duration,
        'epoch_bkjd':epoch,'noise':n,'global_coverage':cg,'local_coverage':cl,
        'global_curve':g,'local_curve':l,'sources':';'.join(files)}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--cache',type=Path,default=Path('cache'))
    ap.add_argument('--output',type=Path,default=Path('results'))
    ap.add_argument('--per-class',type=int,default=120)
    ap.add_argument('--offline',action='store_true',help='require existing catalog and FITS snapshot')
    args=ap.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    if args.offline and any(not (args.cache/n).exists() for n in ('catalog.csv','showcase.csv')):
        ap.error('offline requires the saved catalog and showcase CSVs')
    rows,show=catalog(args.cache)
    # NASA PS table, Shallue & Vanderburg BJD-TDB epoch 2455644.3488.
    if not any(r['kepler_name'] == 'Kepler-90 i' for r in show):
        show.append({'kepid':'11442793','kepoi_name':'K00351.08','kepler_name':'Kepler-90 i',
                     'koi_period':'14.44912','koi_time0bk':'811.3488','koi_duration':'2.8',
                     'koi_disposition':'CONFIRMED'})
    reserved={int(r['kepid']) for r in show}
    chosen=select_rows(rows,reserved,args.per_class)
    def process(row):
        try:
            return target(row,args.cache,args.offline)
        except Exception as e:
            return {'kepid':row['kepid'], 'koi':row['kepoi_name'], 'error':str(e)}
    print(f'Catalog {len(rows)} rows; {len(chosen)} matched targets and {len(show)} showcase signals',flush=True)
    with ThreadPoolExecutor(max_workers=12) as pool:
        training=list(pool.map(process,chosen))
        demo=list(pool.map(process,show))
    errors=[r for r in training+demo if 'error' in r]
    for tag,items in [('pilot',training),('showcase',demo)]:
        clean=[r for r in items if 'error' not in r]
        if not clean:
            print(f'{tag}: no eligible cases',flush=True)
            continue
        np.savez_compressed(args.output/f'{tag}.npz', **{k:np.asarray([r[k] for r in clean]) for k in clean[0]})
        print(f'{tag}: accepted {len(clean)}/{len(items)}; planet={sum(r["label"] for r in clean)}; eclipse={sum(not r["label"] for r in clean)}',flush=True)
    with (args.output/'exclusions.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['kepid','koi','error']);w.writeheader();w.writerows(errors)

if __name__=='__main__':
    main()
