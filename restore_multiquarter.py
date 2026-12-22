"""Re-fetch only observations in the frozen successful acquisition manifest."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from hashlib import sha256
from retrieve_multiquarter import retrieve
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    rows=[r for line in (ROOT/'results/multiquarter_download.jsonl').open() if (r:=json.loads(line))['status']=='verified']
    cache=ROOT/'cache';cache.mkdir(exist_ok=True)
    def restore(r):
        p=cache/r['filename']
        if p.exists():return p.name,sha256(p.read_bytes()).hexdigest()==r['sha256']
        result=retrieve(int(r['kepid']),int(r['quarter']),cache)
        return p.name,result.get('sha256')==r['sha256']
    with ThreadPoolExecutor(max_workers=8) as pool: checks=list(pool.map(restore,rows))
    for name,ok in checks:
        if not ok: print('Unavailable or hash mismatch:',name)
    print(sum(ok for _,ok in checks),'of',len(checks),'files exactly match recorded data')
    raise SystemExit(0 if all(ok for _,ok in checks) else 2)
