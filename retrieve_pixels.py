from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
from pathlib import Path
import gzip
from astropy.io import fits
import hashlib, json
QUARTERS={13:'2012179063303',14:'2012277125453',15:'2013011073258'}
def fetch(x):
 k,q=x;k=f'{k:09d}';n=f'kplr{k}-{QUARTERS[q]}_lpd-targ.fits.gz'
 url=f'https://archive.stsci.edu/missions/kepler/target_pixel_files/{k[:4]}/{k}/{n}'
 p=Path('tpf')/n
 try:
  if not p.exists():
   with urlopen(url,timeout=45) as r: data=r.read()
   p.write_bytes(data)
  with gzip.open(p,'rb') as stream: stream.read() # verify gzip CRC
  with fits.open(p,checksum=False) as h:
   assert int(h[0].header['KEPLERID'])==int(k) and int(h[0].header['QUARTER'])==q
   shape=h[1].data['FLUX'].shape
   checks=[x.verify_checksum() for x in h]
  return {'kic':int(k),'quarter':q,'url':url,'filename':n,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'shape':list(shape),'hdu_checksum_results':checks,'status':'retrieved'}
 except Exception as e: return {'kic':int(k),'quarter':q,'url':url,'status':'unavailable','error':str(e)}
if __name__=='__main__':
 Path('tpf').mkdir(exist_ok=True)
 with ThreadPoolExecutor(max_workers=4) as pool:
  rows=list(pool.map(fetch,[(k,q) for k in [7120108,4757331,11904151,5544903,3124598] for q in QUARTERS]))
 Path('results/pixel_download.json').write_text(json.dumps(rows,indent=2))
 for r in rows:print(r)
