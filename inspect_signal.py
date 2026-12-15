"""Plot a known Kepler event and optionally score it with the saved CNN."""
import argparse
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from prepare import target

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kepid',type=int,required=True)
    p.add_argument('--period',type=float,required=True,help='days')
    p.add_argument('--epoch',type=float,required=True,help='center in BKJD (BJD-TDB minus 2454833)')
    p.add_argument('--duration',type=float,required=True,help='hours')
    p.add_argument('--cache',type=Path,default=Path('cache'))
    p.add_argument('--weights',type=Path,help='local, trusted state dict')
    p.add_argument('--output',type=Path,default=Path('signal.png'))
    a=p.parse_args()
    a.cache.mkdir(exist_ok=True,parents=True)
    row=target({'kepid':a.kepid,'kepoi_name':'unspecified','kepler_name':'',
                'koi_period':a.period,'koi_time0bk':a.epoch,'koi_duration':a.duration,
                'koi_disposition':'UNKNOWN'},a.cache)
    score=None
    if a.weights:
        from numpy_cnn import TinyCNN,views,sigmoid
        model=TinyCNN()
        with np.load(a.weights,allow_pickle=False) as w:
            model.params={k:w[k] for k in model.params}
        parts=views({k:np.asarray([row[k]]) for k in ('noise','global_curve','local_curve')})
        score=sigmoid(model.forward(*parts)).item()
    fig,ax=plt.subplots(1,2,figsize=(10,4))
    for axis,key,span,unit in zip(ax,['global_curve','local_curve'],[.5,2.5],['Orbital phase','Transit durations from center']):
        y=row[key]*1e6
        x=np.linspace(-span,span,len(y),endpoint=False)+span/len(y)
        axis.axhline(0,color='#bbb',lw=1)
        axis.plot(x,y,'o-',ms=3,color='#17647b')
        axis.set(xlabel=unit,ylabel='Relative flux (ppm)')
    title=f'KIC {a.kepid} | Kepler Q14 | Period {a.period:g} days'
    if score is not None:title+=f'\nPilot planet-like score: {score:.3f} (not a calibrated probability)'
    fig.suptitle(title);fig.tight_layout();fig.savefig(a.output,dpi=160,bbox_inches='tight')
    print(row['sources'])
    print(title)

if __name__=='__main__':
    main()
