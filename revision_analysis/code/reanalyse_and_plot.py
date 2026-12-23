"""Post-hoc revision analysis; no models are fitted. Run with --repo PATH --out PATH."""
from pathlib import Path
import argparse, json, runpy, os
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon, binomtest
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
R=args.repo.resolve();O=args.out.resolve();A=O/'analysis';F=O/'figures';A.mkdir(parents=True,exist_ok=True);F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'ps.fonttype':42})
d=pd.read_csv(R/'experiments/B1_broad_benchmark/all_results.csv')
d=d[d.positive_is_minority]
assert len(d)==57*3*2*3*11
p=d.groupby(['id','family','regime','policy']).f1.mean().unstack(['regime','policy'])
v=pd.DataFrame(index=p.index)
v['tuning']=p['plain','exact_f1']-p['plain','default']
for c in ['weighted','ros']:v[c]=p[c,'exact_f1']-p['plain','exact_f1']
v.to_csv(A/'paired_task_differences.csv')
records=[]
for unit,x in [('task',v),('provisional_family',v.groupby(level='family').mean())]:
 start=len(records)
 for c in x:
  z=x[c].to_numpy();g=np.random.default_rng(20261220)
  means=z[g.integers(0,len(z),(50000,len(z)))].mean(axis=1)
  ci=np.quantile(means,[.025,.975]);pos=int((z>1e-12).sum());neg=int((z < -1e-12).sum())
  records.append(dict(unit=unit,comparison=c,n=len(z),mean=z.mean(),median=np.median(z),ci_low=ci[0],ci_high=ci[1],wilcoxon_p=wilcoxon(z,alternative='two-sided',method='approx',zero_method='wilcox',correction=False).pvalue,sign_p=binomtest(pos,pos+neg).pvalue,gain_over_002=int((z>.02).sum()),loss_over_002=int((z < -.02).sum()),within_002=int((abs(z)<=.02).sum())))
 ps=np.array([r['wilcoxon_p'] for r in records[start:]]);order=np.argsort(ps);adj=np.minimum(1,np.maximum.accumulate(ps[order]*np.arange(len(ps),0,-1)))
 for k,q in zip(order,adj):records[start+k]['holm_p']=q
pd.DataFrame(records).to_csv(A/'paired_summary.csv',index=False)
pm=d.groupby(['id','model','regime','policy']).f1.mean().unstack(['regime','policy']);lr=[]
for model,x in pm.groupby(level='model'):
 for c,a,b in [('tuning',('plain','exact_f1'),('plain','default')),('weighted',('weighted','exact_f1'),('plain','exact_f1')),('ros',('ros','exact_f1'),('plain','exact_f1'))]:
  z=x[a]-x[b];lr.append(dict(model=model,comparison=c,mean=z.mean(),median=z.median(),n=len(z),gain_over_002=int((z>.02).sum()),loss_over_002=int((z < -.02).sum())))
pd.DataFrame(lr).to_csv(A/'learner_sensitivity.csv',index=False)
s=pd.read_csv(R/'experiments/S1_S2_synthetic/per_fit_validation_summary.csv')
keys=['geometry','separation','ir','n_train','model','regime','val_positive']
sr=s.groupby(keys).agg(fits=('seed','nunique'),mean_pass=('within_002','mean'),min_fit_pass=('within_002','min'),max_fit_pass=('within_002','max'),mean_loss=('reference_loss','mean'),min_fit_loss=('reference_loss','min'),max_fit_loss=('reference_loss','max')).reset_index()
assert sr.fits.eq(5).all();sr['pass_range']=sr.max_fit_pass-sr.min_fit_pass;sr.to_csv(A/'synthetic_fit_variability.csv',index=False)
ss=sr.groupby('val_positive').agg(cells=('fits','size'),median_pass_range=('pass_range','median'),mean_pass_range=('pass_range','mean'),max_pass_range=('pass_range','max'));ss.to_csv(A/'synthetic_variability_summary.csv')

def save(fig,num):
 for ext in ['pdf','eps','png']:fig.savefig(F/f'Fig{num}.{ext}',dpi=600,facecolor='white',bbox_inches='tight')
 plt.close(fig)

# Original conceptual drawing functions, corrected to distinguish an argmax equivalence.
src=(R/'results/figures/make_review_figures.py').read_text()
src=src.replace('BA (≡ Youden J),','BA / Youden J,')
src=src.replace("fig.savefig(path, dpi=300", "fig.savefig(path, dpi=600")
src=src[:src.rfind("taxonomy('Figure1_taxonomy.png')")]
ns={};exec(compile(src,'conceptual_figures','exec'),ns)
for num,fun in [(1,'taxonomy'),(2,'pipeline')]:
 for ext in ['pdf','eps','png']:ns[fun](F/f'Fig{num}.{ext}')

pb=pd.read_csv(R/'experiments/B1_broad_benchmark/paired_balancing.csv');pb=pb[pb.positive_is_minority]
fig,axs=plt.subplots(1,2,figsize=(7.0,2.8),sharex=True)
for ax,col,label in zip(axs,['weighted_gain','ros_gain'],['(a) Weighting after tuning','(b) ROS after tuning']):
 z=pb[col].to_numpy();ax.scatter(z,np.arange(len(z)),s=9,c='#245a81');ax.axvline(0,c='black',lw=.7)
 for t in [-.02,.02]:ax.axvline(t,c='#a24b20',ls='--',lw=.8)
 ax.set(title=label,xlabel='Paired test F1 difference',yticks=[])
axs[0].set_ylabel('Task–learner conditions');fig.tight_layout();save(fig,3)
ov=pd.read_csv(R/'experiments/S1_S2_synthetic/validation_overview.csv')
fig,axs=plt.subplots(1,2,figsize=(7.0,2.8))
for model,c,m in [('LR','#245a81','o'),('RF','#b35e28','s')]:
 z=ov[ov.model.eq(model)].sort_values('val_positive')
 for ax,col in zip(axs,['mean_reference_loss','mean_f1']):ax.plot(z.val_positive,z[col],marker=m,color=c,label=model);ax.set(xlabel='Selection positives, k',xticks=[5,20,50,100])
axs[0].set_ylabel('Mean signed reference loss');axs[1].set_ylabel('Mean test F1');axs[0].set_title('(a) Selection loss');axs[1].set_title('(b) Absolute performance');axs[0].legend();fig.tight_layout();save(fig,4)
rs=pd.read_csv(R/'experiments/R1_R2_real_extension/summary_sensitivity.csv')
fig,axs=plt.subplots(1,2,figsize=(7.0,2.8))
for ds,m in [('aps','o'),('shoppers','s'),('credit','^'),('caravan','D')]:
 z=rs[rs.dataset.eq(ds)&rs.setting.str.startswith('positive_')].copy();z['k']=z.setting.str.extract(r'(\d+)').astype(int);z=z.sort_values('k');axs[0].plot(z.k,z.mean_f1,marker=m,label=ds.title())
z=rs[rs.dataset.eq('shill')].copy();z['fraction']=z.setting.str.replace('groups_','',regex=False).astype(float);z=z.sort_values('fraction');axs[1].plot(z.fraction*100,z.mean_f1,marker='o',c='#245a81')
axs[0].set(xlabel='Selection positives, k',ylabel='Mean test F1',title='(a) Row-sampled tasks');axs[0].legend(fontsize=7,ncol=2);axs[1].set(xlabel='Validation auctions retained (%)',ylabel='Mean test F1',title='(b) Shill: group sampling');fig.tight_layout();save(fig,5)
fig,ax=plt.subplots(figsize=(6.8,3.3))
for k,z in sr.groupby('val_positive'):ax.scatter(np.full(len(z),k),z.pass_range,s=8,alpha=.35,c='#245a81')
ax.plot(ss.index,ss.median_pass_range,c='#a24b20',marker='s',label='Median across 144 cells');ax.set(xlabel='Selection positives, k',ylabel='Range of five fit-level pass fractions',xticks=[5,10,20,50,100]);ax.legend(fontsize=8);fig.tight_layout();save(fig,'S1')
json.dump({'analysis':'Post-hoc exploratory analysis of saved outputs; no refits','bootstrap_repetitions':50000,'bootstrap_seed':20261220,'ci':'Percentile interval for equal-unit mean paired difference','units':['57 tasks','53 provisional source families'],'multiplicity':'Holm within each set of three Wilcoxon comparisons','limitations':'Task exchangeability and provisional family independence are not established; intervals do not include upstream provenance uncertainty. Synthetic ranges describe five fitted models, not confidence bounds.'},open(A/'analysis_settings.json','w'),indent=2)
print(pd.DataFrame(records).to_string(index=False));print(ss.to_string())
