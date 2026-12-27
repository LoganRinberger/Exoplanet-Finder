"""Plot frozen blind benchmark results and actual folded Kepler observations."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results'
def create():
    result=json.loads((R/'final_benchmark.json').read_text());s=result['summary'];rows=result['hosts']
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#e7e9ef','axes.labelcolor':'#bfc8d4','xtick.color':'#bfc8d4','ytick.color':'#bfc8d4','axes.facecolor':'#19202c','figure.facecolor':'#10151d','axes.edgecolor':'#3b4556','grid.color':'#3b4556'})
    fig=plt.figure(figsize=(14,12),layout='constrained');gs=fig.add_gridspec(3,3,height_ratios=[.95,.6,1])
    fig.suptitle('TRANSIT LAB   /   Independent blind search benchmark',fontsize=23,fontweight='bold',color='#f3d49d',x=.02,ha='left')
    ax=fig.add_subplot(gs[0,:2]);groups=['planet','eclipse','contamination','not_transit_like'];labels=['Confirmed planets','Stellar eclipses','Contamination','Non-transit-like']
    y=np.arange(len(groups)); stages=[('attempted','Attempted','#394658'),('available','Usable observations','#616e85'),('exact_top3','Exact timing / top 3','#65d6c4'),('exact_top1','Exact timing / ranked first','#e2b46c')]
    for i,(key,label,color) in enumerate(stages):
        vals=[s[g][key] for g in groups]; bars=ax.barh(y+(i-1.5)*.18,vals,height=.17,label=label,color=color)
        ax.bar_label(bars,labels=[str(x) if x else '' for x in vals],padding=3,fontsize=9,color='#e7e9ef')
    ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlim(0,max(s[g]['attempted'] for g in groups)+2);ax.set_title('01  |  Search recovery (counts)',loc='left',fontweight='bold');ax.legend(ncol=2,fontsize=9,loc='lower right',frameon=False,labelcolor='#e7e9ef');ax.grid(axis='x',alpha=.24)
    ax=fig.add_subplot(gs[0,2]);ax.axis('off')
    ax.text(.04,.94,'WHAT WAS HIDDEN',fontweight='bold',color='#e2b46c',fontsize=13,transform=ax.transAxes)
    text=f"{s['all']['attempted']} new target stars\nQ13–15 actual Kepler flux\n0 labels or periods used in search\n\n{s['all']['available']} usable / {s['all']['attempted']} attempted\n{s['all']['exact_top3']} exact reference timings\n{s['all']['alias_only']} host(s) with half/double alias only\n\nUnmatched peaks are unverified,\nnot counted as false positives."
    ax.text(.04,.83,text,fontsize=13,va='top',linespacing=1.5,transform=ax.transAxes)
    ax=fig.add_subplot(gs[1,:]); names=['Default CNN ≥ .50','Corrected CNN ≥ .50','Hybrid ≥ .50','Strict hybrid promising']
    keys=['default_cnn','corrected_cnn','hybrid','strict']; vals=[];ng=[]
    for key in keys:
        vals.append(s['planet'][key]['promising_candidate' if key=='strict' else 'planet_like'])
        ng.append(s['negatives'][key]['promising_candidate' if key=='strict' else 'planet_like'])
    x=np.arange(len(keys)); bars=ax.bar(x-.18,vals,.35,color='#65d6c4',label='Matched planet signals flagged');ax.bar_label(bars,padding=3,color='#e7e9ef')
    bars=ax.bar(x+.18,ng,.35,color='#ed8e77',label='Matched negative signals flagged');ax.bar_label(bars,padding=3,color='#e7e9ef')
    ax.set_xticks(x,names);ax.set_ylim(0,max(vals+ng+[1])+2);ax.set_title(f"02  |  Vetting only on exact matches ({s['planet']['exact_top3']} planet / {s['negatives']['exact_top3']} negative)",loc='left',fontweight='bold');ax.legend(loc='upper right',frameon=False,labelcolor='#e7e9ef');ax.grid(axis='y',alpha=.25)
    examples=[]
    found=next((r for r in rows if r['group']=='planet' and r['matched'] and (r['matched']['hybrid'] or 0)>=.5),None)
    miss=next((r for r in rows if r['group']=='planet' and r['matched'] is None and r['status']=='searched'),None)
    fp=next((r for r in rows if r['group']!='planet' and r['matched'] and (r['matched']['hybrid'] or 0)>=.5),None)
    if fp is None:fp=next((r for r in rows if r['group']!='planet' and r['matched']),None)
    examples=[('Recovered planet',found),('Missed planet (reference view)',miss),('Negative signal / vetter',fp)]
    for i,(title,r) in enumerate(examples):
        ax=fig.add_subplot(gs[2,i]);ax.set_title(title,loc='left',fontweight='bold',fontsize=12)
        if r is None:ax.text(.5,.5,'No example in cohort',ha='center',transform=ax.transAxes);continue
        report=json.loads((R/'final_predictions'/f"{r['kepid']}.json").read_text());t=np.asarray(report['series']['time_bkjd']);f=np.asarray(report['series']['detrended_ppm'])
        c=r['matched']
        p,e,d=(c['period'],c['epoch'],c['duration']) if c else (r['reference_period'],r['reference_epoch'],r['reference_duration_hours'])
        phase=((t-e+p/2)%p-p/2)*24
        lim=min(p*12, max(5,d*2.0));mask=np.abs(phase)<=lim
        ax.scatter(phase[mask],f[mask],s=4,alpha=.16,color='#99aaba',rasterized=True)
        bins=np.linspace(-lim,lim,51);ix=np.digitize(phase,bins);xs=[];ys=[]
        for j in range(1,len(bins)):
            v=f[ix==j]
            if len(v)>=3:xs.append((bins[j-1]+bins[j])/2);ys.append(float(np.median(v)))
        ax.plot(xs,ys,'o-',ms=2,lw=1.4,color='#65d6c4' if i==0 else '#e2b46c' if i==1 else '#ed8e77')
        ax.axvspan(-d/2,d/2,color='#e2b46c',alpha=.10);ax.axvline(0,color='#e2b46c',ls='--',lw=1)
        ax.set_xlim(-lim,lim);ax.set_xlabel('Hours from transit center');ax.set_ylabel('Detrended brightness (ppm)')
        name=r['name'] or f"KIC {r['kepid']}"
        if c:caption=f"{name}\nRecovered {p:.5f} d • rank {c['rank']}\nHybrid {c['hybrid']:.3f}" if c['hybrid'] is not None else f"{name}\nRecovered {p:.5f} d • rank {c['rank']}\nHybrid not scored"
        else:caption=f"{name}\nCatalog {p:.5f} d (revealed after search)\nNo exact timing recovered"
        ax.text(.02,.02,caption,transform=ax.transAxes,fontsize=9,va='bottom',bbox=dict(facecolor='#10151d',alpha=.9,edgecolor='none',pad=5))
    fig.savefig(ROOT/'Transit-Lab-Blind-Benchmark.png',dpi=135,facecolor=fig.get_facecolor());plt.close(fig)
if __name__=='__main__':create()
