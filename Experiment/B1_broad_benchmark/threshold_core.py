"""Reproducible controlled study; see PROTOCOL.md for frozen scope and assumptions."""
from pathlib import Path
import argparse, hashlib, json, os, time, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
import scipy, sklearn
from scipy.special import expit, logit, logsumexp
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

ROOT=Path(__file__).resolve().parent
CONFIG=dict(geometries=['linear','bimodal'],separations=[2.,4.],ratios=[5,50,200],train_sizes=[1000,5000],seeds=[11,29,47,71,101],minority_counts=[5,10,20,50,100],validation_draws=10,reference_per_class=5000,test_per_class=5000,bootstrap_repeats=11,trees=100)

def rng(*key):
    h=hashlib.sha256(json.dumps(key).encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8],'little'))

def generate(geometry,d,n0,n1,key):
    g=rng(*key);x0=g.normal(size=(n0,6));x1=g.normal(size=(n1,6))
    if geometry=='linear':x1[:,0]+=d
    else:x1[:,0]+=d*g.choice([-1,1],size=n1)
    return np.vstack([x0,x1]),np.r_[np.zeros(n0,dtype=int),np.ones(n1,dtype=int)]

def curves(y,p,prior=None):
    """All distinct >= prediction sets, descending thresholds; all-negative first."""
    assert np.isfinite(p).all() and set(np.unique(y))=={0,1}
    order=np.argsort(-p,kind='stable');s=p[order];z=y[order]
    ends=np.r_[np.flatnonzero(s[:-1]!=s[1:]),len(s)-1]
    tp=np.r_[0,np.cumsum(z)[ends]];fp=np.r_[0,ends+1-np.cumsum(z)[ends]]
    t=np.r_[np.nextafter(s[0],np.inf),s[ends]]
    return t,metrics(tp/y.sum(),fp/(len(y)-y.sum()),float(y.mean()) if prior is None else prior)

def metrics(tpr,fpr,pi):
    tp=pi*np.asarray(tpr);fp=(1-pi)*np.asarray(fpr);fn=pi-tp;tn=1-pi-fp
    def div(a,b):return np.divide(a,b,out=np.zeros(np.broadcast(a,b).shape,dtype=float),where=np.asarray(b)!=0)
    return dict(f1=div(2*tp,2*tp+fp+fn),f2=div(5*tp,5*tp+4*fn+fp),ba=(np.asarray(tpr)+1-np.asarray(fpr))/2,precision=div(tp,tp+fp),recall=np.asarray(tpr),fpr=np.asarray(fpr),mcc=div(tp*tn-fp*fn,np.sqrt(np.maximum((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn),0))),cost10=10*fn+fp,positive_rate=tp+fp)

def select(y,p,objective,prior=None):
    t,m=curves(y,p,prior)
    if objective=='cost10':v=-m['cost10']
    elif objective=='fpr05':v=np.where(m['fpr']<=.05+1e-14,m['recall'],-np.inf)
    else:v=m[objective]
    return float(t[np.argmax(v)])

def evaluate(p0,p1,thresholds,prior):
    a=np.asarray(thresholds);fpr=(len(p0)-np.searchsorted(np.sort(p0),a,side='left'))/len(p0)
    tpr=(len(p1)-np.searchsorted(np.sort(p1),a,side='left'))/len(p1)
    return metrics(tpr,fpr,prior)

def prior_cutoff(target_cutoff,source_pi,target_pi):
    c=(target_pi/(1-target_pi))/(source_pi/(1-source_pi))
    return float(target_cutoff/(c*(1-target_cutoff)+target_cutoff))

def boot_threshold(y,p,key):
    g=rng(*key);i0=np.flatnonzero(y==0);i1=np.flatnonzero(y==1);ts=[]
    for _ in range(CONFIG['bootstrap_repeats']):
        ix=np.r_[g.choice(i0,len(i0)),g.choice(i1,len(i1))]
        ts.append(select(y[ix],p[ix],'f1'))
    return float(np.median(ts))

def policies(y,p,pi,effective_pi,key,bootstrap):
    t,m=curves(y,p)
    out={'default':.5,'exact_f1':float(t[np.argmax(m['f1'])]),'exact_f2':float(t[np.argmax(m['f2'])]),'exact_ba':float(t[np.argmax(m['ba'])]),'prevalence':pi,'empirical_cost10':float(t[np.argmin(m['cost10'])]),'bayes_cost10':prior_cutoff(1/11,effective_pi,pi),'empirical_fpr05':float(t[np.argmax(np.where(m['fpr']<=.05+1e-14,m['recall'],-np.inf))])}
    if bootstrap:out['bootstrap_f1']=boot_threshold(y,p,key)
    return out
