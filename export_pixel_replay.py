"""Build a small source-comparison snapshot from real downloaded TPFs."""
import csv
import json
from pathlib import Path

from pixel_source import analyze_tpf

ROOT = Path(__file__).resolve().parent
def build(manifest):
    catalog={int(r['kepid']):r for r in csv.DictReader((ROOT/'results/precision_cohort.csv').open())}
    blind=json.loads((ROOT/'results/precision_demo_replay.json').read_text())
    blind['11904151']=json.loads((ROOT/'results/precision_kepler10_replay.json').read_text())
    title={11904151:'Kepler-10 b · confirmed reference',7120108:'Kepler-1825 b · confirmed reference',
           4757331:'KIC 4757331 · catalog stellar eclipse',5544903:'KIC 5544903 · catalog contamination',
           3124598:'KIC 3124598 · catalog contamination'}
    result={}
    for row in manifest:
        k,q=row['kic'],row['quarter']
        if str(k) in blind:
            c=blind[str(k)]['candidates'][0]
            period,epoch,duration=[c[x] for x in ('period_days','epoch_bkjd','duration_hours')]
            timing='Saved timing-blind BLS candidate #1'
        else:
            c=catalog[k]
            period,epoch,duration=[float(c[x]) for x in ('koi_period','koi_time0bk','koi_duration')]
            timing='NASA catalog timing (diagnostic, not a blind detection)'
        entry=result.setdefault(str(k),{'title':title[k], 'timing':timing,'period_days':period,
                                          'epoch_bkjd':epoch,'duration_hours':duration,'quarters':{}})
        if row['status'] not in ('retrieved','verified'):
            entry['quarters'][str(q)]={'status':'unavailable','reason':row['error'],'url':row['url']}
            continue
        try:
            r=analyze_tpf(ROOT/'tpf'/row['filename'],period,epoch,duration)
            if r['sha256']!=row['sha256'] or r['kic']!=k or r['quarter']!=q:
                raise ValueError('Archive file identity or hash differs from recorded manifest')
            entry['quarters'][str(q)]={**r,'url':row['url']}
        except Exception as e:
            entry['quarters'][str(q)]={'status':'unavailable','reason':str(e),'url':row['url']}
    return result

if __name__=='__main__':
    p=ROOT/'results/pixel_download.json'
    snap=build(json.loads(p.read_text()))
    (ROOT/'results/pixel_replay.json').write_text(json.dumps(snap,allow_nan=False,indent=2))
    for k,s in snap.items():
        for q,r in s['quarters'].items():
            peak=r.get('peak',{})
            print(k,q,r['status'],r.get('events'),round(peak.get('distance_pixels',0),3),round(peak.get('descriptive_strength',0),2),r.get('hdu_checksum_results'))
