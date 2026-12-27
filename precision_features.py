"""Physical evidence for vetting already-proposed transit timings, from local actual FITS."""
from pathlib import Path
import numpy as np
from astropy.io import fits
from multiquarter import read_quarters,robust_noise
from retrieve_multiquarter import QUARTER_STAMPS
from prepare import fold
from search_transits import cnn_score
ROOT=Path(__file__).resolve().parent
# Fixed feature contract. Missing scientific measurements are represented by None.
FEATURES=('cnn_score','log_depth_ppm','primary_strength','odd_even_strength',
          'secondary_ratio','secondary_strength','quarter_agreement','event_agreement',
          'centroid_strength','centroid_quarters','event_count','quarter_count')
def finite(x):
    return float(x) if x is not None and np.isfinite(x) else None
def medstrength(values,floor=1e-8):
    """Robust median / scatter-of-events scale. Exploratory, not a calibrated sigma."""
    v=np.asarray(values,float)
    if len(v)<3:return None,None
    med=float(np.median(v));scale=max(robust_noise(v)/np.sqrt(len(v)),floor)
    return med, float(np.clip(med/scale,-100,100))
def event_differences(t,y,q,p,epoch,d):
    """Per observed event, compare transit median against nearby out-of-transit baseline."""
    phase=fold(t,p,epoch);cycle=np.rint((t-epoch)/p).astype(int)
    local=(np.abs(phase)<=min(2.5*d,p/2))&np.isfinite(y)
    ids=np.flatnonzero(local)
    if len(ids)==0:return []
    # Segment by quarter and cycle to avoid cross-quarter baselines.
    order=np.lexsort((cycle[ids],q[ids]));ids=ids[order]
    splits=np.flatnonzero((np.diff(cycle[ids])!=0)|(np.diff(q[ids])!=0))+1
    result=[]
    for part in np.split(ids,splits):
        a=part[np.abs(phase[part])<=d/2];b=part[np.abs(phase[part])>=.9*d]
        if len(a)>=2 and len(b)>=3:
            result.append((int(q[part[0]]),int(cycle[part[0]]),float(np.median(y[b])-np.median(y[a]))))
    return result
def odd_even(events):
    odd=np.array([x[2] for x in events if x[1]%2]);even=np.array([x[2] for x in events if not x[1]%2])
    if len(odd)<3 or len(even)<3:return None
    scale=max(np.hypot(robust_noise(odd)/np.sqrt(len(odd)),robust_noise(even)/np.sqrt(len(even))),1e-7)
    return min(100.,float(abs(np.median(odd)-np.median(even))/scale))
def centroid_checks(kic,cache,quarters,p,epoch,d):
    """Flux-weighted centroid shift proxy, per quarter (not difference-image localization)."""
    result=[]; kid=f'{int(kic):09d}'
    for q in quarters:
        file=cache/f'kplr{kid}-{QUARTER_STAMPS[q]}_llc.fits'
        try:
            with fits.open(file,memmap=False) as h:
                if int(h[0].header['KEPLERID'])!=int(kic) or int(h[0].header['QUARTER'])!=q:continue
                hd=h['LIGHTCURVE'];r=hd.data;hdr=hd.header
                valid=(r['SAP_QUALITY']==0)&np.isfinite(r['TIME'])&np.isfinite(r['MOM_CENTR1'])&np.isfinite(r['MOM_CENTR2'])
                t=np.asarray(r['TIME'][valid],float)+float(hdr['BJDREFI'])+float(hdr.get('BJDREFF',0))-2454833.
                x=np.asarray(r['MOM_CENTR1'][valid],float);y=np.asarray(r['MOM_CENTR2'][valid],float)
            qu=np.full(len(t),q)
            xs=event_differences(t,x,qu,p,epoch,d);ys=event_differences(t,y,qu,p,epoch,d)
            a,sx=medstrength([v[2] for v in xs],floor=1e-5);b,sy=medstrength([v[2] for v in ys],floor=1e-5)
            if sx is not None and sy is not None:
                result.append({'quarter':q,'events':min(len(xs),len(ys)),'shift_x_millipixel':-a*1000,'shift_y_millipixel':-b*1000,'strength':min(100.,float(np.hypot(sx,sy)))})
        except (OSError,ValueError,KeyError,IndexError):continue
    return result
def measure(kic,cache,p,epoch,d,weights=ROOT/'results/consistent_corrected_cnn.npz',prepared=None):
    if not all(np.isfinite([p,epoch,d])) or not .4<=p<=16.001 or not 0<d<p/4:raise ValueError('unsupported transit timing')
    data,sources,missing=prepared if prepared is not None else read_quarters(kic,cache)
    if data is None or len(sources)<2:return {'status':'insufficient_quarters','quarters':[x['quarter'] for x in sources],'missing':missing}
    t,y,flat,dy,q=data
    ev=event_differences(t,flat,q,p,epoch,d)
    if len(ev)<3:return {'status':'insufficient_events','quarters':[x['quarter'] for x in sources],'events':len(ev)}
    depth,strength=medstrength([v[2] for v in ev],floor=1e-7)
    # Same detrended folded input as the corrected CNN experiment.
    candidate={'period_days':p,'epoch_bkjd':epoch,'duration_hours':d*24}
    score=cnn_score(t,1+flat,candidate,weights)
    if score['cnn_score'] is None:return {'status':'cnn_unavailable','reason':score.get('cnn_status'),'events':len(ev)}
    oe=odd_even(ev)
    secondary=[]
    for frac in (.25,.375,.5,.625,.75):
        if min(frac,1-frac)*p<2*d:continue
        secondary_ev=event_differences(t,flat,q,p,epoch+frac*p,d)
        sd,ss=medstrength([v[2] for v in secondary_ev],floor=1e-7)
        if sd is not None:secondary.append({'phase':frac,'depth_ppm':sd*1e6,'strength':ss,'events':len(secondary_ev)})
    best=max(secondary,key=lambda x:x['strength']) if secondary else None
    quarter=[]
    for s in sources:
        qi=s['quarter'];values=[v[2] for v in ev if v[0]==qi]
        qd,z=medstrength(values,floor=1e-7)
        if qd is not None:quarter.append({'quarter':qi,'events':len(values),'depth_ppm':qd*1e6,'strength':z})
    qagree=sum(x['depth_ppm']>0 and x['strength']>=1.5 for x in quarter)/len(sources)
    eag=float(np.mean([v[2]>0 for v in ev]))
    cent=centroid_checks(kic,cache,[s['quarter'] for s in sources],p,epoch,d)
    cs=max((v['strength'] for v in cent),default=None)
    ratio=max(0.,best['depth_ppm'])/max(abs(depth)*1e6,10.) if best else None
    features={'cnn_score':score['cnn_score'],'log_depth_ppm':float(np.log1p(max(0,depth*1e6))),
             'primary_strength':strength,'odd_even_strength':oe,'secondary_ratio':min(100.,ratio) if ratio is not None else None,
             'secondary_strength':best['strength'] if best else None,'quarter_agreement':qagree,'event_agreement':eag,
             'centroid_strength':cs,'centroid_quarters':len(cent),'event_count':len(ev),'quarter_count':len(sources)}
    # Strong suspicious or missing evidence can move promising to review, never confirms a planet/non-planet.
    warnings=[]
    if depth<=0:warnings.append('No positive median primary depth')
    if len(quarter)<2 or sum(x['depth_ppm']>0 and x['strength']>=1.5 for x in quarter)<2:warnings.append('Primary dip not consistently supported in at least two quarters')
    if oe is None:warnings.append('Insufficient odd/even events')
    elif oe>=5:warnings.append('Large odd/even depth difference')
    if best is None:warnings.append('Secondary check unavailable')
    elif best['strength']>=5 and ratio>=.25:warnings.append('Strong off-primary dip')
    if cs is None:warnings.append('Centroid proxy unavailable')
    elif cs>=6:warnings.append('Large flux-weighted centroid shift proxy')
    return {'status':'measured','features':{k:finite(v) for k,v in features.items()},'warnings':warnings,'quarter_checks':quarter,'secondary_checks':secondary,'centroid_checks':cent,'sources':sources,'missing':missing,'timing':candidate,
            'primary_depth_ppm':depth*1e6,'cnn_weights_sha256':score.get('weights_sha256')}
