"""Freeze star-disjoint cohorts before retrieval, training or searching."""
import csv, random, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def freeze(root=ROOT):
    result=root/'results/multiquarter_cohort.csv'
    if result.exists(): raise FileExistsError(result)
    def read(path): return list(csv.DictReader(path.open()))
    used={int(r['kepid']) for path in ['results/split_manifest.csv','results/blind_frozen_targets.csv','cache/showcase.csv','results/exclusions.csv','results/first_fetch_exclusions.csv'] for r in read(root/path)}
    used.update([11904151,3547091,11442793])
    rows=read(root/'cache/catalog.csv')
    rng=random.Random(20261222)
    rng.shuffle(rows)
    unique={}
    # Only periods within the existing search range; one label per star.
    for r in rows:
        if int(r['kepid']) not in used: unique.setdefault(int(r['kepid']),r)
    selected=[]
    for i,(lo,hi) in enumerate([(.4,1.2),(1.2,4),(4,8),(8,16.0001)]):
        for planet in [False,True]:
            pool=[r for r in unique.values() if lo<=float(r['koi_period'])<hi and (r['koi_disposition']=='CONFIRMED')==planet]
            for n,r in enumerate(rng.sample(pool,6)):
                selected.append({**r,'split':'train' if n<3 else 'validation' if n==3 else 'test'})
    with result.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(selected[0])); w.writeheader(); w.writerows(selected)
    sha=hashlib.sha256(result.read_bytes()).hexdigest()
    (result.parent/'multiquarter_cohort.sha256').write_text(sha+'  '+result.name+'\n')
    print('Frozen',len(selected), 'hosts, SHA256',sha)
if __name__=='__main__': freeze()
