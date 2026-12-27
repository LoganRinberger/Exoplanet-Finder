"""Freeze host IDs and separate reference answers before any FITS download."""
import csv, json, hashlib, random, collections
from pathlib import Path
ROOT=Path(__file__).resolve().parent
R=ROOT/'results'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def classification(r):
    flags=[r['koi_fpflag_'+x]=='1' for x in ('nt','ss','co','ec')]
    if r['koi_disposition']=='CONFIRMED' and not any(flags) and r['kepler_name']:return 'planet'
    if r['koi_disposition']!='FALSE POSITIVE':return None
    nt,ss,co,ec=flags
    if (co or ec) and not nt: return 'contamination'
    if ss and not (nt or co or ec): return 'eclipse'
    if nt and not (ss or co or ec): return 'not_transit_like'
def freeze():
    out=R/'final_reference_answers.csv'
    if out.exists():raise FileExistsError(out)
    src=ROOT/'cache/precision_dr25_catalog.csv'
    catalog=json.loads((R/'precision_catalog_source.json').read_text())
    assert sha(src)==catalog['sha256']
    rows=list(csv.DictReader(src.open()))
    banned=set(json.loads((R/'final_excluded_hosts.json').read_text())['excluded'])
    multiplicity=collections.Counter(int(r['kepid']) for r in rows)
    pool=collections.defaultdict(list)
    for r in sorted(rows,key=lambda r:(int(r['kepid']),r['kepoi_name'])):
        k=int(r['kepid']);g=classification(r)
        if not g or k in banned or multiplicity[k]!=1:continue
        try:p,e,d=map(float,(r['koi_period'],r['koi_time0bk'],r['koi_duration']))
        except ValueError:continue
        if not 0<d/24<p/4:continue
        b=next((i for i,(lo,hi) in enumerate(zip((.4,1.2,4,8),(1.2,4,8,16.000001))) if lo<=p<hi),None)
        if b is not None:pool[g,b].append(r)
    rng=random.Random(27122026); selected=[]
    limits={'planet':[3]*4,'eclipse':[2]*4,'contamination':[2]*4,'not_transit_like':[2,2,1,1]}
    for g,quotas in limits.items():
        for b,n in enumerate(quotas):
            assert len(pool[g,b])>=n,(g,b,len(pool[g,b]))
            print(g,b,len(pool[g,b]),n)
            selected.extend(dict(r,group=g,period_bucket=b) for r in rng.sample(pool[g,b],n))
    assert len(selected)==34 and len({r['kepid'] for r in selected})==34
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(selected[0]));w.writeheader();w.writerows(selected)
    ids=sorted(int(r['kepid']) for r in selected)
    (R/'final_blind_ids.json').write_text(json.dumps(ids,indent=2))
    files=['prepare.py','search_transits.py','multiquarter.py','precision_search.py','precision_features.py','precision_policy.py','numpy_cnn.py','retrieve_multiquarter.py','freeze_final_benchmark.py','run_final_benchmark.py','score_final_benchmark.py','results/multiquarter_cnn.npz','results/consistent_corrected_cnn.npz','results/precision_vetter.json','results/precision_model.sha256','results/final_excluded_hosts.json','results/final_blind_ids.json','results/final_reference_answers.csv','docs/FINAL-BENCHMARK.md']
    (R/'final_freeze.json').write_text(json.dumps({'sha256':{p:sha(ROOT/p) for p in files},'catalog':catalog,'excluded_hosts':len(banned),'cohort':limits,'seed':27122026,'limitations':'Certified FP and full cumulative/control queries timed out; use exact saved DR25+cumulative confirmed/FP in search range snapshot; not certified. Single row within snapshot only. No controls.'},indent=2))
if __name__=='__main__':freeze()
