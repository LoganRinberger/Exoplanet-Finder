"""Plot comparable classifier metrics from the same frozen fresh test split."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
R=Path(__file__).resolve().parent.parent
r=json.loads((R/'results/consistent_corrected_evaluation.json').read_text())
models=['original','prior_multi','consistent_corrected','linear_corrected']
names=['Original\nCNN','Prior multi-\nquarter CNN','Corrected\nconsistent CNN','Linear\nbaseline']
colors=['#aaa0cf','#8a80b0','#ffb064','#a1d7b6']
plt.style.use('dark_background')
fig,axs=plt.subplots(1,2,figsize=(10,5),layout='constrained')
fig.patch.set_facecolor('#18171b');fig.set_layout_engine('constrained',rect=(0,.08,1,.92))
for ax in axs:
 ax.set_facecolor('#222126');ax.spines[['right','top']].set_visible(False);ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
x=np.arange(4);n=r['accepted_by_split']['test']
values=[round(r['metrics'][m]['accuracy']*n) for m in models]
b=axs[0].bar(x,values,color=colors);axs[0].bar_label(b,labels=[f'{v}/{n}' for v in values],padding=3)
axs[0].set_ylim(0,n+4);axs[0].set_ylabel('Correct classifications');axs[0].set_title('At fixed 0.50 threshold')
auc=[r['metrics'][m]['roc_auc'] for m in models]
b=axs[1].bar(x,auc,color=colors);axs[1].bar_label(b,labels=[f'{v:.3f}' for v in auc],padding=3)
axs[1].set_ylim(0,1.11);axs[1].set_ylabel('ROC-AUC');axs[1].set_title('Ranking quality')
for ax in axs:ax.set_xticks(x,names,fontsize=9)
fig.suptitle('TRANSIT LAB | Same unseen Kepler stars, four model comparisons',fontsize=15,fontweight='bold')
fig.text(.5,.025,'Same held-out catalog-timed folds after correcting legacy demo overlap; not a new independent evaluation. Scores are not probabilities.',ha='center',fontsize=8,color='#ded6fa')
fig.savefig(R/'examples/Consistent-Model-Benchmark.jpg',dpi=155,bbox_inches='tight')
