"""Render the frozen search and classifier comparisons from recorded results."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
r=json.loads((ROOT/'results/multiquarter_search_evaluation.json').read_text())
m=json.loads((ROOT/'results/multiquarter_model_evaluation.json').read_text())
plt.style.use('dark_background')
fig,axs=plt.subplots(1,3,figsize=(12,4.6),layout='constrained')
fig.patch.set_facecolor('#18171b')
fig.set_layout_engine('constrained',rect=(0,.065,1,.935))
for ax in axs:
 ax.set_facecolor('#222126');ax.spines[['right','top']].set_visible(False);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
def paired(rows,cls):
 return [s for s in rows if s['label']==cls and s['old']['status']==s['new']['status']=='searched']
for ax,group,title in zip(axs[:2],['diagnostic','fresh'],['Earlier diagnostic stars','Unseen frozen test stars']):
 rows=[paired(r[group],c) for c in ('CONFIRMED','FALSE POSITIVE')]
 x=np.arange(2)
 for j,(key,color,name) in enumerate([('old','#aaa0cf','Q14'),('new','#ffb064','Multi-quarter')]):
  h=[sum(s[key]['hit'] for s in a) for a in rows]; b=ax.bar(x+(j-.5)*.34,h,.34,color=color,label=name)
  ax.bar_label(b,labels=[f'{v}/{len(a)}' for v,a in zip(h,rows)],padding=3,color=color)
 ax.set_xticks(x,['Planet\nsignals','Eclipse\nsignals']);ax.set_ylim(0,max(map(len,rows))+1.7);ax.set_title(title);ax.set_ylabel('Top-3 timing matches')
 ax.legend(loc='upper left',fontsize=8,frameon=False)
ax=axs[2]
x=np.arange(2); h=[m['old_weights_same_test']['accuracy']*15,m['new_weights_same_test']['accuracy']*15]
b=ax.bar(x,h,color=['#aaa0cf','#ffb064'],width=.5);ax.bar_label(b,labels=['14/15','14/15'],padding=3)
ax.set_xticks(x,['Original\nweights','Retrained\nweights']);ax.set_ylim(0,17.5);ax.set_ylabel('Correct known-timing labels');ax.set_title('Same unseen folded views')
fig.suptitle('TRANSIT LAB | Kepler experiments on real observations',fontsize=17,fontweight='bold')
fig.text(.5,.02,'Paired searches exclude unavailable/insufficient data; eclipses are not planets. Small enriched samples; no discovery or accuracy guarantee.',ha='center',fontsize=8,color='#d7cffa')
fig.savefig(ROOT/'examples/Multi-Quarter-Benchmark.jpg',dpi=150,bbox_inches='tight')
