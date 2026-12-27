"""Explicit opt-in: unchanged multi-quarter BLS with the experimental consistent CNN."""
import argparse,json
from pathlib import Path
from multiquarter import search
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kic');p.add_argument('--count',type=int,default=3);p.add_argument('--include-series',action='store_true')
    a=p.parse_args()
    r=search(a.kic,weights=ROOT/'results/consistent_corrected_cnn.npz',count=a.count,include_series=a.include_series)
    print(json.dumps(r,indent=2,allow_nan=False));raise SystemExit(0 if r['status']=='searched' else 2)
