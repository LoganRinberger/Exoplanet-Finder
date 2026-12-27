"""Show false-alert vs recall/abstention from the exact untouched test cohort."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
R=Path(__file__).resolve().parent.parent
data=json.loads((R/'results/precision_evaluation.json').read_text())['test']
rows=data['rows']
methods=['cnn_fixed','cnn_calibrated','hybrid_fixed','hybrid_score_only','hybrid_calibrated']
names=['CNN\n0.50','CNN\ncalibrated','Hybrid\n0.50','Hybrid score\ncalibrated','Hybrid +\nevidence guard']
classes=['promising_candidate','needs_review','likely_false_positive']
labels=['Promising','Needs review (including unavailable)','Likely false positive']
colors=['#ffb064','#8f85c0','#657e97']
plt.style.use('dark_background')
fig,axs=plt.subplots(1,2,figsize=(12,5.6))
fig.patch.set_facecolor('#18171b');fig.subplots_adjust(left=.065,right=.985,bottom=.24,top=.82,wspace=.18)
for ax,planet in zip(axs,(True,False)):
    group=[r for r in rows if bool(r['label'])==planet];x=np.arange(len(methods));bottom=np.zeros(len(methods))
    ax.set_facecolor('#222126');ax.spines[['right','top']].set_visible(False);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    for c,label,color in zip(classes,labels,colors):
        counts=np.array([sum(r[m]==c for r in group) for m in methods]);b=ax.bar(x,counts,bottom=bottom,color=color,label=label,width=.65)
        ax.bar_label(b,labels=[str(v) if v else '' for v in counts],label_type='center',color='#17171c' if c=='promising_candidate' else 'white',fontsize=12,fontweight='bold');bottom+=counts
    ax.set_xticks(x,names,fontsize=9);ax.set_ylim(0,len(group)+2);ax.set_ylabel('Number of frozen test hosts')
    ax.set_title(('Confirmed planet signals' if planet else 'Catalog false-positive signals')+f' (n={len(group)})',fontweight='bold',fontsize=13)
handles,leg=axs[0].get_legend_handles_labels()
fig.legend(handles,leg,loc='lower center',bbox_to_anchor=(.5,.075),ncol=3,frameon=False,fontsize=10)
fig.suptitle('TRANSIT LAB | Reducing false alerts without hiding missed planets',fontsize=17,fontweight='bold',y=.98)
fig.text(.5,.025,'Catalog-timed test only; unavailable measurements count as review. Calibrated cutoffs chosen without test labels. Not a planet confirmation.',ha='center',fontsize=9,color='#ded6fa')
fig.savefig(R/'examples/Precision-Vetter-Benchmark.jpg',dpi=145,bbox_inches='tight')
