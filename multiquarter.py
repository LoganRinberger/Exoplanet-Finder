"""Experimental Q13–15 search. Catalog-free search; independent model weights."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from prepare import MAST, fold
from search_transits import parse_kic, frequency_grid, BANDS, DURATIONS_H, MIN_SNR, MIN_POINTS, MIN_EVENTS, cnn_score
from retrieve_multiquarter import QUARTER_STAMPS
ROOT=Path(__file__).resolve().parent
SCOPE="Experimental multi-quarter BLS, not discovery or confirmation. CNN score is not calibrated. Quarter-specific noise weights; missing quarters disclosed."
def robust_noise(y):
    return max(float(1.4826*np.median(np.abs(y-np.median(y)))),1e-7)

def quarter_series(kic,quarter,cache):
    kid=f'{int(kic):09d}'
    name=f'kplr{kid}-{QUARTER_STAMPS[quarter]}_llc.fits'
    p=cache/name
    with fits.open(p,memmap=False) as h:
        if int(h[0].header['KEPLERID'])!=kic or int(h[0].header['QUARTER'])!=quarter:
            raise ValueError('FITS identity mismatch')
        d=h['LIGHTCURVE'].data; hdr=h['LIGHTCURVE'].header
        good=(d['SAP_QUALITY']==0)&np.isfinite(d['TIME'])&np.isfinite(d['PDCSAP_FLUX'])
        t=np.asarray(d['TIME'][good],float)+float(hdr['BJDREFI'])+float(hdr.get('BJDREFF',0))-2454833.
        raw=np.asarray(d['PDCSAP_FLUX'][good],float)
    ix=np.argsort(t); t,raw=t[ix],raw[ix]
    if len(t)<500 or np.any(np.diff(t)<=0) or np.median(raw)<=0: raise ValueError('unusable quarter')
    y=raw/np.median(raw)
    return t,y,{'quarter':quarter,'url':f'{MAST}{kid[:4]}/{kid}/{name}','sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'samples':len(t)}

def flatten_segments(t,y,window=2.):
    """Local medians per contiguous segment, never interpolating across long gaps."""
    flat=np.empty_like(y)
    for part in np.split(np.arange(len(t)),np.flatnonzero(np.diff(t)>.75)+1):
        ti,yi=t[part],y[part]
        lo=np.searchsorted(ti,ti-window/2)
        hi=np.searchsorted(ti,ti+window/2,side='right')
        trend=np.array([np.median(yi[a:b]) for a,b in zip(lo,hi)])
        if not np.all(np.isfinite(trend)&(trend>0)): raise ValueError('invalid local trend')
        flat[part]=yi/trend-1.
    return flat

def read_quarters(kic,cache=ROOT/'cache',quarters=(13,14,15)):
    blocks=[]; sources=[]; missing=[]
    for q in quarters:
        try: t,y,src=quarter_series(kic,q,cache); flat=flatten_segments(t,y)
        except (OSError,ValueError,KeyError,IndexError) as e:
            missing.append({'quarter':q,'reason':str(e)}); continue
        noise=robust_noise(flat)
        # Drop large upward outliers only (a real negative transit is not clipped).
        keep=flat<=np.median(flat)+8*noise
        if keep.sum()<500:
            missing.append({'quarter':q,'reason':'insufficient retained cadences'}); continue
        src.update({'noise_ppm':noise*1e6,'retained':int(keep.sum()),'removed_positive':int((~keep).sum())})
        sources.append(src)
        blocks.append((t[keep],y[keep],flat[keep],np.full(keep.sum(),noise),np.full(keep.sum(),q)))
    if not blocks: return None,sources,missing
    arrays=tuple(np.concatenate(x) for x in zip(*blocks))
    ix=np.argsort(arrays[0])
    if np.any(np.diff(arrays[0][ix])<=0): raise ValueError('duplicate observation times')
    return tuple(x[ix] for x in arrays),sources,missing

def best_trial(t,flat,dy):
    # Adaptive frequency spacing bounded by full observation span.
    model=BoxLeastSquares(t,flat,dy=dy)
    best=None
    for lo,hi in BANDS:
        durations=DURATIONS_H[DURATIONS_H/24<lo/4]/24
        fit=model.power(frequency_grid(lo,hi,float(np.ptp(t))),durations,objective='snr',oversample=10)
        valid=np.isfinite(fit.power)&(fit.depth>0)
        if not valid.any():continue
        i=int(np.argmax(np.where(valid,fit.power,-np.inf)))
        r={k:float(getattr(fit,k)[i]) for k in ('period','transit_time','duration','depth','depth_snr')}
        if best is None or r['depth_snr']>best['depth_snr']:best=r
    return best

def diagnostic(t,flat,dy,quarters,p,epoch,duration):
    phase=fold(t,p,epoch); inside=np.abs(phase)<=duration/2
    n=np.rint((t-epoch)/p).astype(int)
    vals=[]
    for q in np.unique(quarters):
        qmask=quarters==q; a=qmask&inside; b=qmask&(np.abs(phase)>duration)
        if a.sum()>=3 and b.sum()>=10:
            depth=float(np.median(flat[b])-np.median(flat[a]))
            vals.append({'quarter':int(q),'events':int(len(np.unique(n[a]))),'depth_ppm':depth*1e6,'positive_depth':bool(depth>0)})
    depths=[]
    for parity in (0,1):
        mask=inside&(n%2==parity)
        depths.append(float(-np.median(flat[mask])*1e6) if mask.sum()>=3 else None)
    return vals,depths

def search(query,cache=ROOT/'cache',weights=ROOT/'results/multiquarter_cnn.npz',*,count=3,include_series=False,quarters=(13,14,15)):
    kic=parse_kic(query)
    if not 1<=count<=3: raise ValueError('choose 1 to 3 candidates')
    report={'kic':kic,'scope':SCOPE,'candidates':[],'period_range_days':[.4,16.],'trial_durations_hours':DURATIONS_H.tolist(),'screen_min_depth_snr':MIN_SNR}
    try: data,sources,missing=read_quarters(kic,cache,quarters)
    except ValueError as e: return {**report,'status':'observation_unavailable','detail':str(e)}
    report.update({'source':'; '.join(x['url'] for x in sources),'sources':sources,'missing_quarters':missing,'quarters_used':[x['quarter'] for x in sources]})
    if data is None:return {**report,'status':'missing_local_fits','detail':'No usable Q13–15 FITS saved locally.'}
    t,y,flat,dy,qs=data
    if len(sources)<2:return {**report,'status':'insufficient_quarters','detail':'Multi-quarter mode requires at least two usable quarters.'}
    keep=np.ones(len(t),bool)
    for rank in range(1,count+1):
        if keep.sum()<500:break
        trial=best_trial(t[keep],flat[keep],dy[keep])
        if trial is None:break
        p,e,d=trial['period'],trial['transit_time'],trial['duration']
        phase=fold(t,p,e); inside=(np.abs(phase)<=d/2)&keep
        events=len(np.unique(np.rint((t[inside]-e)/p)))
        perq,odd_even=diagnostic(t,flat,dy,qs,p,e,d)
        reasons=[]
        if trial['depth_snr']<MIN_SNR: reasons.append('below experimental strength cutoff')
        if inside.sum()<MIN_POINTS or events<MIN_EVENTS: reasons.append('too few observed cadences/events')
        c={'rank':rank,'period_days':p,'epoch_bkjd':e,'duration_hours':d*24,'depth_ppm':trial['depth']*1e6,'bls_depth_snr':trial['depth_snr'],'in_transit_samples':int(inside.sum()),'observed_events':events,'screen_status':'below_screen' if reasons else 'screened_in','screen_reasons':reasons,'quarter_checks':perq,'odd_even_depth_ppm':odd_even,'cnn_status':'not_scored','cnn_score':None}
        if not reasons:c.update(cnn_score(t,1+flat,c,weights))
        report['candidates'].append(c)
        if reasons:break
        keep &= np.abs(phase)>.75*d
    report.update(status='searched',samples=len(t),baseline_days=float(np.ptp(t)),fits_sha256='; '.join(x['sha256'] for x in sources))
    if include_series:report['series']={'time_bkjd':t.tolist(),'flux_ppm':((y-1)*1e6).tolist(),'detrended_ppm':(flat*1e6).tolist()}
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('kic');p.add_argument('--count',type=int,default=3);p.add_argument('--include-series',action='store_true')
    a=p.parse_args();r=search(a.kic,count=a.count,include_series=a.include_series);print(json.dumps(r,indent=2,allow_nan=False));raise SystemExit(0 if r['status']=='searched' else 2)
