"""Train all models on one consistent, real multi-quarter preprocessing contract."""
import csv,hashlib,json
from pathlib import Path
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from sklearn.linear_model import LogisticRegression
from multiquarter import read_quarters
from prepare import preprocess
from numpy_cnn import TinyCNN,views,bce,sigmoid
from train import metrics
ROOT=Path(__file__).resolve().parent
SEEDS=(439,20261222,20261223)
def stack(records):
    return {k:np.asarray([r[k] for r in records]) for k in ('kepid','label','global_curve','local_curve','noise')}
def load_net(path):
    net=TinyCNN()
    with np.load(path,allow_pickle=False) as w:net.params={k:w[k] for k in net.params}
    return net
def prepare_row(r):
    try:
        k=int(r['kepid']); arr,src,missing=read_quarters(k,ROOT/'cache')
        if arr is None or len(src)<2:raise ValueError('fewer than two usable quarters')
        t,y,f,dy,qs=arr
        g,l,n,gc,lc=preprocess(t,1+f,float(r['koi_period']),float(r['koi_time0bk']),float(r['koi_duration'])/24)
        return {'kepid':k,'label':int(r['koi_disposition']=='CONFIRMED'),'global_curve':g,'local_curve':l,'noise':n,'split':r['partition'],'origin':r['origin'],'sources':src,'coverage':[gc,lc]}
    except (OSError,ValueError,KeyError,IndexError) as e:return {'kepid':int(r['kepid']),'split':r['partition'],'origin':r['origin'],'excluded':str(e)}
def train_one(seed,xg,xl,y,w,vg,vl,vy,vw):
    net=TinyCNN(seed); rng=np.random.default_rng(seed);best=(float('inf'),None,None)
    for ep in range(80):
        for ids in np.array_split(rng.permutation(len(y)),max(1,(len(y)+23)//24)):
            net.step(xg[ids],xl[ids],y[ids],w[ids])
        loss=float(bce(net.forward(vg,vl),vy,vw))
        if loss<best[0]:best=(loss,deepcopy(net.params),ep+1)
    return best
def main():
    out=ROOT/'results'; path=out/'consistent_cohort.csv'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==(out/'consistent_cohort.sha256').read_text().split()[0]
    cohort=list(csv.DictReader(path.open()));assert len({int(r['kepid']) for r in cohort})==len(cohort)
    groups={s:[] for s in ('train','validation','test')};excluded=[]
    # Hold fresh test targets aside until model selection and weights are frozen.
    def prepare(group):
        rows=[r for r in cohort if r['partition']==group]
        with ThreadPoolExecutor(max_workers=4) as pool:
            for r in pool.map(prepare_row,rows):
                if 'excluded' in r:excluded.append(r)
                else:groups[group].append(r)
        print(group,'eligible',len(groups[group]),'attempted',len(rows),flush=True)
    prepare('train');prepare('validation')
    tr=stack(groups['train']); va=stack(groups['validation'])
    assert not set(tr['kepid'])&set(va['kepid'])
    xg,xl=views(tr);vg,vl=views(va);y=tr['label'];vy=va['label']
    prior=y.mean();w=np.where(y==1,.5/prior,.5/(1-prior));vw=np.where(vy==1,.5/prior,.5/(1-prior))
    trials=[]
    for seed in SEEDS:
        loss,params,epoch=train_one(seed,xg,xl,y,w,vg,vl,vy,vw);trials.append((loss,seed,epoch,params))
        print('seed',seed,'validation loss',loss,'epoch',epoch,flush=True)
    loss,seed,epoch,params=min(trials,key=lambda x:x[0])
    net=TinyCNN(seed);net.params=params
    # Train a transparent linear comparator using the same exact training folds.
    linear=LogisticRegression(max_iter=1500,class_weight='balanced',random_state=439).fit(np.column_stack([xg,xl]),y)
    model=out/'consistent_cnn.npz';np.savez_compressed(model,**net.params)
    np.savez_compressed(out/'consistent_linear.npz',coef=linear.coef_,intercept=linear.intercept_)
    h=hashlib.sha256(model.read_bytes()).hexdigest()
    freeze={'weights_sha256':h,'seed':seed,'epoch':epoch,'validation_loss':loss,'trials':[{'seed':s,'loss':v,'epoch':e} for v,s,e,_ in trials],'train_hosts':tr['kepid'].tolist(),'validation_hosts':va['kepid'].tolist()}
    (out/'consistent_weights_freeze.json').write_text(json.dumps(freeze,indent=2))
    prepare('test');te=stack(groups['test']);assert not set(te['kepid'])&(set(tr['kepid'])|set(va['kepid']))
    g,l=views(te);scores={}
    for name,model_path in [('original',out/'transit_cnn.npz'),('prior_multi',out/'multiquarter_cnn.npz'),('consistent',model)]:
        model_object=load_net(model_path);scores[name]=sigmoid(model_object.forward(g,l))
    scores['linear']=linear.predict_proba(np.column_stack([g,l]))[:,1]
    result={'cohort_attempted':len(cohort),'attempted_by_split':{s:sum(r['partition']==s for r in cohort) for s in groups},'accepted_by_split':{s:len(a) for s,a in groups.items()},'train_origins':{o:sum(r['origin']==o for r in groups['train']) for o in ('fresh','original_train','previous_train')},'weights_sha256':h,'chosen_seed':seed,'epoch':epoch,'excluded':excluded,'metrics':{k:metrics(te['label'],v) for k,v in scores.items()},'test_predictions':[{'kepid':int(k),'label':int(y),**{name:float(p[i]) for name,p in scores.items()}} for i,(k,y) in enumerate(zip(te['kepid'],te['label']))]}
    (out/'consistent_evaluation.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    records=sum(groups.values(),[]);data=stack(records);data['split']=np.asarray([r['split'] for r in records]);data['origin']=np.asarray([r['origin'] for r in records])
    np.savez_compressed(out/'consistent_dataset.npz',**data)
    (out/'consistent_preparation.json').write_text(json.dumps([{k:v for k,v in r.items() if k not in ('global_curve','local_curve')} for r in records],indent=2))
    print(json.dumps({k:result[k] for k in ('attempted_by_split','accepted_by_split','train_origins','chosen_seed','epoch','metrics')},indent=2),flush=True)
if __name__=='__main__':main()
