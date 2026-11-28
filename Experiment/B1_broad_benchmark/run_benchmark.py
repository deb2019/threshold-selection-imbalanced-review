from pathlib import Path
import json,time,warnings,os,traceback
from concurrent.futures import ProcessPoolExecutor,as_completed
import numpy as np,pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import roc_auc_score,average_precision_score
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from reference_extension import preprocessing,Eval,rules
R=Path(__file__).resolve().parent

def run(arg):
 q,seed=arg;cid=q['id']+'_'+str(seed);out=R/'results';out.mkdir(exist_ok=True)
 if (out/f'{cid}_done.json').exists():return cid,'cached'
 d=pd.read_csv(q['path'],low_memory=False);d.columns=d.columns.str.strip();y=d[q['target']].to_numpy(dtype=int);X=d.drop(columns=[q['target']]+q['drop_columns']).replace([np.inf,-np.inf],np.nan)
 for c in X.select_dtypes(include='object'):
  conv=pd.to_numeric(X[c],errors='coerce');X[c]=conv if conv.notna().sum()==X[c].notna().sum() else X[c].fillna('__MISSING__').astype(str)
 groups=pd.util.hash_pandas_object(X,index=False).to_numpy();removed=0
 if q['id']=='d030':
  ix=np.argsort(d.Time.to_numpy(),kind='stable');a=int(.6*len(ix));b=int(.8*len(ix));tr=ix[:a];va=ix[a:b];te=ix[b:]
  keep=~np.isin(groups[va],groups[tr]);removed+=int((~keep).sum());va=va[keep];keep=~np.isin(groups[te],groups[np.r_[tr,va]]);removed+=int((~keep).sum());te=te[keep]
 else:
  folds=[v for _,v in StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=seed).split(X,y,groups)];te=folds[0];va=folds[1];tr=np.concatenate(folds[2:])
 for a,b in [(tr,va),(tr,te),(va,te)]:assert not np.intersect1d(groups[a],groups[b]).size
 for a in [tr,va,te]:
  if len(np.unique(y[a]))<2:raise ValueError('single-class partition after duplicate-group split')
 np.savez_compressed(out/f'{cid}_split.npz',train=tr,validation=va,test=te)
 support=[]
 for part,ix in [('train',tr),('validation',va),('test',te)]:support.append(dict(id=q['id'],seed=seed,partition=part,rows=len(ix),positive_rows=int(y[ix].sum()),negative_rows=int((y[ix]==0).sum()),feature_groups=len(np.unique(groups[ix])),positive_feature_groups=len(np.unique(groups[ix[y[ix]==1]])),negative_feature_groups=len(np.unique(groups[ix[y[ix]==0]]))))
 pd.DataFrame(support).to_csv(out/f'{cid}_support.csv',index=False)
 prep=preprocessing(X);A=prep.fit_transform(X.iloc[tr]);V=prep.transform(X.iloc[va]);T=prep.transform(X.iloc[te]);pi=float(y[tr].mean())
 meta={k:q[k] for k in ['id','name','domain','family','ir','n','positive_is_minority']};meta.update(seed=seed,train_positive=int(y[tr].sum()),train_negative=int((y[tr]==0).sum()),val_positive=int(y[va].sum()),val_negative=int((y[va]==0).sum()),test_positive=int(y[te].sum()),test_negative=int((y[te]==0).sum()),duplicate_rows_removed_chronological=removed)
 rows=[];fits=[]
 for model in ['LR','RF']:
  for regime in ['plain','weighted','ros']:
   scorefile=out/f'{cid}_{model}_{regime}_scores.npz';fitfile=out/f'{cid}_{model}_{regime}_fit.json'
   if scorefile.exists() and fitfile.exists():
    z=np.load(scorefile);pv=z['validation_score'];pt=z['test_score'];fm=json.load(open(fitfile))
   else:
    start=time.perf_counter();w='balanced' if regime=='weighted' else None;aa=A;yy=y[tr]
    if regime=='ros':
     g=np.random.default_rng(seed);n0=int((yy==0).sum());n1=int(yy.sum());minor=0 if n0<n1 else 1;extra=g.choice(np.flatnonzero(yy==minor),abs(n0-n1));ids=np.r_[np.arange(len(yy)),extra];aa=A[ids];yy=yy[ids]
    clf=LogisticRegression(solver='liblinear',max_iter=3000,class_weight=w,random_state=seed) if model=='LR' else RandomForestClassifier(n_estimators=100,min_samples_leaf=2,class_weight=w,random_state=seed,n_jobs=1)
    with warnings.catch_warnings(record=True) as ww:
     warnings.simplefilter('always');clf.fit(aa,yy)
    pv=clf.predict_proba(V)[:,1];pt=clf.predict_proba(T)[:,1];fm=dict(seconds=time.perf_counter()-start,warning='; '.join(str(x.message) for x in ww))
    tmp=scorefile.with_suffix('.tmp.npz');np.savez_compressed(tmp,validation_y=y[va],validation_score=pv,test_y=y[te],test_score=pt);os.replace(tmp,scorefile);fitfile.write_text(json.dumps(fm))
   mm=meta|dict(model=model,regime=regime,roc_auc=roc_auc_score(y[te],pt),average_precision=average_precision_score(y[te],pt));cuts=rules(y[va],pv,pi,pi if regime=='plain' else .5,('final',q['id'],seed,model,regime),True);cuts.update(all_negative=float(np.nextafter(1.,np.inf)),all_positive=0.)
   rows.extend(mm|r for r in Eval(y[te],pt).at(cuts));fits.append(mm|fm)
 for name,data in [('results',rows),('fits',fits)]:
  tmp=out/f'{cid}_{name}.tmp';pd.DataFrame(data).to_csv(tmp,index=False);os.replace(tmp,out/f'{cid}_{name}.csv')
 (out/f'{cid}_done.json').write_text(json.dumps(dict(fits=len(fits),evaluations=len(rows))))
 return cid,'done'
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=7);args=p.parse_args();z=json.load(open(R/'datasets.json'))
 with ProcessPoolExecutor(max_workers=args.workers) as pool:
  jobs={pool.submit(run,(q,s)):(q['id'],s) for q in z for s in [42,137,2026]}
  for f in as_completed(jobs):
   try:print(f.result(),flush=True)
   except Exception:
    cid,seed=jobs[f];err=traceback.format_exc();(R/f'error_{cid}_{seed}.txt').write_text(err);print(cid,seed,'ERROR',err[-300:],flush=True)
