"""Train on Kepler stellar targets; choose checkpoints before evaluating test."""
import argparse
from copy import deepcopy
import csv
import json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, balanced_accuracy_score,
                             confusion_matrix, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from numpy_cnn import TinyCNN, views, bce, sigmoid
SEED=439

def split(y,stars):
    ix=np.arange(len(y))
    # The pilot admits exactly one KOI per host. Refuse unsafe input instead
    # of silently splitting observations or candidates from the same star.
    if len(np.unique(stars)) != len(stars):
        raise ValueError('Pilot expects one candidate per KepID')
    build,test=train_test_split(ix,test_size=.2,stratify=y,random_state=SEED)
    train,val=train_test_split(build,test_size=.25,stratify=y[build],random_state=SEED)
    assert not (set(stars[train])&set(stars[val]) or set(stars[train])&set(stars[test]) or set(stars[val])&set(stars[test]))
    return train,val,test

def metrics(y,p):
    guess=p>=.5
    return {'roc_auc':roc_auc_score(y,p),'average_precision':average_precision_score(y,p),
            'accuracy':accuracy_score(y,guess),'balanced_accuracy':balanced_accuracy_score(y,guess),
            'precision':precision_score(y,guess,zero_division=0),'recall':recall_score(y,guess,zero_division=0),
            'confusion_matrix_rows_true_0_1':confusion_matrix(y,guess,labels=[0,1]).tolist()}

def train(data, out, epochs):
    y=data['label']; stars=data['kepid']; g,l=views(data)
    it,iv,itest=split(y,stars)
    net=TinyCNN(SEED)
    train_prior=(y[it]==1).mean()
    weight=np.where(y==1,.5/train_prior,.5/(1-train_prior))
    best=(float('inf'),None,None)
    rng=np.random.default_rng(SEED)
    for ep in range(epochs):
        for ids in np.array_split(rng.permutation(it),max(1,(len(it)+23)//24)):
            net.step(g[ids],l[ids],y[ids],weight[ids])
        val=bce(net.forward(g[iv],l[iv]),y[iv],weight[iv])
        if val < best[0]:
            best=(val,deepcopy(net.params),ep+1)
    net.params=best[1]
    p=sigmoid(net.forward(g[itest],l[itest]))
    # Transparent shape baseline: identical preprocessed curves, no conv layers.
    simple=np.column_stack([g,l])
    logreg=LogisticRegression(max_iter=1500,class_weight='balanced',random_state=SEED)
    logreg.fit(simple[it],y[it])
    q=logreg.predict_proba(simple[itest])[:,1]
    result={'seed':SEED,'chosen_epoch':best[2], 'validation_loss':best[0],
            'splits':{name:{'n':len(ids),'eclipses':int((y[ids]==0).sum()),
                            'planets':int((y[ids]==1).sum())}
                       for name,ids in [('train',it),('validation',iv),('test',itest)]},
            'cnn':metrics(y[itest],p), 'linear_baseline':metrics(y[itest],q),
            'constant_baseline':metrics(y[itest],np.full(len(itest),np.mean(y[it])))}
    (out/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
    np.savez_compressed(out/'transit_cnn.npz',**net.params)
    with (out/'split_manifest.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['kepid','koi','class','split','MAST'])
        for name,ids in [('train',it),('validation',iv),('test',itest)]:
            for i in ids:
                w.writerow([stars[i],data['koi'][i],y[i],name,data['sources'][i]])
    with (out/'test_predictions.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['kepid','koi','name','archive_label','cnn_score','linear_score'])
        for i,score,other in zip(itest,p,q):
            w.writerow([stars[i],data['koi'][i],data['name'][i],y[i],float(score),float(other)])
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('results/pilot.npz'))
    p.add_argument('--output',type=Path,default=Path('results'))
    p.add_argument('--epochs',type=int,default=45)
    a=p.parse_args(); a.output.mkdir(parents=True,exist_ok=True)
    train(np.load(a.data,allow_pickle=False),a.output,a.epochs)
