"""Make a teaching figure from raw-mission observations and archive labels."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import csv
import numpy as np
import matplotlib.pyplot as plt
from prepare import target, QUARTERS

def main():
    cache=Path('cache')
    all_rows=list(csv.DictReader((cache/'catalog.csv').open()))
    known=list(csv.DictReader((cache/'showcase.csv').open()))[0]
    planets=target(known,cache)
    eclipse=target(next(r for r in all_rows if r['kepoi_name'].strip()=='K01177.01'),cache)
    plt.rcParams.update({'font.size':13,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(2,2,figsize=(10,7),layout='constrained')
    for i,(r,title,color) in enumerate([(planets,'Kepler-10 b • confirmed planet','#087f86'),
                                         (eclipse,'Stellar eclipse • archive false positive','#b65d36')]):
        for j,(key,span,unit) in enumerate([('global_curve',.5,'Orbital phase'),
                                       ('local_curve',2.5,'Transit durations from center')]):
            y=r[key]*1e6; x=np.linspace(-span,span,len(y),endpoint=False)+span/len(y)
            ax[i,j].axhline(0,color='#9ca3af',lw=1)
            ax[i,j].plot(x,y,'.-',markersize=4,color=color,lw=1.3)
            if j==1:ax[i,j].axvspan(-.5,.5,color=color,alpha=.08)
            ax[i,j].grid(alpha=.12)
            ax[i,j].set(xlabel=unit,ylabel='Relative flux (ppm)')
        ax[i,0].set_title(title,loc='left',fontweight='bold')
        ax[i,1].set_title(f'{r["koi"]} • {r["period"]:.3f} d',loc='left')
    fig.suptitle('Two kinds of dips in real Kepler data',fontweight='bold',fontsize=21)
    fig.supxlabel('Kepler Q14 long cadence  |  Each row uses its own brightness scale  |  Labels from NASA, not the model',fontsize=10)
    fig.savefig('examples/Kepler-Planet-vs-Eclipse.png',dpi=170,bbox_inches='tight')
    for r in (planets,eclipse):
        print(r['kepid'],r['koi'],r['period'],r['sources'],flush=True)

if __name__=='__main__':main()
