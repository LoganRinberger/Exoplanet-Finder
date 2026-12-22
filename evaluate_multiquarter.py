"""Paired, held-out search benchmark; catalog ephemerides only compared after searches."""
import csv, hashlib, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from search_transits import search as baseline
from multiquarter import search as improved
ROOT=Path(__file__).resolve().parent
def compare(row,r):
    p=float(row['koi_period']);e=float(row['koi_time0bk']);d=float(row['koi_duration'])/24
    candidates=[]
    for c in r['candidates']:
        q=c['period_days']; offset=abs(((c['epoch_bkjd']-e+p/2)%p)-p/2)
        match=abs(q/p-1)<=.01 and offset<=max(d/2,c['duration_hours']/48) and c['screen_status']=='screened_in'
        candidates.append({'rank':c['rank'],'period_days':q,'epoch_bkjd':c['epoch_bkjd'],'center_error_hours':offset*24,'match':match,'score':c['cnn_score'],'strength':c['bls_depth_snr'],'quarter_checks':c.get('quarter_checks',[]),'odd_even_depth_ppm':c.get('odd_even_depth_ppm',[])})
    hit=next((c for c in candidates if c['match']),None)
    return {'status':r['status'],'baseline_days':r.get('baseline_days'),'quarters':r.get('quarters_used',[14] if r['status']=='searched' else []),'samples':r.get('samples'),'hit':bool(hit),'rank':hit['rank'] if hit else None,'matched_score':hit['score'] if hit else None,'candidates':candidates}
def run(row):
    kic=int(row['kepid'])
    old=baseline(kic);new=improved(kic)
    return {'kepid':kic,'label':row['koi_disposition'],'reference_period':float(row['koi_period']),'reference_koi':row['kepoi_name'],'old':compare(row,old),'new':compare(row,new)}
if __name__=='__main__':
    rows=list(csv.DictReader((ROOT/'results/multiquarter_cohort.csv').open()))
    test=[r for r in rows if r['split']=='test']
    old=list(csv.DictReader((ROOT/'results/blind_frozen_targets.csv').open()))
    out={}
    for name,cohort in [('diagnostic',old),('fresh',test)]:
        scans=[]
        with ProcessPoolExecutor(max_workers=3) as pool:
            for r in pool.map(run,cohort):
                scans.append(r);print(name,r['kepid'],r['label'],r['old']['status'],r['old']['hit'],r['new']['status'],r['new']['hit'],flush=True)
        out[name]=scans
        (ROOT/'results/multiquarter_search_evaluation.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    for name,scans in out.items():
        for cls in ('CONFIRMED','FALSE POSITIVE'):
            eligible=[r for r in scans if r['label']==cls]; paired=[r for r in eligible if r['old']['status']==r['new']['status']=='searched']
            print(name,cls,'attempted',len(eligible),'paired',len(paired),'old',sum(r['old']['hit'] for r in paired),'new',sum(r['new']['hit'] for r in paired),flush=True)
