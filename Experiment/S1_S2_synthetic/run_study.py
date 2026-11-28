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

def oracle_posterior(x,geometry,d,pi):
    a=d*x[:,0]-d*d/2
    if geometry=='bimodal':a=logsumexp(np.vstack([a,-d*x[:,0]-d*d/2]),axis=0)-np.log(2)
    return expit(a+logit(pi))

def atomic_csv(rows,path):
    p=path.with_suffix('.tmp');pd.DataFrame(rows).to_csv(p,index=False);os.replace(p,path)

def case_id(case):return '_'.join(str(x) for x in case)

def run_case(case):
    geometry,d,ir,n,seed=case;cid=case_id(case);dest=ROOT/'cases';done=dest/f'{cid}.done.json'
    if done.exists():return cid,'cached'
    start=time.perf_counter();pi=1/(ir+1);base=(geometry,d,ir,seed)
    n1=int(round(n*pi));n0=n-n1
    xt,yt=generate(geometry,d,n0,n1,(*base,'train',n))
    xr,yr=generate(geometry,d,5000,5000,(*base,'reference'))
    xe,ye=generate(geometry,d,5000,5000,(*base,'test'))
    # These finite pool identities must never overlap by stream, even across repeated fits.
    assert (*base,'reference')!=(*base,'test')!=(*base,'train',n)
    val=[]
    for j in range(10):val.append(generate(geometry,d,ir*100,100,(*base,'validation',j)))
    rows=[];fitrows=[];shiftrows=[]
    for model in ['LR','RF']:
      for regime in ['plain','weighted','ros']:
        sc=StandardScaler().fit(xt);a=sc.transform(xt);trainy=yt.copy()
        if regime=='ros':
            ix=np.r_[np.arange(n),rng(*base,'ros',n).choice(np.flatnonzero(yt==1),n0-n1)]
            a=a[ix];trainy=yt[ix]
        cw='balanced' if regime=='weighted' else None
        clf=LogisticRegression(solver='liblinear',max_iter=3000,class_weight=cw,random_state=seed) if model=='LR' else RandomForestClassifier(n_estimators=100,min_samples_leaf=2,n_jobs=1,class_weight=cw,random_state=seed)
        fitstart=time.perf_counter()
        with warnings.catch_warnings(record=True) as ww:
            warnings.simplefilter('always');clf.fit(a,trainy)
        fitseconds=time.perf_counter()-fitstart
        pred=lambda x:clf.predict_proba(sc.transform(x))[:,1]
        pr=pred(xr);pe=pred(xe);p0,p1=pe[:5000],pe[5000:]
        rt=select(yr,pr,'f1',pi);ref=float(evaluate(p0,p1,[rt],pi)['f1'][0])
        effective_pi=pi if regime!='plain' else n1/n
        if regime!='plain':effective_pi=.5
        fitrows.append(dict(case=cid,geometry=geometry,separation=d,ir=ir,n_train=n,seed=seed,model=model,regime=regime,train_positive=n1,actual_train_ir=n0/n1,fit_seconds=fitseconds,warning='; '.join(str(w.message) for w in ww),reference_threshold=rt,reference_test_f1=ref))
        meta=dict(case=cid,geometry=geometry,separation=d,ir=ir,n_train=n,seed=seed,model=model,regime=regime,train_positive=n1,reference_test_f1=ref)
        allpv=[pred(xv) for xv,yv in val]
        for j,((xv,yv),pv) in enumerate(zip(val,allpv)):
          for k in CONFIG['minority_counts']:
            idx=np.r_[np.arange(ir*k),np.arange(ir*100,ir*100+k)]
            y=yv[idx];p=pv[idx]
            noise_levels=[0.,.1,.2] if j<3 and k in [10,50] else [0.]
            for noise in noise_levels:
                yn=y.copy();q=int(np.floor(noise*k))
                if q:
                    g=rng(*base,'noise',j,k,noise)
                    yn[g.choice(np.flatnonzero(y==1),q,replace=False)]=0
                    yn[g.choice(np.flatnonzero(y==0),q,replace=False)]=1
                assert yn.sum()==k
                pp=policies(yn,p,pi,effective_pi,(*base,'bootstrap',n,model,regime,j,k),regime=='plain' and noise==0)
                vals=evaluate(p0,p1,list(pp.values()),pi)
                for z,(policy,cut) in enumerate(pp.items()):
                    record=meta|dict(val_draw=j,val_positive=k,val_negative=ir*k,noise_positive_fraction=noise,noise_overall_fraction=2*q/len(y),policy=policy,threshold=cut)
                    record.update({m:float(v[z]) for m,v in vals.items()})
                    record['reference_loss']=ref-record['f1'];record['within_002']=int(record['reference_loss']<=.02+1e-12)
                    rows.append(record)
                # Independent direct-count spot check of efficient evaluation, every fitted model.
                if j==0 and k==5 and noise==0:
                    v=metrics(np.mean(p1>=pp['exact_f1']),np.mean(p0>=pp['exact_f1']),pi)
                    assert np.isclose(float(v['f1']),rows[-len(pp)+list(pp).index('exact_f1')]['f1'])
        if n==5000 and ir==50 and regime=='plain':
            xc,yc=generate(geometry,d,5000,100,(*base,'calibration'))
            pc=pred(xc)
            calibrator=LogisticRegression(C=1e6,solver='lbfgs',max_iter=1000).fit(logit(np.clip(pc,1e-8,1-1e-8)).reshape(-1,1),yc)
            cal=lambda p:calibrator.predict_proba(logit(np.clip(p,1e-8,1-1e-8)).reshape(-1,1))[:,1]
            for score_kind in ['raw','sigmoid']:
                ep=pe if score_kind=='raw' else cal(pe)
                for j,pv in enumerate(allpv):
                    ix=np.r_[np.arange(50*50),np.arange(50*100,50*100+50)]
                    y=val[j][1][ix];p=pv[ix] if score_kind=='raw' else cal(pv[ix])
                    for tir in [5,50,200]:
                        targetpi=1/(tir+1)
                        pp={'default':.5,'prior_adjusted_default':prior_cutoff(.5,pi,targetpi),'source_empirical_cost10':select(y,p,'cost10'),'target_weighted_cost10':select(y,p,'cost10',targetpi),'bayes_cost10_source':1/11,'bayes_cost10_prior_adjusted':prior_cutoff(1/11,pi,targetpi)}
                        vals=evaluate(ep[:5000],ep[5000:],list(pp.values()),targetpi)
                        for z,(policy,cut) in enumerate(pp.items()):shiftrows.append(meta|dict(score_kind=score_kind,val_draw=j,target_ir=tir,policy=policy,threshold=cut,**{m:float(v[z]) for m,v in vals.items()}))
            # Density-oracle diagnostic is separate from trained model performance.
            for tir in [5,50,200]:
                op=oracle_posterior(xe,geometry,d,1/(tir+1));v=evaluate(op[:5000],op[5000:],[1/11],1/(tir+1))
                shiftrows.append(meta|dict(score_kind='density_oracle',val_draw=-1,target_ir=tir,policy='bayes_cost10_oracle',threshold=1/11,**{m:float(a[0]) for m,a in v.items()}))
    atomic_csv(rows,dest/f'{cid}_results.csv');atomic_csv(fitrows,dest/f'{cid}_fits.csv')
    if shiftrows:atomic_csv(shiftrows,dest/f'{cid}_shift.csv')
    done.write_text(json.dumps(dict(case=case,rows=len(rows),base_fits=len(fitrows),shift_rows=len(shiftrows),seconds=time.perf_counter()-start)))
    return cid,round(time.perf_counter()-start,1)

def cases():
    import itertools
    return list(itertools.product(CONFIG['geometries'],CONFIG['separations'],CONFIG['ratios'],CONFIG['train_sizes'],CONFIG['seeds']))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--workers',type=int,default=4);ap.add_argument('--smoke',action='store_true');args=ap.parse_args()
    (ROOT/'cases').mkdir(exist_ok=True)
    digest=hashlib.sha256(Path(__file__).read_bytes()+json.dumps(CONFIG,sort_keys=True).encode()).hexdigest()
    env=ROOT/'environment.json'
    if env.exists():assert json.loads(env.read_text())['code_config_sha256']==digest,'Code/config changed; use a new output directory.'
    else:env.write_text(json.dumps(dict(numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,scipy=scipy.__version__,config=CONFIG,code_config_sha256=digest),indent=2))
    jobs=cases()[:1] if args.smoke else cases()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        fs=[pool.submit(run_case,c) for c in jobs]
        for i,f in enumerate(as_completed(fs),1):print(i,'/',len(jobs),f.result(),flush=True)
