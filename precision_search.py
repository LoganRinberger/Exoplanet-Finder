"""Opt-in timing-blind multi-quarter BLS plus evidence-based abstaining candidate vetter."""
import argparse,json,hashlib
from pathlib import Path
from multiquarter import search as scan,read_quarters
from precision_features import measure
from precision_policy import hybrid_score,decision
ROOT=Path(__file__).resolve().parent
def search(query,cache=ROOT/'cache',*,include_series=False,count=3):
    modelpath=ROOT/'results/precision_vetter.json'
    weights=ROOT/'results/consistent_corrected_cnn.npz'
    try:
        b=modelpath.read_bytes()
        if hashlib.sha256(b).hexdigest()!=(ROOT/'results/precision_model.sha256').read_text().split()[0]:raise ValueError('vetter exact checkpoint hash mismatch')
        model=json.loads(b)
        if hashlib.sha256(weights.read_bytes()).hexdigest()!=model['cnn_sha256']:raise ValueError('CNN checkpoint hash mismatch')
    except (OSError,ValueError,KeyError) as e:
        return {'status':'vetter_unavailable','detail':str(e),'candidates':[]}
    r=scan(query,cache,weights,count=count,include_series=include_series)
    r['mode']='precision_vetting';r['vetting_scope']='Physical evidence proxies and validation-calibrated decision cutoffs, not confirmation. Scores are not calibrated planet probabilities.'
    if r['status']!='searched':return r
    prepared=read_quarters(r['kic'],cache)
    for c in r['candidates']:
        if c['screen_status']!='screened_in':
            c['vetting']={'status':'below_screen','decision':'needs_review','score':None,'warnings':['Below exploratory transit search screen']};continue
        try: ev=measure(r['kic'],cache,c['period_days'],c['epoch_bkjd'],c['duration_hours']/24,weights,prepared)
        except (ValueError,OSError,KeyError,IndexError) as e:ev={'status':'unusable','warnings':[str(e)]}
        s=hybrid_score(ev,model)
        verdict=decision(s,model['hybrid_policy'],eligible=ev['status']=='measured' and not ev.get('warnings'))
        c['vetting']={**ev,'score':s,'decision':verdict,'thresholds':model['hybrid_policy']}
    return r
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('kic');p.add_argument('--count',type=int,default=3);p.add_argument('--include-series',action='store_true')
    a=p.parse_args();r=search(a.kic,include_series=a.include_series,count=a.count);print(json.dumps(r,indent=2,allow_nan=False));raise SystemExit(0 if r['status']=='searched' else 2)
