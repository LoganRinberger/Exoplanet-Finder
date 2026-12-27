"""Restore the exact retrieved public Kepler TPFs without rewriting provenance."""
from pathlib import Path
import hashlib
import json
import gzip
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parent
def restore(r):
    dest=ROOT/'tpf'/r['filename']
    try:
        if not dest.exists():
            with urlopen(r['url'],timeout=60) as response: b=response.read()
            if hashlib.sha256(b).hexdigest()!=r['sha256']:
                raise ValueError('Downloaded bytes differ from the recorded observation')
            gzip.decompress(b) # validate compressed data
            dest.write_bytes(b)
        if hashlib.sha256(dest.read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError('Existing bytes differ; not overwriting')
        return dest.name, True, ''
    except Exception as exc:
        return dest.name,False,str(exc)

if __name__=='__main__':
    (ROOT/'tpf').mkdir(exist_ok=True)
    manifest=json.loads((ROOT/'results/pixel_download.json').read_text())
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(restore,[r for r in manifest if r['status']=='retrieved']))
    for name,ok,reason in rows:
        print(name,'exact SHA-256' if ok else reason)
    print(sum(x[1] for x in rows),'/',len(rows))
    raise SystemExit(0 if all(x[1] for x in rows) else 2)
