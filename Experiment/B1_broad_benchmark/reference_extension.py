from pathlib import Path
import argparse,json,time,warnings,hashlib,os
from concurrent.futures import ProcessPoolExecutor,as_completed
import numpy as np
import pandas as pd
from scipy.special import logit
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler,OneHotEncoder
import sklearn,scipy
import threshold_core as tc
import source_loader as src

ROOT=Path(__file__).resolve().parent
SEEDS=[42,137,2026]

class Eval:
 def __init__(self,y,p):
  self.n0=int((y==0).sum());self.n1=int((y==1).sum());self.p0=np.sort(p[y==0]);self.p1=np.sort(p[y==1]);self.pi=float(y.mean())
 def at(self,policies,prior=None):
  ts=np.array(list(policies.values()));fp=self.n0-np.searchsorted(self.p0,ts,side='left');tp=self.n1-np.searchsorted(self.p1,ts,side='left')
  m=tc.metrics(tp/self.n1,fp/self.n0,self.pi if prior is None else prior)
  for i,(policy,t) in enumerate(policies.items()):
   yield dict(policy=policy,threshold=t,tp=int(tp[i]),fp=int(fp[i]),fn=int(self.n1-tp[i]),tn=int(self.n0-fp[i]),evaluation_prior=self.pi if prior is None else prior,**{k:float(v[i]) for k,v in m.items()})

def rules(y,p,pi,effective,key,bootstrap=True,groups=None):
 pp=tc.policies(y,p,pi,effective,key,False)
 # Preserve exact original pilot tie handling for the two pre-existing objectives.
 pp['exact_f1']=src.threshold(y,p,'f1');pp['exact_ba']=src.threshold(y,p,'ba')
 if bootstrap:
  if groups is None:pp['bootstrap_f1']=tc.boot_threshold(y,p,key)
  else:
   unique=np.unique(groups);g=tc.rng(*key);tt=[]
   for _ in range(100):
    chosen=g.choice(unique,len(unique));ix=np.concatenate([np.flatnonzero(groups==v) for v in chosen])
    if len(np.unique(y[ix]))==2:tt.append(src.threshold(y[ix],p[ix],'f1'))
    if len(tt)==11:break
   if len(tt)!=11:raise ValueError('Unable to form 11 valid Shill auction bootstrap draws')
   pp['bootstrap_f1']=float(np.median(tt))
 return pp

def write(rows,name):
 p=ROOT/name;p.parent.mkdir(exist_ok=True,parents=True);tmp=p.with_suffix('.tmp');pd.DataFrame(rows).to_csv(tmp,index=False);os.replace(tmp,p)

def r1(scores,data_root):
 baseline=pd.concat([pd.read_csv(p) for p in scores.glob('*_results.csv')],ignore_index=True)
 _,shilly,shillgroups,_,_=src.load(data_root,'shill')
 full=[];sensitivity=[];noise_rows=[];skips=[];indices={};checks=0
 for ds in src.FILES:
  for seed in SEEDS:
   split=np.load(scores/f'{ds}_split_{seed}.npz');groups=shillgroups[split['validation']] if ds=='shill' else None
   for model in ['LR','RF']:
    for regime in ['plain','weighted','ros']:
     a=np.load(scores/f'{ds}_{seed}_{model}_{regime}_scores.npz');y=a['validation_y'];p=a['validation_score'];ty=a['test_y'];tp=a['test_score']
     assert len(y)==len(split['validation']) and len(ty)==len(split['test'])
     if ds=='shill':assert np.array_equal(y,shilly[split['validation']])
     br=baseline[(baseline.dataset==ds)&(baseline.seed==seed)&(baseline.model==model)&(baseline.regime==regime)]
     b=br.iloc[0];pi=b.train_1/(b.train_1+b.train_0);effective=pi if regime=='plain' else .5
     ev=Eval(ty,tp);meta=dict(dataset=ds,seed=seed,model=model,regime=regime,full_val_positive=int(y.sum()),full_val_negative=int((y==0).sum()),test_positive=ev.n1,test_negative=ev.n0,train_prior=pi)
     pp=rules(y,p,pi,effective,('r1-full',ds,seed,model,regime),True,groups)
     pp.update(all_negative=float(np.nextafter(1.,np.inf)),all_positive=0.)
     rr=list(ev.at(pp));full.extend(meta|z for z in rr)
     for old,new in [('default','default'),('tuned_f1','exact_f1'),('tuned_balacc','exact_ba')]:
      v=next(z for z in rr if z['policy']==new);o=br[br.policy.eq(old)].iloc[0]
      assert np.isclose(v['f1'],o.f1,atol=1e-12) and np.isclose(v['ba'],o.balacc,atol=1e-12),(ds,seed,model,regime,old)
      checks+=1
     full_f1=next(z['f1'] for z in rr if z['policy']=='exact_f1')
     default_f1=next(z['f1'] for z in rr if z['policy']=='default')
     if ds not in ['aps','shoppers','caravan','credit','shill']:continue
     n1=int(y.sum());n0=len(y)-n1
     for draw in range(30):
      g=tc.rng('r1-subset',ds,seed,draw)
      if ds=='shill':
       ug=np.unique(groups);order=g.permutation(ug);subsets=[(f'groups_{f}',np.flatnonzero(np.isin(groups,order[:max(1,int(np.ceil(len(ug)*f)))]))) for f in [.1,.25,.5,.75]]
      else:
       i0=g.permutation(np.flatnonzero(y==0));i1=g.permutation(np.flatnonzero(y==1))
       subsets=[(f'positive_{k}',np.r_[i0[:int(round(k*n0/n1))],i1[:k]]) for k in [5,10,20,50,100,200] if k<=n1 and int(round(k*n0/n1))<=n0]
      for setting,ix in subsets:
       yy=y[ix];pv=p[ix]
       if model=='LR' and regime=='plain':indices[f'{ds}_{seed}_{draw}_{setting}']=ix
       if len(np.unique(yy))<2:
        skips.append(meta|dict(draw=draw,setting=setting,reason='single-class whole-group subset'));continue
       gp=groups[ix] if groups is not None else None
       cuts=rules(yy,pv,pi,effective,('r1-boot',ds,seed,model,regime,draw,setting),True,gp)
       mm=meta|dict(draw=draw,setting=setting,val_positive=int(yy.sum()),val_negative=int((yy==0).sum()),full_validation_f1=full_f1,default_f1=default_f1)
       sensitivity.extend(mm|z for z in ev.at(cuts))
       if ds!='shill' and draw<5 and int(yy.sum()) in [10,50]:
        for eta in [.1,.2]:
         yn=yy.copy();q=int(np.floor(eta*yy.sum()));ng=tc.rng('r1-noise',ds,seed,draw,setting,eta)
         yn[ng.choice(np.flatnonzero(yy==1),q,replace=False)]=0;yn[ng.choice(np.flatnonzero(yy==0),q,replace=False)]=1
         assert yn.sum()==yy.sum()
         cuts=rules(yn,pv,pi,effective,(),False)
         noise_rows.extend(mm|dict(noise_positive_fraction=eta,noise_overall_fraction=2*q/len(yy))|z for z in ev.at(cuts))
  print('R1',ds,'completed',flush=True)
 write(full,'r1_full.csv');write(sensitivity,'r1_sensitivity.csv');write(noise_rows,'r1_noise.csv');write(skips,'r1_skips.csv')
 np.savez_compressed(ROOT/'r1_subset_indices.npz',**indices)
 (ROOT/'r1_verification.json').write_text(json.dumps(dict(original_metric_checks=checks,score_models=216,full_rows=len(full),sensitivity_rows=len(sensitivity),noise_rows=len(noise_rows),skipped_rows=len(skips)),indent=2))

def preprocessing(X):
 num=X.select_dtypes(include=np.number).columns.tolist();cat=[c for c in X if c not in num]
 return ColumnTransformer([('num',Pipeline([('impute',SimpleImputer(strategy='median',keep_empty_features=True)),('scale',StandardScaler())]),num),('cat',Pipeline([('impute',SimpleImputer(strategy='most_frequent')),('encode',OneHotEncoder(handle_unknown='ignore'))]),cat)])

def r2_case(args):
 ds,seed,scores,data_root=args;scores=Path(scores);cid=f'{ds}_{seed}'
 if (ROOT/f'r2/{cid}_done.json').exists():return cid,'cached'
 X,y,_,_,_=src.load(data_root,ds);split=np.load(scores/f'{ds}_split_{seed}.npz');tr=split['train'];va=split['validation'];te=split['test']
 pool,ca=train_test_split(tr,test_size=.2,stratify=y[tr],random_state=seed+700)
 assert not(set(pool)&set(ca) or set(tr)&set(va) or set(tr)&set(te) or set(va)&set(te))
 original_pi=float(y[tr].mean());cal_pi=float(y[ca].mean());vpi=float(y[va].mean())
 g=tc.rng('r2-training',ds,seed);p0=g.permutation(pool[y[pool]==0]);p1=g.permutation(pool[y[pool]==1])
 rows=[];shift=[];fits=[];indices={'calibration':ca,'validation':va,'test':te,'training_pool':pool}
 for n in [1000,5000]:
  for ir in [10,50,200]:
   n1=int(round(n/(ir+1)));n0=n-n1
   assert n1<=len(p1) and n0<=len(p0),'Prespecified cell infeasible; do not silently oversample original pool'
   ix=np.r_[p0[:n0],p1[:n1]];indices[f'train_{n}_{ir}']=ix
   prep=preprocessing(X);A=prep.fit_transform(X.iloc[ix]);C=prep.transform(X.iloc[ca]);V=prep.transform(X.iloc[va]);T=prep.transform(X.iloc[te])
   for model in ['LR','RF']:
    for regime in ['plain','weighted','ros']:
     aa=A;yy=y[ix];w='balanced' if regime=='weighted' else None
     if regime=='ros':
      extra=tc.rng('r2-ros',ds,seed,n,ir).choice(np.flatnonzero(yy==1),n0-n1);ii=np.r_[np.arange(len(yy)),extra];aa=A[ii];yy=yy[ii]
     clf=LogisticRegression(solver='liblinear',max_iter=3000,class_weight=w,random_state=seed) if model=='LR' else RandomForestClassifier(n_estimators=100,min_samples_leaf=2,n_jobs=1,class_weight=w,random_state=seed)
     start=time.perf_counter()
     with warnings.catch_warnings(record=True) as ww:
      warnings.simplefilter('always');clf.fit(aa,yy)
     pc=clf.predict_proba(C)[:,1];pv=clf.predict_proba(V)[:,1];pt=clf.predict_proba(T)[:,1]
     with warnings.catch_warnings(record=True) as cw:
      warnings.simplefilter('always');cal=LogisticRegression(C=1e6,max_iter=1000).fit(logit(np.clip(pc,1e-8,1-1e-8)).reshape(-1,1),y[ca])
     calibrate=lambda p:cal.predict_proba(logit(np.clip(p,1e-8,1-1e-8)).reshape(-1,1))[:,1]
     cv=calibrate(pv);ct=calibrate(pt)
     np.savez_compressed(ROOT/f'r2/{cid}_{n}_{ir}_{model}_{regime}_scores.npz',validation_y=y[va],test_y=y[te],validation_raw=pv,test_raw=pt,validation_calibrated=cv,test_calibrated=ct)
     meta=dict(dataset=ds,seed=seed,n_train=n,nominal_train_ir=ir,actual_train_ir=n0/n1,train_positive=n1,model=model,regime=regime,calibration_n=len(ca),calibration_positive=int(y[ca].sum()),validation_positive=int(y[va].sum()),test_positive=int(y[te].sum()),test_negative=int((y[te]==0).sum()),target_prior_estimate=original_pi)
     fits.append(meta|dict(seconds=time.perf_counter()-start,warning='; '.join(str(a.message) for a in ww),calibration_warning='; '.join(str(a.message) for a in cw)))
     for kind,v,t in [('raw',pv,pt),('sigmoid',cv,ct)]:
      effective=(n1/n if regime=='plain' else .5) if kind=='raw' else cal_pi
      pp=rules(y[va],v,original_pi,effective,('r2-boot',ds,seed,n,ir,model,regime,kind),True)
      ev=Eval(y[te],t);rows.extend(meta|dict(score_kind=kind)|z for z in ev.at(pp))
      for tir in [5,50,200]:
       tpi=1/(tir+1)
       # Unadjusted analytical rule uses source effective prior; adjusted uses known hypothetical target prior.
       cuts={'source_empirical_cost10':tc.select(y[va],v,'cost10'),'target_weighted_cost10':tc.select(y[va],v,'cost10',tpi),'bayes_cost10_unadjusted':1/11,'bayes_cost10_adjusted':tc.prior_cutoff(1/11,effective,tpi)}
       shift.extend(meta|dict(score_kind=kind,hypothetical_target_ir=tir)|z for z in ev.at(cuts,tpi))
   print('R2',cid,n,ir,'done',flush=True)
 write(rows,f'r2/{cid}_results.csv');write(shift,f'r2/{cid}_shift.csv');write(fits,f'r2/{cid}_fits.csv');np.savez_compressed(ROOT/f'r2/{cid}_indices.npz',**indices)
 (ROOT/f'r2/{cid}_done.json').write_text(json.dumps(dict(base_fits=len(fits),calibration_fits=len(fits),result_rows=len(rows),shift_rows=len(shift))))
 return cid,len(fits)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['r1','r2'],required=True);ap.add_argument('--scores',type=Path,required=True);ap.add_argument('--data-root',required=True);ap.add_argument('--workers',type=int,default=4);args=ap.parse_args()
 (ROOT/'r2').mkdir(exist_ok=True)
 env=ROOT/f'environment_{args.stage}.json';env.write_text(json.dumps(dict(numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__,arguments={k:str(v) for k,v in vars(args).items()},code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2))
 if args.stage=='r1':r1(args.scores,args.data_root)
 else:
  with ProcessPoolExecutor(max_workers=args.workers) as pool:
   jobs=[pool.submit(r2_case,(ds,s,str(args.scores),args.data_root)) for ds in ['aps','shoppers'] for s in SEEDS]
   for f in as_completed(jobs):print(f.result(),flush=True)
