"""Paired descriptive benchmark analysis; no seed-level significance tests."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).parent
r=pd.concat([pd.read_csv(p) for p in (root/'results').glob('*_results.csv')],ignore_index=True)
keys=['dataset','seed','model','regime']
assert r.dataset.nunique()==12 and len(r)==720
assert not r.duplicated(keys+['policy']).any()
assert r.groupby('dataset').size().eq(60).all()
assert np.isfinite(r[['threshold','f1','balacc','precision','recall','mcc','average_precision','roc_auc']]).all().all()
r.to_csv(root/'all_results.csv',index=False)
base=r[r.policy.eq('default')].set_index(keys)
rows=[]
for policy,metric in [('tuned_f1','f1'),('tuned_balacc','balacc')]:
 t=r[r.policy.eq(policy)].set_index(keys)
 for idx,z in t.iterrows():
  b=base.loc[idx]
  rows.append(dict(zip(keys,idx))|dict(objective=metric,baseline=b[metric],tuned=z[metric],gain=z[metric]-b[metric],threshold=z.threshold,validation_minority=min(z.validation_0,z.validation_1)))
p=pd.DataFrame(rows)
p.to_csv(root/'paired_gains.csv',index=False)
s=p.groupby(['dataset','model','regime','objective']).agg(mean_gain=('gain','mean'),min_gain=('gain','min'),max_gain=('gain','max'),baseline_mean=('baseline','mean'),tuned_mean=('tuned','mean'),threshold_min=('threshold','min'),threshold_max=('threshold','max')).reset_index()
s.to_csv(root/'gain_summary.csv',index=False)
inventory=[]
for ds,d in r.groupby('dataset'):
 m=json.loads((root/'results'/f'{ds}_inventory.json').read_text())
 a=d.drop_duplicates('seed')
 inventory.append(dict(dataset=ds,n=m['n'],n0=m['n0'],n1=m['n1'],source_ir=max(m['n0'],m['n1'])/min(m['n0'],m['n1']),train_ir_min=(a[['train_0','train_1']].max(axis=1)/a[['train_0','train_1']].min(axis=1)).min(),validation_minority_min=a[['validation_0','validation_1']].min(axis=1).min(),validation_minority_max=a[['validation_0','validation_1']].min(axis=1).max(),split=m['split']))
inv=pd.DataFrame(inventory);inv.to_csv(root/'dataset_summary.csv',index=False)
text=['# Twelve-dataset exploratory threshold benchmark — 31 October 2026','','Completed: **12 datasets, 3 seeds, 216 model fits, 720 threshold-policy evaluations**. Nine datasets were added to the earlier three-dataset pilot. The protocol and learners were retained. This is a baseline benchmark accompanying the review, not a finished named-method comparison.','','## Reading the results','','Each gain is tuned test performance minus default-threshold test performance for the same fitted model and seed. F1 selection is judged by F1; balanced-accuracy selection by balanced accuracy. Seed minima/maxima are descriptive ranges, not confidence intervals. Fixed and chronological test partitions recur across seeds. No seed-level significance tests are used.','','BETH is a separate supplied-split distribution-shift case; its positive class is fixed as sus=1. Intrusion is a separate exploratory random-flow evaluation with unresolved session dependence. Airline uses an already preprocessed source and concurrent ratings. These limitations preclude a pooled deployment-performance claim.','','## Dataset size and class counts','','Source IR for APS, CARAVAN and BETH describes concatenated supplied partitions. For BETH it is especially misleading as a training-imbalance description: consult the partition counts in all_results.csv. The training IR column below is the minimum over the three seeds, before weighting/oversampling.','','| Dataset | Source N | Source IR | Min training IR | Validation minority range |','|---|---:|---:|---:|---:|']
for z in inv.itertuples():text.append(f'| {z.dataset} | {z.n:,} | {z.source_ir:.2f} | {z.train_ir_min:.2f} | {z.validation_minority_min}–{z.validation_minority_max} |')
for regime in ['plain','weighted','ros']:
 text += ['',f'## {regime}: paired performance changes','','| Dataset | Learner | ΔF1 mean [min, max] | ΔBA mean [min, max] |','|---|---|---:|---:|']
 for (ds,model),g in s[s.regime.eq(regime)].groupby(['dataset','model']):
  a=g.set_index('objective');f=a.loc['f1'];b=a.loc['balacc']
  text.append(f'| {ds} | {model} | {f.mean_gain:+.4f} [{f.min_gain:+.4f}, {f.max_gain:+.4f}] | {b.mean_gain:+.4f} [{b.min_gain:+.4f}, {b.max_gain:+.4f}] |')
fits=r.drop_duplicates(keys)
recovered=fits[fits.warning.fillna('').str.startswith('Recovered saved scores')]
warn=fits[fits.warning.notna() & ~fits.warning.fillna('').str.startswith('Recovered saved scores')]
warn.to_csv(root/'fit_warnings.csv',index=False)
text+=['','## Quality checks and interpretation','',f'Exactly 60 policy rows per dataset, with unique dataset/seed/learner/regime/policy keys and finite metrics. Recorded estimator-warning fits: {len(warn)}. Original warning status and exact timing are unavailable for {len(recovered)} fits recovered from saved predictions after an interrupted run; this is explicitly marked in all_results.csv. Total fits: {len(fits)}. Any warnings are retained in fit_warnings.csv. Predictions and split indices are preserved.','', 'The plot isolates plain-training F1 gains; each dot is one dataset mean over three seeds. It does not establish a causal effect of sample size or imbalance ratio. Dataset difficulty, feature quality, model choice and source differences remain confounded. N, IR and minority count are mathematically linked.','', 'Negative gains are retained. A validation-optimal threshold need not improve test performance. Small validation-minority counts should be reported alongside threshold and gain ranges, without attributing every failure to sample size.','', 'Next scientific step: freeze the scope of this empirical appendix, audit source/proxy/session issues, and add literature-grounded named methods only where their assumptions match. A controlled N×IR study would require a separate prespecified sampling design with fixed evaluation populations; it has not been run here. No calibration, GHOST, OTLP, OECV or ABTC comparison is claimed.','','## Files','','all_results.csv contains all metrics and partition counts; paired_gains.csv contains matched differences; gain_summary.csv contains seed summaries; dataset_summary.csv records sample context. results/ preserves scores and indices. README.md is the full protocol. PILOT_REPORT.md is the historical three-dataset pilot, not the current execution status.']
report='\n'.join(text)+'\n'
if (root/'OBSERVATIONS.md').exists():report=report.replace('## Reading the results',(root/'OBSERVATIONS.md').read_text()+'## Reading the results')
(root/'FULL_REPORT.md').write_text(report)
plain=s[s.regime.eq('plain')&s.objective.eq('f1')].merge(inv,on='dataset')
fig,axs=plt.subplots(1,3,figsize=(14,4.7))
for ax,x,label in zip(axs,['n','train_ir_min','validation_minority_min'],['Source sample count N','Minimum training imbalance ratio','Minimum validation minority count']):
 for model,marker in [('LR','o'),('RF','^')]:
  d=plain[plain.model.eq(model)&~plain.dataset.isin(['beth','intrusion'])]
  ax.scatter(d[x],d.mean_gain,label=model,marker=marker,alpha=.8)
 ax.set_xscale('log');ax.axhline(0,color='gray',lw=.8);ax.set_xlabel(label);ax.grid(alpha=.2)
axs[0].set_ylabel('Mean paired test F1 gain');axs[0].legend()
fig.suptitle('Plain training: descriptive threshold-tuning gains\nBETH and exploratory intrusion excluded; no causal trend inferred',fontsize=11)
fig.tight_layout();fig.savefig(root/'gain_context.png',dpi=180);plt.close(fig)
print(s[s.regime.eq('plain')&s.objective.eq('f1')].to_string(index=False))
print('Fits with warnings:',len(warn))
