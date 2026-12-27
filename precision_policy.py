"""Interpretable second-stage vetting score and validation-only abstaining policy."""
import numpy as np
from precision_features import FEATURES
def vec(report):
    return np.array([np.nan if report['features'][k] is None else report['features'][k] for k in FEATURES],float)
def arrange(x,median):
    missing=~np.isfinite(x)
    return np.column_stack([np.where(missing,median,x),missing.astype(float)])
def probability(z):
    return 1/(1+np.exp(-np.clip(z,-50,50)))
def hybrid_score(report,model):
    if report['status']!='measured':return None
    x=arrange(vec(report)[None,:],np.asarray(model['medians']))
    x=(x-np.asarray(model['mean']))/np.asarray(model['scale'])
    return float(probability((x @ np.asarray(model['coef'])+model['intercept'])[0]))
def cutoff_policy(scores,labels,guard):
    """Zero observed calibration FP for promising, zero confirmed planets rejected on low side.
    Optimize coverage subject to these constraints, no test labels involved.
    Empty accepted set gets None (no automatic promising/reject) rather than a fake cutoff.
    """
    s=np.asarray(scores,float);y=np.asarray(labels,int);g=np.asarray(guard,bool)
    candidates=sorted(set(float(v) for v in s))
    high=None;best=(-1,-1.)
    for t in candidates:
        accept=(s>=t)&g
        tp=int((accept&(y==1)).sum());fp=int((accept&(y==0)).sum())
        if fp==0 and tp>0 and (tp,t)>best:best=(tp,t);high=t
    low=None;best=(-1,1.)
    for t in candidates:
        if high is not None and t>=high:continue
        reject=s<=t
        tn=int((reject&(y==0)).sum());fn=int((reject&(y==1)).sum())
        if fn==0 and tn>0 and (tn,-t)>best:best=(tn,-t);low=t
    return {'high':high,'low':low,'constraint':'0 observed calibration false-promising and 0 false-rejected planets, maximize respective coverage; does not guarantee zero test errors'}
def decision(score,policy,eligible=True):
    if score is None or not np.isfinite(score):return 'needs_review'
    if eligible and policy['high'] is not None and score>=policy['high']:return 'promising_candidate'
    if policy['low'] is not None and score<=policy['low']:return 'likely_false_positive'
    return 'needs_review'
def summarize(rows,key):
    groups={}
    for g in ('planet','eclipse','not_transit_like','contamination','all'):
        group=[r for r in rows if g=='all' or r['group']==g]
        groups[g]={'attempted':len(group),'measured':sum(r['status']=='measured' for r in group)}
        for label in ('promising_candidate','likely_false_positive','needs_review'):
            groups[g][label]=sum(r[key]==label for r in group)
    return groups
