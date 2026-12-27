"""Freeze real DR25 KOI cohorts for independent false-alert training/calibration/test."""
import csv,hashlib,json,random
from pathlib import Path
from urllib.parse import urlencode
from prepare import ARCHIVE,fetch
ROOT=Path(__file__).resolve().parent
QUERY="""select d.kepid,d.kepoi_name,d.koi_period,d.koi_time0bk,d.koi_duration,
d.koi_pdisposition,d.koi_fpflag_nt,d.koi_fpflag_ss,d.koi_fpflag_co,d.koi_fpflag_ec,
c.koi_disposition,c.kepler_name
from q1_q17_dr25_koi d join cumulative c on d.kepoi_name=c.kepoi_name
where d.koi_period between 0.4 and 16 and d.koi_duration between 0.3 and 15
and (c.koi_disposition='CONFIRMED' or c.koi_disposition='FALSE POSITIVE')"""
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def group(r):
    if r['koi_disposition']=='CONFIRMED':
        if any(r[k]=='1' for k in ('koi_fpflag_nt','koi_fpflag_ss','koi_fpflag_co','koi_fpflag_ec')):return None
        return 'planet'
    if r['koi_disposition']!='FALSE POSITIVE':return None
    if r['koi_fpflag_co']=='1' or r['koi_fpflag_ec']=='1':return 'contamination'
    if r['koi_fpflag_ss']=='1':return 'eclipse'
    if r['koi_fpflag_nt']=='1':return 'not_transit_like'
    return None
if __name__=='__main__':
    out=ROOT/'results/precision_cohort.csv'
    if out.exists():raise FileExistsError(out)
    catalog=ROOT/'cache/precision_dr25_catalog.csv';url=ARCHIVE+urlencode({'query':QUERY,'format':'csv'})
    fetch(url,catalog);rows=read(catalog)
    assert rows and 'koi_fpflag_nt' in rows[0], 'Archive did not return expected schema'
    banned={11904151,3547091,11442793}
    for p in ('results/split_manifest.csv','results/multiquarter_cohort.csv','results/consistent_cohort.csv','results/blind_frozen_targets.csv','cache/showcase.csv','results/exclusions.csv','results/first_fetch_exclusions.csv'):
        banned.update(int(r['kepid']) for r in read(ROOT/p))
    # Exclude all earlier cached observations too.
    banned.update(int(p.name[4:13]) for p in (ROOT/'cache').glob('kplr*_llc.fits'))
    rng=random.Random(20261224)
    # Stable deterministic sorting before shuffling, one candidate per host.
    rows=sorted(rows,key=lambda r:(int(r['kepid']),r['kepoi_name']))
    rng.shuffle(rows); unique={}
    for r in rows:
        try:
            p,d,e=map(float,(r['koi_period'],r['koi_duration'],r['koi_time0bk']))
            if not 0<d/24<p/4:continue
        except (ValueError,TypeError):continue
        g=group(r);k=int(r['kepid'])
        if g and k not in banned:unique.setdefault(k,(r,g))
    selected=[]
    for g in ('planet','eclipse','not_transit_like','contamination'):
        for lo,hi in ((.4,1.2),(1.2,4),(4,8),(8,16.0001)):
            pool=[r for r,c in unique.values() if c==g and lo<=float(r['koi_period'])<hi]
            count=12 if g=='planet' else 8
            print(g,lo,hi,'available',len(pool),'selected',count,flush=True)
            for i,r in enumerate(rng.sample(pool,count)):
                split='train' if i<count//2 else 'calibration' if i<count*3//4 else 'test'
                selected.append({**r,'group':g,'split':split})
    assert len(set(r['kepid'] for r in selected))==len(selected)
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(selected[0]));w.writeheader();w.writerows(selected)
    (out.parent/'precision_cohort.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name+'\n')
    (out.parent/'precision_catalog_source.json').write_text(json.dumps({'query':QUERY,'source':url,'sha256':hashlib.sha256(catalog.read_bytes()).hexdigest(),'available_rows':len(rows),'cohort_hosts':len(selected)},indent=2))
    print('Frozen',len(selected),'hosts')
