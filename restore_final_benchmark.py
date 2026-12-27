"""Restore benchmark observations from their frozen public URLs, checking exact hashes."""
import concurrent.futures as cf, hashlib, json
from pathlib import Path
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parent
def restore(r):
    cache=ROOT/'final-observations';p=cache/r['filename']
    if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']:return 'cached',r['filename']
    with urlopen(r['url'],timeout=40) as resp:b=resp.read(r['bytes']+1)
    if len(b)!=r['bytes'] or hashlib.sha256(b).hexdigest()!=r['sha256']:raise ValueError('archive bytes changed: '+r['filename'])
    tmp=p.with_suffix('.part');tmp.write_bytes(b);tmp.replace(p)
    return 'restored',r['filename']
if __name__=='__main__':
    (ROOT/'final-observations').mkdir(exist_ok=True)
    entries=[r for r in json.loads((ROOT/'results/final_observation_manifest.json').read_text()) if r['status']=='verified']
    with cf.ThreadPoolExecutor(max_workers=12) as pool:
        for outcome in pool.map(restore,entries):print(*outcome,flush=True)
