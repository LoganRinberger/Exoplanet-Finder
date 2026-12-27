"""Restore only the verified public observations used by consistent training."""
import json,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from retrieve_multiquarter import retrieve
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    cache=ROOT/'cache';cache.mkdir(exist_ok=True)
    rows=[r for line in (ROOT/'results/consistent_download.jsonl').open() if (r:=json.loads(line))['status']=='verified']
    def restore(r):
        p=cache/r['filename']
        if p.exists():return p.name,hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
        new=retrieve(int(r['kepid']),int(r['quarter']),cache)
        return p.name,new.get('sha256')==r['sha256']
    with ThreadPoolExecutor(max_workers=12) as pool:checks=list(pool.map(restore,rows))
    for name,ok in checks:
        if not ok:print('Missing or hash mismatch',name)
    print(sum(ok for _,ok in checks),'of',len(checks),'verified')
    raise SystemExit(0 if all(ok for _,ok in checks) else 2)
