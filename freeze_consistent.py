"""Freeze a new balanced host-disjoint cohort and allowed legacy training hosts."""
import csv, random, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(name):
    with (ROOT/name).open() as f:return list(csv.DictReader(f))
if __name__=='__main__':
    dst=ROOT/'results/consistent_cohort.csv'
    if dst.exists():raise FileExistsError(dst)
    catalog=read('cache/catalog.csv')
    index={(int(r['kepid']),r['kepoi_name']):r for r in catalog}
    old=read('results/split_manifest.csv'); prior=read('results/multiquarter_cohort.csv')
    blocked={int(r['kepid']) for r in old+prior+read('results/blind_frozen_targets.csv')+read('cache/showcase.csv')+read('results/exclusions.csv')+read('results/first_fetch_exclusions.csv')}
    blocked.update([11904151,3547091,11442793])
    rng=random.Random(20261223)
    rng.shuffle(catalog)
    unique={}
    for r in catalog:
        if int(r['kepid']) not in blocked:unique.setdefault(int(r['kepid']),r)
    cohort=[]
    for lo,hi in [(.4,1.2),(1.2,4),(4,8),(8,16.0001)]:
        for planet in [False,True]:
            pool=[r for r in unique.values() if lo<=float(r['koi_period'])<hi and (r['koi_disposition']=='CONFIRMED')==planet]
            for n,r in enumerate(rng.sample(pool,12)):
                cohort.append({**r,'partition':'train' if n<6 else 'validation' if n<8 else 'test','origin':'fresh'})
    for r in old:
        if r['split']=='train':
            row=index[(int(r['kepid']),r['koi'])]
            cohort.append({**row,'partition':'train','origin':'original_train'})
    for r in prior:
        if r['split']=='train':
            cohort.append({k:v for k,v in r.items() if k!='split'}|{'partition':'train','origin':'previous_train'})
    assert len({int(r['kepid']) for r in cohort})==len(cohort)
    with dst.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(cohort[0]));w.writeheader();w.writerows(cohort)
    h=hashlib.sha256(dst.read_bytes()).hexdigest()
    (dst.parent/'consistent_cohort.sha256').write_text(h+'  '+dst.name+'\n')
    print('Frozen',len(cohort), 'hosts',h)
