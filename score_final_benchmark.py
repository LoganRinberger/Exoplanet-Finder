"""Reveal references only after blind predicted candidate files have been sealed."""
import csv, json, hashlib, math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent;R=ROOT/'results'
def match(ref,c,t):
    if c['screen_status']!='screened_in':return 'below_screen'
    p,e,d=map(float,(ref['koi_period'],ref['koi_time0bk'],ref['koi_duration']))
    q,a,b=map(float,(c['period_days'],c['epoch_bkjd'],c['duration_hours']))
    tol=max(d/48,b/48,0.020833333)
    # Check first/middle/last predicted centres of longer ephemeris across observed time span.
    long,le,short,se=(p,e,q,a) if p>=q else (q,a,p,e)
    start=int(math.ceil((t[0]-le)/long));end=int(math.floor((t[-1]-le)/long))
    if end-start<2:return 'no_match'
    n=np.array([start,(start+end)//2,end])
    centres=le+n*long
    errors=np.abs(((centres-se+short/2)%short)-short/2)
    if np.max(errors)>tol:return 'no_match'
    if abs(q/p-1)<=.01:return 'exact'
    if abs(q/p-.5)<=.005:return 'half_period'
    if abs(q/p-2)<=.02:return 'double_period'
    return 'no_match'
def score():
    freeze=json.loads((R/'final_freeze.json').read_text()); p=R/'final_reference_answers.csv'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==freeze['sha256']['results/final_reference_answers.csv']
    manifest=json.loads((R/'final_prediction_freeze.json').read_text());ids=json.loads((R/'final_blind_ids.json').read_text())
    assert set(manifest)=={f'{k}.json' for k in ids}
    rows=[]
    for ref in csv.DictReader(p.open()):
        k=int(ref['kepid']);name=f'{k}.json';b=(R/'final_predictions'/name).read_bytes()
        assert hashlib.sha256(b).hexdigest()==manifest[name]
        report=json.loads(b); assert report['kic']==k
        cs=[]
        for c in report['candidates']:
            typ=match(ref,c,report['series']['time_bkjd'])
            v=c.get('vetting',{})
            cs.append(dict(rank=c['rank'],match=typ,period=c['period_days'],epoch=c['epoch_bkjd'],duration=c['duration_hours'],screen_status=c['screen_status'],default_cnn=c.get('default_cnn_score'),corrected_cnn=c.get('cnn_score'),hybrid=v.get('score'),strict=v.get('decision','needs_review'),warnings=v.get('warnings',[])))
        exact=next((c for c in cs if c['match']=='exact'),None)
        alias=next((c for c in cs if c['match'] in ('half_period','double_period')),None)
        rows.append(dict(kepid=k,group=ref['group'],koi=ref['kepoi_name'],name=ref['kepler_name'],reference_period=float(ref['koi_period']),reference_epoch=float(ref['koi_time0bk']),reference_duration_hours=float(ref['koi_duration']),status=report['status'],quarters=report.get('quarters_used',[]),matched=exact,alias=alias,candidates=cs))
    summary={}
    for group in ('planet','eclipse','contamination','not_transit_like','negatives','all'):
        rr=[r for r in rows if group=='all' or r['group']==group or (group=='negatives' and r['group']!='planet')]
        m=[r['matched'] for r in rr if r['matched']]
        summary[group]={'attempted':len(rr),'available':sum(r['status']=='searched' for r in rr),'exact_top1':sum(c['rank']==1 for c in m),'exact_top3':len(m),'alias_only':sum(r['matched'] is None and r['alias'] is not None for r in rr),'unmatched_screened':sum(sum(c['match']=='no_match' for c in r['candidates']) for r in rr)}
        for key in ('default_cnn','corrected_cnn','hybrid'):
            summary[group][key]={'scored':sum(c[key] is not None for c in m),'planet_like':sum(c[key] is not None and c[key]>=.5 for c in m)}
        summary[group]['strict']={k:sum(c['strict']==k for c in m) for k in ('promising_candidate','likely_false_positive','needs_review')}
    result={'summary':summary,'hosts':rows,'scope':'Recovered catalog timings only; unmatched candidates unverified. Not a prevalence estimate.'}
    (R/'final_benchmark.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps(summary,indent=2))
if __name__=='__main__':score()
