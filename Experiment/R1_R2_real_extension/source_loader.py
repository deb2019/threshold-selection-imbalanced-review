"""Threshold-review pilot. Inputs are user-supplied original archives, extracted first."""
import argparse, json, time, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, GroupShuffleSplit
from sklearn.metrics import f1_score, balanced_accuracy_score, precision_score, recall_score, matthews_corrcoef, average_precision_score, roc_auc_score

FILES = {
 'blood':'transfusion.data', 'cervical':'risk_factors_cervical_cancer.csv',
 'infrared':'The Infrared Thermography Temperature.csv', 'credit':'creditcard.csv',
 'shill':'Shill Bidding Dataset.csv', 'intrusion':'Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv',
 'ozone':'ozone.csv', 'aps':'aps_failure_training_set.csv',
 'caravan':'caravan-insurance-challenge.csv', 'shoppers':'online_shoppers_intention.csv',
 'airline':'preprocessed_airline_dataset.csv', 'beth':'labelled_training_data.csv'}

def find(root, name):
    paths=[p for p in Path(root).rglob(name) if not any(v.startswith('.') for v in p.parts)]
    if len(paths)!=1: raise ValueError(f'Expected one {name}, found {len(paths)}')
    return paths[0]

def read(path):
    skip=0
    if path.name.startswith('aps_failure_'):
        with path.open() as f:
            for i,line in enumerate(f):
                if line.startswith('class,'): skip=i; break
    d=pd.read_csv(path, skiprows=skip, na_values=['?','na'], encoding_errors='replace',low_memory=False)
    d.columns=d.columns.str.strip()
    return d

def load(root, name):
    p=find(root,FILES[name]); d=read(p); meta={'dataset':name,'source':str(p),'split':'stratified_60_20_20','positive_definition':''}
    groups=None; fixed=None
    if name=='aps':
        z=read(find(root,'aps_failure_test_set.csv')); k=len(d); d=pd.concat([d,z],ignore_index=True)
        fixed=(np.arange(k), np.arange(k,len(d))); target='class'; y=d[target].eq('pos').astype(int)
        meta.update(split='provided_test_inner_stratified',positive_definition='class=pos')
    elif name=='beth':
        v=read(find(root,'labelled_validation_data.csv')); z=read(find(root,'labelled_testing_data.csv'))
        a,b=len(d),len(d)+len(v); d=pd.concat([d,v,z],ignore_index=True)
        fixed=(np.arange(a),np.arange(a,b),np.arange(b,len(d))); target='sus'; y=d[target].astype(int)
        meta.update(split='provided_train_validation_test_shift_case',positive_definition='sus=1; never relabel by test majority')
    elif name=='blood': target=d.columns[-1]; y=d[target].astype(int); meta['positive_definition']='donation=1'
    elif name=='cervical': target='Biopsy'; y=d[target].astype(int); meta['positive_definition']='Biopsy=1'
    elif name=='infrared': target='aveOralF'; y=d[target].ge(38).astype(int); meta['positive_definition']='aveOralF>=38; derived endpoint, oral measurement excluded'
    elif name=='credit':
        d=d.sort_values('Time',kind='stable').reset_index(drop=True); target='Class'; y=d[target].astype(int)
        meta.update(split='chronological_60_20_20',positive_definition='Class=1')
    elif name=='shill':
        target='Class'; y=d[target].astype(int); groups=d['Auction_ID'].to_numpy()
        meta.update(split='auction_group_60_20_20_approx',positive_definition='Class=1')
    elif name=='intrusion':
        target='Label'; y=d[target].str.strip().ne('BENIGN').astype(int)
        meta.update(positive_definition='any Web Attack vs BENIGN',split='stratified_exploratory_flow_split')
    elif name=='ozone':
        d=d.assign(_date=pd.to_datetime(d.Date)).sort_values('_date',kind='stable').drop(columns='_date').reset_index(drop=True)
        target='target'; y=d[target].astype(int); meta.update(split='chronological_60_20_20',positive_definition='target=1')
    elif name=='caravan':
        target='CARAVAN'; y=d[target].astype(int)
        fixed=(np.flatnonzero(d.ORIGIN.eq('train')),np.flatnonzero(d.ORIGIN.eq('test')))
        meta.update(split='provided_test_inner_stratified',positive_definition='CARAVAN=1')
    elif name=='shoppers': target='Revenue'; y=d[target].astype(int); meta['positive_definition']='Revenue=True'
    elif name=='airline':
        target='recommended'; y=d[target].str.strip().str.lower().eq('yes').astype(int)
        meta['positive_definition']='recommended=yes; observed post-review outcome, not prospective forecasting'
    drop=[target]
    if name=='cervical': drop+=['Hinselmann','Schiller','Citology','Dx:Cancer','Dx:CIN','Dx:HPV','Dx']
    if name=='shill': drop+=['Record_ID','Auction_ID','Bidder_ID']
    if name=='credit': drop+=['Time']
    if name=='ozone': drop+=['Date']
    if name=='caravan': drop+=['ORIGIN']
    if name=='beth':
        # Fixed numeric feature set: exclude both annotation and identifiers.
        keep=['eventId','argsNum','returnValue']; X=d[keep].copy()
    elif name=='airline':
        keep=['rating','seat_comfort','cabin_staff_service','food_beverages','ground_service','value_for_money','entertainment']
        X=d[keep].replace(-1,np.nan).copy()
    else: X=d.drop(columns=drop,errors='ignore').copy()
    X=X.replace([np.inf,-np.inf],np.nan)
    for c in X.select_dtypes(include='object'):
        conv=pd.to_numeric(X[c],errors='coerce')
        if conv.notna().sum()==X[c].notna().sum(): X[c]=conv
    y=y.to_numpy(dtype=int)
    assert set(np.unique(y))=={0,1}
    meta.update(n=len(y),features=len(X.columns),n0=int((y==0).sum()),n1=int(y.sum()),excluded_columns=[c for c in d if c not in X])
    return X,y,groups,fixed,meta

def splits(y,groups,fixed,mode,seed):
    if fixed is not None:
        if len(fixed)==3: return fixed
        dev,te=fixed; tr,va=train_test_split(dev,test_size=.25,stratify=y[dev],random_state=seed); return tr,va,te
    ids=np.arange(len(y))
    if mode.startswith('chronological'):return ids[:int(.6*len(y))],ids[int(.6*len(y)):int(.8*len(y))],ids[int(.8*len(y)):]
    if groups is not None:
        dev,te=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=seed).split(ids,y,groups))
        a,b=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=seed+1).split(dev,y[dev],groups[dev]))
        return dev[a],dev[b],te
    dev,te=train_test_split(ids,test_size=.2,stratify=y,random_state=seed)
    tr,va=train_test_split(dev,test_size=.25,stratify=y[dev],random_state=seed+1)
    return tr,va,te

def threshold(y,p,objective):
    # All distinct prediction sets, including all-negative; tied scores grouped.
    order=np.argsort(-p,kind='stable'); s=p[order]; z=y[order]
    ends=np.r_[np.flatnonzero(s[:-1]!=s[1:]),len(s)-1]
    tp=np.r_[0,np.cumsum(z)[ends]]; fp=np.r_[0,ends+1-np.cumsum(z)[ends]]
    pos=y.sum();neg=len(y)-pos;fn=pos-tp
    if objective=='f1': val=np.divide(2*tp,2*tp+fp+fn,out=np.zeros_like(tp,dtype=float),where=(2*tp+fp+fn)>0)
    else: val=.5*(tp/pos+(neg-fp)/neg)
    ts=np.r_[np.nextafter(s[0],np.inf),s[ends]]
    # Highest threshold wins exact objective ties (fewest positive predictions).
    return float(ts[np.argmax(val)])

def measures(y,p,t):
    h=(p>=t).astype(int)
    return dict(f1=f1_score(y,h,zero_division=0),balacc=balanced_accuracy_score(y,h),
                precision=precision_score(y,h,zero_division=0),recall=recall_score(y,h,zero_division=0),
                mcc=matthews_corrcoef(y,h),average_precision=average_precision_score(y,p),roc_auc=roc_auc_score(y,p))

def run_one(root,out,name,seeds,trees,resume=False):
    X,y,groups,fixed,meta=load(root,name);out.mkdir(parents=True,exist_ok=True)
    (out/f'{name}_inventory.json').write_text(json.dumps(meta,indent=2))
    records=[]
    for seed in seeds:
        tr,va,te=splits(y,groups,fixed,meta['split'],seed)
        assert not(set(tr)&set(va) or set(tr)&set(te) or set(va)&set(te))
        if any(len(np.unique(y[a]))<2 for a in [tr,va,te]): raise ValueError(f'{name}: split has one class; no silent replacement split')
        np.savez_compressed(out/f'{name}_split_{seed}.npz',train=tr,validation=va,test=te)
        num=X.select_dtypes(include=np.number).columns.tolist();cat=[c for c in X if c not in num]
        counts={f'{s}_{v}':int((y[a]==v).sum()) for s,a in [('train',tr),('validation',va),('test',te)] for v in [0,1]}
        for model in ['LR','RF']:
            for regime in ['plain','weighted','ros']:
                cached=out/f'{name}_{seed}_{model}_{regime}_scores.npz'
                if resume and cached.exists():
                    q=np.load(cached)
                    assert np.array_equal(q['validation_y'],y[va]) and np.array_equal(q['test_y'],y[te])
                    pv=q['validation_score'];pt=q['test_score'];elapsed=float('nan');ws=[]
                    warning_text='Recovered saved scores; original fit warnings and exact timing unavailable'
                else:
                    prep=ColumnTransformer([
                        ('num',Pipeline([('impute',SimpleImputer(strategy='median',keep_empty_features=True)),('scale',StandardScaler())]),num),
                        ('cat',Pipeline([('impute',SimpleImputer(strategy='most_frequent')),('encode',OneHotEncoder(handle_unknown='ignore'))]),cat)])
                    weight='balanced' if regime=='weighted' else None
                    clf=LogisticRegression(solver='liblinear',max_iter=3000,class_weight=weight,random_state=seed) if model=='LR' else RandomForestClassifier(n_estimators=trees,min_samples_leaf=2,n_jobs=2,class_weight=weight,random_state=seed)
                    start=time.perf_counter()
                    A=prep.fit_transform(X.iloc[tr]);V=prep.transform(X.iloc[va]);T=prep.transform(X.iloc[te]);yy=y[tr]
                    if regime=='ros':
                        rng=np.random.default_rng(seed);cnt=np.bincount(yy,minlength=2);minor=np.argmin(cnt)
                        extra=rng.choice(np.flatnonzero(yy==minor),int(cnt.max()-cnt.min()),replace=True)
                        ix=np.r_[np.arange(len(yy)),extra]; A=A[ix];yy=yy[ix]
                    with warnings.catch_warnings(record=True) as ws:
                        warnings.simplefilter('always');clf.fit(A,yy)
                    pv=clf.predict_proba(V)[:,1];pt=clf.predict_proba(T)[:,1];elapsed=time.perf_counter()-start
                    warning_text='; '.join(str(z.message) for z in ws)
                policies={'default':.5,'tuned_f1':threshold(y[va],pv,'f1'),'tuned_balacc':threshold(y[va],pv,'balacc')}
                if regime=='plain':policies['prevalence']=float(y[tr].mean())
                for policy,t in policies.items():
                    records.append(dict(dataset=name,seed=seed,model=model,regime=regime,policy=policy,threshold=t,fit_predict_seconds=elapsed,warning=warning_text,**counts,**measures(y[te],pt,t)))
                np.savez_compressed(out/f'{name}_{seed}_{model}_{regime}_scores.npz',validation_y=y[va],validation_score=pv,test_y=y[te],test_score=pt)
                print(name,seed,model,regime,'done',round(elapsed,2),'s',flush=True)
    assert len(records)==20*len(seeds)
    pd.DataFrame(records).to_csv(out/f'{name}_results.csv',index=False)
    return meta

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--data-root',required=True);ap.add_argument('--out',default='results')
    ap.add_argument('--datasets',nargs='+',choices=list(FILES),default=['blood','cervical','infrared']);ap.add_argument('--seeds',nargs='+',type=int,default=[42,137,2026]);ap.add_argument('--trees',type=int,default=100);ap.add_argument('--inventory-only',action='store_true');ap.add_argument('--resume',action='store_true')
    args=ap.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    (out/'environment.json').write_text(json.dumps(dict(sklearn=sklearn.__version__,pandas=pd.__version__,numpy=np.__version__,arguments=vars(args)),indent=2))
    for name in args.datasets:
        if args.inventory_only:
            *_,meta=load(args.data_root,name);(out/f'{name}_inventory.json').write_text(json.dumps(meta,indent=2));print(name,meta['n'],meta['n1'],flush=True)
        else:run_one(args.data_root,out,name,args.seeds,args.trees,args.resume)
