from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import threshold_core as tc
_read_csv=pd.read_csv
pd.read_csv=lambda *a,**kw:_read_csv(*a,float_precision='round_trip',**kw)
R=Path(__file__).resolve().parent
f=pd.read_csv(R/'r1_full.csv');s=pd.read_csv(R/'r1_sensitivity.csv');noise=pd.read_csv(R/'r1_noise.csv')
a=pd.concat([pd.read_csv(p) for p in (R/'r2').glob('*_results.csv')]);h=pd.concat([pd.read_csv(p) for p in (R/'r2').glob('*_shift.csv')]);fits=pd.concat([pd.read_csv(p) for p in (R/'r2').glob('*_fits.csv')])
assert (len(f),len(a),len(h),len(fits))==(2376,3888,5184,216)
checks=0
for d in [f,s,noise,a,h]:
 m=tc.metrics(d.tp/(d.tp+d.fn),d.fp/(d.fp+d.tn),d.evaluation_prior)
 for k,v in m.items():assert np.allclose(d[k],v,atol=1e-12),k
 checks+=len(d)
for p in (R/'r2').glob('*_indices.npz'):
 z=np.load(p);parts=[z[k] for k in ['calibration','validation','test','training_pool']]
 for i in range(4):
  for j in range(i):assert not np.intersect1d(parts[i],parts[j]).size
 for k in z.files:
  if k.startswith('train_'):
   ix=z[k];assert len(np.unique(ix))==len(ix) and np.isin(ix,z['training_pool']).all()
score_checks=0
for key,d in a.groupby(['dataset','seed','n_train','nominal_train_ir','model','regime']):
 ds,seed,n,ir,model,regime=key;z=np.load(R/f'r2/{ds}_{seed}_{n}_{ir}_{model}_{regime}_scores.npz');y=z['test_y']
 for row in d.itertuples():
  p=z['test_raw' if row.score_kind=='raw' else 'test_calibrated'];pred=p>=row.threshold
  assert int((pred & (y==1)).sum())==row.tp and int((pred & (y==0)).sum())==row.fp
  score_checks+=1
# Small CSV rounding can move a threshold exactly onto/off a stored score. Saved threshold precision is checked above.
for name,d in [('r2_all_results',a),('r2_all_shift',h),('r2_all_fits',fits)]:d.to_csv(R/f'{name}.csv',index=False)
idx=['dataset','seed','model','regime'];p=f.pivot(index=idx,columns='policy',values='f1');p['gain_f1']=p.exact_f1-p.default
full=p.groupby('dataset')[['default','exact_f1','gain_f1','all_positive']].mean();full.to_csv(R/'summary_full_f1.csv')
ss=s[s.policy.eq('exact_f1')].copy();ss['loss_to_full']=ss.full_validation_f1-ss.f1;ss['gain_default']=ss.f1-ss.default_f1
sens=ss.groupby(['dataset','setting']).agg(mean_f1=('f1','mean'),mean_loss=('loss_to_full','mean'),loss_q90=('loss_to_full',lambda x:x.quantile(.9)),mean_gain_default=('gain_default','mean'),min_positive=('val_positive','min'),max_positive=('val_positive','max'))
sens.to_csv(R/'summary_sensitivity.csv')
# Paired regime comparison, averaged over three seeds per dataset/model/N/IR cell.
r=a[(a.policy=='exact_f1')&(a.score_kind=='raw')].pivot(index=['dataset','seed','n_train','nominal_train_ir','model'],columns='regime',values='f1')
r['weighted_gain']=r.weighted-r.plain;r['ros_gain']=r.ros-r.plain
bal=r.groupby(['dataset','n_train','nominal_train_ir','model'])[['plain','weighted','ros','weighted_gain','ros_gain']].mean();bal.to_csv(R/'summary_balancing.csv')
cal=a[a.policy.isin(['default','exact_f1','empirical_cost10','bayes_cost10'])].groupby(['dataset','score_kind','policy'])[['f1','cost10']].mean();cal.to_csv(R/'summary_calibration.csv')
shift=h.groupby(['dataset','score_kind','hypothetical_target_ir','policy']).cost10.mean();shift.to_csv(R/'summary_prior_shift.csv')
n=noise[noise.policy.eq('exact_f1')].merge(ss[idx+['draw','setting','f1']],on=idx+['draw','setting'],suffixes=('_noisy','_clean'),validate='many_to_one');n['f1_change']=n.f1_noisy-n.f1_clean
ns=n.groupby(['dataset','noise_positive_fraction']).f1_change.agg(['mean','median','min','max']);ns.to_csv(R/'summary_noise.csv')
constraint=f[f.policy.eq('empirical_fpr05')].groupby('dataset').agg(mean_fpr=('fpr','mean'),violation_fraction=('fpr',lambda x:float((x>.05+1e-12).mean())),mean_recall=('recall','mean'));constraint.to_csv(R/'summary_constraint.csv')
warn=int(fits.warning.notna().sum());cw=int(fits.calibration_warning.notna().sum())
verification=dict(confusion_metric_rows=checks,r2_score_confusion_checks=score_checks,base_fits=216,calibration_fits=216,fit_warnings=warn,calibration_warnings=cw,original_checks=json.load(open(R/'r1_verification.json')),split_checks='passed',source_checksums='all 15 original files matched after restoring truncated APS training file from original archive')
(R/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
fig,axs=plt.subplots(2,2,figsize=(10,7),constrained_layout=True)
for ax,ds in zip(axs.flat,['aps','shoppers','caravan','credit']):
 d=ss[ss.dataset.eq(ds)].copy();d['k']=d.val_positive
 for model in ['LR','RF']:
  q=d[d.model.eq(model)&d.regime.eq('plain')].groupby('k').f1.agg(['mean',lambda x:x.quantile(.1),lambda x:x.quantile(.9)])
  ax.plot(q.index,q['mean'],'o-',label=model);ax.fill_between(q.index,q.iloc[:,1],q.iloc[:,2],alpha=.15)
 ax.set(xscale='log',xlabel='Validation positives',ylabel='Test F1',title=ds.upper());ax.legend()
fig.suptitle('Plain training + F1 tuning: mean and 10–90% descriptive spread\nOverlapping validation draws; bands are not confidence intervals',fontsize=11);fig.savefig(R/'validation_sensitivity.png',dpi=170);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
for ax,ds in zip(axs,['aps','shoppers']):
 b=bal.loc[ds].reset_index()
 for regime in ['weighted','ros']:ax.scatter(np.arange(len(b)),b[regime+'_gain'],label=regime,alpha=.8)
 ax.axhline(0,color='black',lw=1);ax.set(title=ds.upper(),xlabel='N / training-IR / model cells (see CSV)',ylabel='F1 gain over plain + F1 tuning');ax.legend()
fig.savefig(R/'balancing_comparison.png',dpi=170);plt.close(fig)
def md(d):
 d=d.reset_index();return '| '+' | '.join(map(str,d.columns))+' |\n| '+' | '.join(['---']*len(d.columns))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in d.itertuples(index=False,name=None))
report=f'''# Real-data threshold extension: results and limits

Completed: 12 original tasks, 216 existing score models, 2,376 full-policy rows; {len(s):,} validation-subsample policy rows and {len(noise):,} injected-label-corruption rows. R2: 216 new base fits plus 216 sigmoid calibrators, 3,888 original-test policy evaluations and 5,184 hypothetical-prior cost evaluations. These are repeated policy evaluations, not independent experiments.

## Full-validation illustration
Means below average two learners, three regimes and three seeds equally; they describe this design, not a population ranking. Consult r1_full.csv for every individual result and class denominator. BETH is a separate supplied shift case, not evidence about a minority-positive test distribution.

{md(full.round(4))}

## Validation sensitivity
Full validation is a finite-pool comparator containing the subsamples, not an independent optimum. Signed loss can be negative. No universal sufficient minority count is inferred. Thirty overlapping draws do not provide thirty independent studies. Shill uses whole-auction fractions and variable counts; the other four datasets use fixed minority counts preserving validation IR.

{md(sens.round(4))}

## Training balancing with the same F1 objective
Across 24 dataset/N/IR/model cells (means over three seeds), weighted+tuned exceeds plain+tuned by >0.02 in {int((bal.weighted_gain>.02).sum())}; ROS+tuned does so in {int((bal.ros_gain>.02).sum())}. Weighted is worse by >0.02 in {int((bal.weighted_gain<-.02).sum())}; ROS in {int((bal.ros_gain<-.02).sum())}. This is conditional evidence, not an instruction always to combine balancing and tuning. N/IR vary in sampled training data while validation/test distributions stay fixed. Calibration consumes an additional held-out training partition. See summary_balancing.csv for all cells.

## Calibration and objective dependence
F1 tuning, balanced accuracy, F2, cost and FPR constraints answer different questions. Compare each method on its intended objective. FN=10/FP=1 is hypothetical. Analytical cutoffs assume useful posterior probabilities and the documented effective-prior approximation; neither weighted nor ROS models are automatically calibrated. Extra calibration labels are not budget-matched to raw models.

{md(cal.round(4))}

## Empirical FPR constraint
Validation FPR<=0.05 does not guarantee test/population FPR<=0.05. Descriptive violation fractions across the 18 fitted models per dataset follow, with dependencies retained; these are not binomial confidence estimates.

{md(constraint.round(4))}

## Label corruption and hypothetical prior shift
Injected validation corruption swaps equal numbers of positive and negative labels, leaving prevalence fixed. It does not estimate natural noise or natural overlap. Exact F1 tuning effects:

{md(ns.round(4))}

See summary_prior_shift.csv: target IR5/50/200 uses class-conditional reweighting, not newly observed deployment distributions. It assumes class-conditional score distributions stay fixed; target priors are stipulated, not inferred from test labels. No unknown-prior estimator or online adaptation is tested.

## Verification and limitations
{checks:,} rows had all reported metrics recomputed from confusion rates and the stated evaluation prior; {score_checks:,} R2 evaluations had test confusion counts checked against saved scores. Original 648 paired checks passed. All R2 train/calibration/validation/test partitions are disjoint, and sampled training rows are unique before ROS. Base fit warnings: {warn}; calibration warnings: {cw}. Original 15 source checksums match. An incomplete local APS training file caused an initial indexing failure; it was restored from the user archive before APS fits completed, and no failed-case result entered analysis.

Chronological Credit/Ozone tests, supplied APS/CARAVAN tests and BETH tests are reused across seeds. Test denominators can be small. Shill auctions are grouped but bidder dependence is unresolved; Intrusion flow/session dependence and Airline preprocessing/concurrent-rating limitations remain. Neither 3 seeds nor 12 heterogeneous tasks justify a universal IR boundary or sample sufficiency threshold. Real-data analysis is exploratory because pilot outcomes were already examined. Natural overlap is not measured. Streaming, fairness, instance-specific costs, rejection and certificates remain literature synthesis topics, not experimentally validated categories here.

## Reproduction
Run commands in PROTOCOL.md. input_scores/ contains the original pilot scores and splits; original data archives remain external. r2/ stores each fit's raw/calibrated scores, indices, results and warnings. real_extension.py implements the experiments; summarise_real.py verifies and summarizes them. The empirical scope is complete as specified; no new dataset is required for this extension.
'''
(R/'FULL_REPORT.md').write_text(report)
print(json.dumps(verification,indent=2));print(full.round(4));print(bal[['weighted_gain','ros_gain']].describe())
p=s[s.policy.isin(['exact_f1','bootstrap_f1'])].pivot(index=['dataset','seed','model','regime','draw','setting'],columns='policy',values='f1');p['bootstrap_gain']=p.bootstrap_f1-p.exact_f1
q=p.groupby('dataset').bootstrap_gain.agg(['mean','median','min','max']);q.to_csv(R/'summary_bootstrap.csv')
with (R/'FULL_REPORT.md').open('a') as out:out.write('\n## Generic bootstrap sensitivity\n\nThe eleven-resample median threshold is a generic diagnostic, not a named-method implementation. Paired F1 changes versus exact empirical F1 selection follow. Near-zero average gains do not establish equivalence; individual changes can be large.\n\n'+md(q.round(4))+'\n')
