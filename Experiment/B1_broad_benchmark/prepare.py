from pathlib import Path
import ctypes as c,ctypes.util,hashlib,json,re
import numpy as np,pandas as pd
R=Path(__file__).resolve().parent
l=c.CDLL(ctypes.util.find_library('archive'));l.archive_read_new.restype=c.c_void_p
for n,args,ret in [('archive_read_support_format_all',[c.c_void_p],c.c_int),('archive_read_support_filter_all',[c.c_void_p],c.c_int),('archive_read_open_filename',[c.c_void_p,c.c_char_p,c.c_size_t],c.c_int),('archive_read_next_header',[c.c_void_p,c.POINTER(c.c_void_p)],c.c_int),('archive_entry_pathname',[c.c_void_p],c.c_char_p),('archive_entry_filetype',[c.c_void_p],c.c_uint),('archive_read_data',[c.c_void_p,c.c_void_p,c.c_size_t],c.c_ssize_t),('archive_read_free',[c.c_void_p],c.c_int)]:
 f=getattr(l,n);f.argtypes=args;f.restype=ret
manifest=[]
for src in sorted(Path('recovery').glob('*.rar')):
 root=Path('final_datasets')/src.stem;root.mkdir(parents=True,exist_ok=True);a=l.archive_read_new();l.archive_read_support_format_all(a);l.archive_read_support_filter_all(a);assert l.archive_read_open_filename(a,str(src).encode(),10240)==0;e=c.c_void_p();buf=c.create_string_buffer(1048576)
 while l.archive_read_next_header(a,c.byref(e))==0:
  rel=Path(l.archive_entry_pathname(e).decode().replace('\\','/'));assert not rel.is_absolute() and '..' not in rel.parts
  if l.archive_entry_filetype(e)!=32768:continue
  p=root/rel;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('wb') as f:
   while True:
    n=l.archive_read_data(a,buf,len(buf));assert n>=0
    if not n:break
    f.write(buf.raw[:n])
  manifest.append(dict(archive=src.name,path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 l.archive_read_free(a)
(R/'archive_manifest.json').write_text(json.dumps(manifest,indent=2))
manual={'d003':['url'],'d004':['id','attack_date'],'d010':['Ind_ID'],'d023':['FN','FP'],'d030':['Time'],'d033':['fraud_reported','police_report_available_NO','incident_date'],'d035':['fraud_flag','loan_status_Declined','loan_status_Fraudulent - Detected'],'d036':['PatientID','DoctorInCharge'],'d037':['Survival Months'],'d042':['total_admitted'],'d043':['Timestamp','ProgressionProbability'],'d044':['ProgressionProbability'],'d046':['Stroke Risk (%)'],'d048':['slos','charges','totcst','totmcst','surv2m','surv6m','dnr','dnrday'],'d049':['A','B','C','D','E','AD','DE','LD','FS','SUSP'],'d052':['label'],'d053':['TWF','HDF','PWF','OSF','RNF']}
families={'d018':'loan_approval','d021':'loan_approval','d023':'iranian_churn','d025':'iranian_churn','d043':'ovarian_risk','d044':'ovarian_risk','d016':'insurance_incident','d033':'insurance_incident','d010':'credit_approval','d013':'credit_approval'}
z=[]
for p in sorted(Path('final_datasets').rglob('*.csv')):
 if not p.is_file():continue
 ds=f'd{len(z)+1:03}';d=pd.read_csv(p,low_memory=False);d.columns=d.columns.str.strip();note=(p.parent/'Source.txt').read_text(errors='replace');m=re.search(r'Target\s+(?:Variable[s]?|Varibale|Class)\s*:\s*["“]?([^\n"”]+)',note,re.I);t=m.group(1).strip().split('(')[0].strip();matches=[v for v in d if v.lower()==t.lower()];assert len(matches)==1,(ds,t);target=matches[0];assert set(d[target].unique())=={0,1}
 drop=[v for v in d if v.startswith('Unnamed:') or v.startswith('incident_location_') or v in manual.get(ds,[])];X=d.drop(columns=[target]+drop).replace([np.inf,-np.inf],np.nan);y=d[target].astype(int);h=pd.util.hash_pandas_object(X,index=False);n1=int(y.sum());n0=len(y)-n1
 q=dict(id=ds,path=str(p),name=p.parent.name,domain=p.parts[1],target=target,n=len(d),feature_count=X.shape[1],drop_columns=drop,n0=n0,n1=n1,ir=max(n0,n1)/min(n0,n1),positive_code=1,positive_is_minority=n1<=n0,feature_duplicate_rows=int(h.duplicated().sum()),conflicting_feature_groups=int(pd.DataFrame({'h':h,'y':y}).groupby('h').y.nunique().gt(1).sum()),family=families.get(ds,ds),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),preprocessing_provenance='unknown; supplied ready data',source_note=note)
 z.append(q);print(ds,q['name'],len(d),n0,n1,flush=True)
assert len(z)==59
(R/'datasets.json').write_text(json.dumps(z,indent=2));pd.DataFrame([{k:v for k,v in q.items() if k!='source_note'} for q in z]).to_csv(R/'dataset_audit.csv',index=False)
