"""Render all untouched pilot predictions, no handpicked examples."""
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
m=json.loads(Path('results/metrics.json').read_text())
rows=list(csv.DictReader(Path('results/test_predictions.csv').open()))
rng=np.random.default_rng(439)
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':13})
fig,ax=plt.subplots(figsize=(9.2,4.6))
for y,label,color in [(1,'NASA: confirmed planet','#087f86'),(0,'NASA: eclipse false positive','#b65d36')]:
    selected=[r for r in rows if int(r['archive_label'])==y]
    scores=np.array([float(r['cnn_score']) for r in selected])
    ax.scatter(scores,y+rng.uniform(-.14,.14,len(scores)),c=color,s=60,alpha=.8,edgecolors='white',linewidth=.5)
ax.set_yticks([0,1],['Eclipse false positive\n(19 stars)','Confirmed planet\n(23 stars)'])
ax.set(xlim=(-.025,1.025),ylim=(-.43,1.43),xlabel='CNN planet-like score (not a calibrated probability)')
ax.xaxis.set_major_locator(MultipleLocator(.25))
ax.axvline(.5,color='#586174',ls='--',lw=1.4)
ax.text(.475,1.30,'0.50 cutoff',ha='right',va='center',color='#535969',fontsize=11)
ax.grid(axis='x',alpha=.16)
fig.suptitle('Where the pilot gets fooled',fontsize=21,fontweight='bold',x=.51,y=.96)
fig.text(.51,.84,'42 held-out Kepler stars  •  22 of 23 planets caught  •  7 eclipses called planet-like',ha='center',fontsize=11)
fig.text(.51,.045,f'All test stars shown. ROC-AUC: CNN {m["cnn"]["roc_auc"]:.2f}; logistic regression {m["linear_baseline"]["roc_auc"]:.2f}.',ha='center',fontsize=10,color='#535969')
fig.subplots_adjust(left=.25,right=.96,bottom=.20,top=.78)
fig.savefig('examples/Kepler-Pilot-Test.png',dpi=160,bbox_inches='tight',pad_inches=.28)
