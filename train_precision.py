"""Train hard-negative hybrid evidence vetter, calibrate abstention, freeze before test."""
import csv,hashlib,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from precision_features import measure,FEATURES
from precision_policy import arrange,vec,hybrid_score,cutoff_policy,decision,summarize
ROOT=Path(__file__).resolve().parent
def prepare(r):
    k=int(r['kepid'])
    try: report=measure(k,ROOT/'cache',float(r['koi_period']),float(r['koi_time0bk']),float(r['koi_duration'])/24)
    except (ValueError,OSError,KeyError,IndexError) as e:report={'status':'unusable','detail':str(e)}
    return {'kepid':k,'koi':r['kepoi_name'],'group':r['group'],'split':r['split'],'label':int(r['group']=='planet'),**report}
def assess(rows,model):
    for r in rows:
        if r['status']!='measured':
            r.update(cnn_fixed='needs_review',hybrid_fixed='needs_review',cnn_calibrated='needs_review',hybrid_score_only='needs_review',hybrid_calibrated='needs_review',hybrid_score=None)
            continue
        raw=r['features']['cnn_score'];s=hybrid_score(r,model)
        r['hybrid_score']=s
        r['cnn_fixed']='promising_candidate' if raw>=.5 else 'likely_false_positive'
        r['hybrid_fixed']='promising_candidate' if s>=.5 else 'likely_false_positive'
        r['cnn_calibrated']=decision(raw,model['cnn_policy'])
        r['hybrid_score_only']=decision(s,model['hybrid_score_policy'])
        r['hybrid_calibrated']=decision(s,model['hybrid_policy'],eligible=not r['warnings'])
    return rows
def main():
    out=ROOT/'results';p=out/'precision_cohort.csv'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==(out/'precision_cohort.sha256').read_text().split()[0]
    with p.open() as f:roster=list(csv.DictReader(f))
    assert len(set(r['kepid'] for r in roster))==len(roster)
    splits={}
    def acquire(split):
        rs=[r for r in roster if r['split']==split];all_rows=[]
        with ProcessPoolExecutor(max_workers=4) as pool:
            for r in pool.map(prepare,rs):
                all_rows.append(r); print(split,r['kepid'],r['group'],r['status'],flush=True)
        splits[split]=all_rows
        (out/f'precision_{split}_evidence.json').write_text(json.dumps(all_rows,indent=2,allow_nan=False))
        return [r for r in all_rows if r['status']=='measured']
    tr=acquire('train');cal=acquire('calibration')
    x=np.stack([vec(r) for r in tr]);y=np.array([r['label'] for r in tr]);med=np.array([np.median(col[np.isfinite(col)]) if np.isfinite(col).any() else 0. for col in x.T])
    a=arrange(x,med);mean=a.mean(0);scale=a.std(0);scale[scale<1e-10]=1.
    clf=LogisticRegression(C=.5,class_weight='balanced',max_iter=1000,random_state=20261224).fit((a-mean)/scale,y)
    model={'features':FEATURES,'medians':med.tolist(),'mean':mean.tolist(),'scale':scale.tolist(),'coef':clf.coef_[0].tolist(),'intercept':float(clf.intercept_[0]),
           'training_hosts':[r['kepid'] for r in tr],'calibration_hosts':[r['kepid'] for r in cal],
           'cnn_sha256':hashlib.sha256((out/'consistent_corrected_cnn.npz').read_bytes()).hexdigest(),
           'scope':'Prototype hybrid score trained on enriched real DR25 labels; not a probability of a planet.'}
    raw=[r['features']['cnn_score'] for r in cal];s=[hybrid_score(r,model) for r in cal];labels=[r['label'] for r in cal]
    model['cnn_policy']=cutoff_policy(raw,labels,[True]*len(cal))
    model['hybrid_score_policy']=cutoff_policy(s,labels,[True]*len(cal))
    model['hybrid_policy']=cutoff_policy(s,labels,[not r['warnings'] for r in cal])
    # Persist exact model + cutoffs BEFORE calculating test evidence.
    model_path=out/'precision_vetter.json';model_path.write_text(json.dumps(model,indent=2,allow_nan=False))
    (out/'precision_model.sha256').write_text(hashlib.sha256(model_path.read_bytes()).hexdigest()+'  '+model_path.name+'\n')
    print('FROZEN policy',json.dumps({k:model[k] for k in ('cnn_policy','hybrid_score_policy','hybrid_policy')}),flush=True)
    acquire('test');assert not set(model['training_hosts'])&{r['kepid'] for r in splits['test']}
    result={}
    for split in ('calibration','test'):
        rows=assess(splits[split],model)
        measured=[r for r in rows if r['status']=='measured']
        result[split]={'rows':rows,'metrics':{key:summarize(rows,key) for key in ['cnn_fixed','hybrid_fixed','cnn_calibrated','hybrid_score_only','hybrid_calibrated']},
                       'auc':{'cnn':roc_auc_score([r['label'] for r in measured],[r['features']['cnn_score'] for r in measured]),'hybrid':roc_auc_score([r['label'] for r in measured],[r['hybrid_score'] for r in measured])}}
    (out/'precision_evaluation.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps({s:{'metrics':r['metrics'],'auc':r['auc']} for s,r in result.items()},indent=2))
if __name__=='__main__':main()
