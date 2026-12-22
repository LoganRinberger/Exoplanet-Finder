"""Train a candidate CNN variant on original training hosts + new disjoint real hosts."""
import csv, hashlib, json
from copy import deepcopy
from pathlib import Path
import numpy as np
from multiquarter import read_quarters
from prepare import preprocess
from numpy_cnn import TinyCNN, views, bce, sigmoid
from train import metrics
ROOT=Path(__file__).resolve().parent
SEED=20261222
def data_record(row,cache):
    kic=int(row['kepid'])
    data,sources,missing=read_quarters(kic,cache)
    if data is None or len(sources)<2:raise ValueError('fewer than two usable quarters')
    t,y,flat,dy,qs=data
    g,l,n,gc,lc=preprocess(t,1+flat,float(row['koi_period']),float(row['koi_time0bk']),float(row['koi_duration'])/24)
    return {'kepid':kic,'label':int(row['koi_disposition']=='CONFIRMED'),'global_curve':g,'local_curve':l,'noise':n,
            'quarters':[x['quarter'] for x in sources],'sources':sources,'coverage':[gc,lc],'split':row['split']}
def load_net(path):
    net=TinyCNN()
    with np.load(path,allow_pickle=False) as w:net.params={k:w[k] for k in net.params}
    return net
def stack(rows): return {k:np.asarray([r[k] for r in rows]) for k in ['kepid','label','global_curve','local_curve','noise']}
def main():
    results=ROOT/'results'
    cohort=list(csv.DictReader((results/'multiquarter_cohort.csv').open()))
    pilot=np.load(results/'pilot.npz',allow_pickle=False)
    manifest={int(r['kepid']):r['split'] for r in csv.DictReader((results/'split_manifest.csv').open())}
    assert len({int(r['kepid']) for r in cohort})==len(cohort)
    assert not set(manifest)&{int(r['kepid']) for r in cohort}
    rows={'train':[],'validation':[],'test':[]}; accepted=[]; excluded=[]
    # Only reuse original TRAIN and VALIDATION hosts. Never the original test or demo.
    for i,kic in enumerate(pilot['kepid']):
        split=manifest[int(kic)]
        if split in ['train','validation']:
            rows[split].append({k:pilot[k][i] for k in ['kepid','label','global_curve','local_curve','noise']})
    # Do not process held-out test till after weight selection; labels only used for evaluation.
    for r in cohort:
        if r['split']=='test':continue
        try:
            new=data_record(r,ROOT/'cache');rows[r['split']].append(new);accepted.append(new)
        except (OSError,ValueError,KeyError,IndexError) as e:excluded.append({'kepid':int(r['kepid']),'split':r['split'],'error':str(e)})
    tr=stack(rows['train']); va=stack(rows['validation'])
    assert not set(tr['kepid'])&set(va['kepid'])
    xg,xl=views(tr);vg,vl=views(va);y=tr['label'];vy=va['label']
    prior=y.mean();weights=np.where(y==1,.5/prior,.5/(1-prior));vw=np.where(vy==1,.5/prior,.5/(1-prior))
    net=TinyCNN(SEED);rng=np.random.default_rng(SEED);best=(float('inf'),None,None)
    for ep in range(60):
        for ids in np.array_split(rng.permutation(len(y)),max(1,(len(y)+23)//24)):
            net.step(xg[ids],xl[ids],y[ids],weights[ids])
        value=bce(net.forward(vg,vl),vy,vw)
        if value<best[0]:best=(value,deepcopy(net.params),ep+1)
    net.params=best[1]
    path=results/'multiquarter_cnn.npz';np.savez_compressed(path,**net.params)
    # Model frozen before test observations are folded/scored.
    checksum=hashlib.sha256(path.read_bytes()).hexdigest()
    (results/'multiquarter_weights_freeze.json').write_text(json.dumps({'sha256':checksum,'epoch':best[2],'validation_loss':best[0],'train_hosts':tr['kepid'].tolist(),'validation_hosts':va['kepid'].tolist()},indent=2))
    for r in cohort:
        if r['split']!='test':continue
        try:
            new=data_record(r,ROOT/'cache');rows['test'].append(new);accepted.append(new)
        except (OSError,ValueError,KeyError,IndexError) as e:excluded.append({'kepid':int(r['kepid']),'split':r['split'],'error':str(e)})
    te=stack(rows['test'])
    assert not set(te['kepid'])&(set(tr['kepid'])|set(va['kepid']))
    g,l=views(te)
    old=load_net(results/'transit_cnn.npz')
    score_old=sigmoid(old.forward(g,l));score_new=sigmoid(net.forward(g,l))
    # Same exact unseen flattened folds for both weight versions, no threshold tuning.
    out={'new_cohort_attempted':len(cohort),'new_accepted':{s:sum(r['split']==s for r in accepted) for s in rows},'counts':{s:len(rr) for s,rr in rows.items()},'chosen_epoch':best[2],'validation_loss':best[0],'weights_sha256':checksum,'old_weights_same_test':metrics(te['label'],score_old),'new_weights_same_test':metrics(te['label'],score_new),'test_predictions':[{'kepid':int(k),'label':int(y),'old_score':float(a),'new_score':float(b)} for k,y,a,b in zip(te['kepid'],te['label'],score_old,score_new)],'excluded':excluded}
    (results/'multiquarter_model_evaluation.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    (results/'multiquarter_preparation.json').write_text(json.dumps([{k:v for k,v in r.items() if k not in ['global_curve','local_curve']} for r in accepted],indent=2))
    arrays=stack(accepted);arrays['split']=np.asarray([r['split'] for r in accepted]);np.savez_compressed(results/'multiquarter_dataset.npz',**arrays)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
