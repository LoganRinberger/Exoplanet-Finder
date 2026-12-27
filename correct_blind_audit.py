"""Rescore original frozen blind-audit matches with corrected weights; no new search."""
import json
from pathlib import Path
from multiquarter import read_quarters
from search_transits import cnn_score
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    out=ROOT/'results';rows=json.loads((out/'consistent_blind_audit.json').read_text())
    for r in rows:
        if r['scores'] is None:continue
        t,y,flat,dy,q=read_quarters(r['kepid'],ROOT/'cache')[0]
        score=cnn_score(t,1+flat,r['candidate'],out/'consistent_corrected_cnn.npz')
        r['scores']['consistent_corrected']=score['cnn_score']
    (out/'consistent_corrected_blind_audit.json').write_text(json.dumps(rows,indent=2,allow_nan=False))
    for r in rows: print(r['kepid'],r['label'],r['timing']['hit'],r['scores'])
