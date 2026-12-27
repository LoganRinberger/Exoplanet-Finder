"""Correct legacy demo overlap without changing the frozen fresh test or hyperparameters."""
import json, hashlib
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from train_consistent import train_one, SEEDS, load_net
from numpy_cnn import TinyCNN,views,sigmoid
from train import metrics
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    out=ROOT/'results'
    d=np.load(out/'consistent_dataset.npz',allow_pickle=False)
    excluded={3547091,11904151,11442793}
    removed=(d['split']=='train')&np.isin(d['kepid'],list(excluded))
    assert set(d['kepid'][removed])=={3547091}
    print('Removed old diagnostic host',d['kepid'][removed],flush=True)
    select=lambda split:{k:d[k][(d['split']==split)&~removed] for k in ('kepid','label','noise','global_curve','local_curve')}
    tr=select('train');va=select('validation');te=select('test')
    assert not set(tr['kepid'])&excluded
    assert not set(te['kepid'])&(set(tr['kepid'])|set(va['kepid']))
    xg,xl=views(tr);vg,vl=views(va);y=tr['label'];vy=va['label'];prior=y.mean()
    w=np.where(y==1,.5/prior,.5/(1-prior));vw=np.where(vy==1,.5/prior,.5/(1-prior))
    trials=[]
    for seed in SEEDS:
        loss,params,ep=train_one(seed,xg,xl,y,w,vg,vl,vy,vw)
        trials.append((loss,seed,ep,params));print(seed,loss,ep,flush=True)
    loss,seed,ep,params=min(trials,key=lambda x:x[0])
    net=TinyCNN(seed);net.params=params
    linear=LogisticRegression(max_iter=1500,class_weight='balanced',random_state=439).fit(np.column_stack([xg,xl]),y)
    path=out/'consistent_corrected_cnn.npz';np.savez_compressed(path,**net.params)
    np.savez_compressed(out/'consistent_corrected_linear.npz',coef=linear.coef_,intercept=linear.intercept_)
    h=hashlib.sha256(path.read_bytes()).hexdigest()
    freeze={'weights_sha256':h,'seed':seed,'epoch':ep,'validation_loss':loss,'removed_host':3547091,'train_hosts':tr['kepid'].tolist(),'validation_hosts':va['kepid'].tolist(),'reason':'Integrity test detected legacy showcase overlap with original training; same frozen cohort, fixed seeds, training method and threshold. Initial test was already observed; corrective rerun not a new independent evaluation.'}
    (out/'consistent_corrected_freeze.json').write_text(json.dumps(freeze,indent=2))
    g,l=views(te)
    scores={'original':sigmoid(load_net(out/'transit_cnn.npz').forward(g,l)),'prior_multi':sigmoid(load_net(out/'multiquarter_cnn.npz').forward(g,l)),'consistent_corrected':sigmoid(net.forward(g,l)),'linear_corrected':linear.predict_proba(np.column_stack([g,l]))[:,1]}
    result={'accepted_by_split':{'train':len(y),'validation':len(vy),'test':len(te['label'])},'train_origins':{'original_train':118,'previous_train':22,'fresh':43},'weights_sha256':h,'metrics':{k:metrics(te['label'],v) for k,v in scores.items()},'test_predictions':[{'kepid':int(k),'label':int(y),**{name:float(p[i]) for name,p in scores.items()}} for i,(k,y) in enumerate(zip(te['kepid'],te['label']))],'comparison_note':freeze['reason']}
    (out/'consistent_corrected_evaluation.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps(result['metrics'],indent=2))
