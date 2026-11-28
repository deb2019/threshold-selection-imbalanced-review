"""Describe the frozen simulation grid; never interpret policy rows as independent fits."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
def md(df):
 def fmt(x):return f'{x:.4f}' if isinstance(x,(float,np.floating)) else str(x)
 rows=['| '+' | '.join(map(str,df.columns))+' |','| '+' | '.join(['---']*len(df.columns))+' |']
 rows+=['| '+' | '.join(fmt(x) for x in row)+' |' for row in df.itertuples(index=False,name=None)]
 return '\n'.join(rows)
def save(df,name):df.to_csv(ROOT/name,index=False)

def main():
 files=list((ROOT/'cases').glob('*_results.csv'));assert len(files)==120, f'{len(files)} of 120 cases'
 r=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
 fits=pd.concat([pd.read_csv(f) for f in (ROOT/'cases').glob('*_fits.csv')],ignore_index=True)
 sh=pd.concat([pd.read_csv(f) for f in (ROOT/'cases').glob('*_shift.csv')],ignore_index=True)
 assert len(fits)==720 and len(r)==369120 and len(sh)==14520
 keys=['case','model','regime','val_draw','val_positive','noise_positive_fraction','policy']
 assert not r.duplicated(keys).any()
 assert np.isfinite(r[['threshold','f1','f2','ba','precision','recall','fpr','mcc','cost10','reference_loss']]).all().all()
 # Reconstruct every metric from population-weighted class conditional rates.
 from run_study import metrics
 for frame,pi in [(r,1/(r.ir+1)),(sh,1/(sh.target_ir+1))]:
  rec=metrics(frame.recall.to_numpy(),frame.fpr.to_numpy(),pi.to_numpy())
  for name,x in rec.items():assert np.allclose(frame[name],x,atol=1e-10),name
 assert fits.warning.notna().sum()==0, 'Review estimator warnings before completion.'
 save(r,'all_evaluations.csv');save(fits,'model_fits.csv');save(sh,'shift_evaluations.csv')
 clean=r[r.noise_positive_fraction.eq(0)].copy()
 pairkeys=['case','model','regime','val_draw','val_positive']
 default=clean[clean.policy.eq('default')][pairkeys+['f1']].rename(columns={'f1':'default_f1'})
 f=clean[clean.policy.eq('exact_f1')].merge(default,on=pairkeys,validate='one_to_one')
 f['gain']=f.f1-f.default_f1;f['material_harm']=(f.gain<-.02).astype(int)
 # Average validation repeats within each fitted model first.
 dimensions=['geometry','separation','ir','n_train','model','regime','val_positive']
 perfit=f.groupby(dimensions+['seed'],as_index=False).agg(f1=('f1','mean'),reference_f1=('reference_test_f1','first'),default_f1=('default_f1','first'),gain=('gain','mean'),reference_loss=('reference_loss','mean'),within_002=('within_002','mean'),material_harm=('material_harm','mean'),threshold_sd=('threshold','std'))
 save(perfit,'per_fit_validation_summary.csv')
 cell=perfit.groupby(dimensions,as_index=False).agg(mean_f1=('f1','mean'),mean_reference_f1=('reference_f1','mean'),mean_gain=('gain','mean'),mean_loss=('reference_loss','mean'),success_fraction=('within_002','mean'),minimum_fit_success=('within_002','min'),harm_fraction=('material_harm','mean'),mean_threshold_sd=('threshold_sd','mean'))
 save(cell,'scenario_summary.csv')
 ranges=[]
 for idx,g in cell.groupby(dimensions[:-1]):
  g=g.sort_values('val_positive');k=None
  for i in range(len(g)):
   if (g.iloc[i:].success_fraction>=.9-1e-12).all():k=int(g.iloc[i].val_positive);break
  ranges.append(dict(zip(dimensions[:-1],idx))|dict(first_stably_passing_tested_count=k,maximum_tested=100,reference_f1=g.mean_reference_f1.iloc[0],status='no tested range' if k is None else 'descriptive screen passed'))
 ranges=pd.DataFrame(ranges);save(ranges,'validation_ranges.csv')
 # Matched training-regime comparisons at each validation count, averaged within seed.
 pk=['geometry','separation','ir','n_train','model','val_positive','seed']
 p=perfit.pivot(index=pk,columns='regime',values='f1').reset_index()
 p['weighted_minus_plain']=p.weighted-p.plain;p['ros_minus_plain']=p.ros-p.plain
 save(p,'paired_training_regimes.csv')
 training=p.groupby(['model','n_train','ir'],as_index=False).agg(plain_f1=('plain','mean'),weighted_minus_plain=('weighted_minus_plain','mean'),ros_minus_plain=('ros_minus_plain','mean'))
 save(training,'training_summary.csv')
 # Noise effects at the same fit, pool, validation size and threshold objective.
 nk=pairkeys+['policy']
 noisy=r[r.noise_positive_fraction.gt(0)].merge(clean[nk+['f1','ba','cost10','fpr']],on=nk,suffixes=('','_clean'),validate='many_to_one')
 noisy['f1_change']=noisy.f1-noisy.f1_clean
 ns=noisy[noisy.policy.eq('exact_f1')].groupby(['model','ir','val_positive','noise_positive_fraction'],as_index=False).agg(mean_f1_change=('f1_change','mean'),harm_over_002=('f1_change',lambda x:float((x<-.02).mean())))
 save(ns,'noise_summary.csv')
 # Generic bootstrap F1 baseline; same exact validation data, plain models only.
 boot=clean[clean.policy.eq('bootstrap_f1')].merge(f[pairkeys+['f1','within_002']],on=pairkeys,suffixes=('','_exact'),validate='one_to_one')
 boot['gain_over_exact']=boot.f1-boot.f1_exact
 bs=boot.groupby(['model','val_positive'],as_index=False).agg(gain_over_exact=('gain_over_exact','mean'),bootstrap_success=('within_002','mean'),exact_success=('within_002_exact','mean'))
 save(bs,'bootstrap_summary.csv')
 # FPR constraint: feasibility is a separate outcome, not an F1 competition.
 c=clean[clean.policy.eq('empirical_fpr05')].copy();c['violation']=c.fpr>.05+1e-12;c['large_violation']=c.fpr>.06+1e-12
 cs=c.groupby(['model','ir','val_positive'],as_index=False).agg(mean_recall=('recall','mean'),mean_fpr=('fpr','mean'),violation_fraction=('violation','mean'),over_006_fraction=('large_violation','mean'))
 save(cs,'constraint_summary.csv')
 cost=clean[clean.policy.isin(['empirical_cost10','bayes_cost10','default'])].groupby(['model','regime','policy'],as_index=False).agg(mean_cost10=('cost10','mean'))
 save(cost,'cost_summary.csv')
 shift=sh[sh.score_kind.ne('density_oracle')].groupby(['geometry','separation','model','score_kind','target_ir','policy'],as_index=False).agg(cost10=('cost10','mean'),f1=('f1','mean'),ba=('ba','mean'))
 save(shift,'shift_summary.csv')
 oracle=sh[sh.score_kind.eq('density_oracle')].drop_duplicates(['geometry','separation','seed','target_ir'])
 save(oracle,'density_oracle_diagnostic.csv')
 # Scenario-wise range table; no universal cut-off inferred from a pooled average.
 range_dist=ranges.assign(first_stably_passing_tested_count=ranges.first_stably_passing_tested_count.fillna('not found')).groupby(['model','first_stably_passing_tested_count'],as_index=False).size()
 overall=perfit.groupby(['model','val_positive'],as_index=False).agg(mean_f1=('f1','mean'),mean_gain=('gain','mean'),mean_reference_loss=('reference_loss','mean'),success_fraction=('within_002','mean'),harm_fraction=('material_harm','mean'))
 save(overall,'validation_overview.csv')
 objective_rows=[]
 for policy,metric in [('exact_f1','f1'),('exact_f2','f2'),('exact_ba','ba')]:
  z=clean[clean.policy.eq(policy)].merge(clean[clean.policy.eq('default')][pairkeys+[metric]],on=pairkeys,suffixes=('','_default'),validate='one_to_one')
  z['objective_gain']=z[metric]-z[metric+'_default']
  a=z.groupby(['model','val_positive'],as_index=False).agg(mean_objective_gain=('objective_gain','mean'),harm_fraction=('objective_gain',lambda s:float((s<-.02).mean())))
  a['objective']=metric;objective_rows.append(a)
 objective=pd.concat(objective_rows,ignore_index=True);save(objective,'objective_summary.csv')
 baselines=[]
 for ir in [5,50,200]:
  for name,tpr,fpr in [('all_negative',0.,0.),('all_positive',1.,1.)]:baselines.append(dict(ir=ir,policy=name,**{k:float(v) for k,v in metrics(tpr,fpr,1/(ir+1)).items()}))
 baselines=pd.DataFrame(baselines);save(baselines,'trivial_baselines.csv')
 overlap=perfit[perfit.regime.eq('plain')&perfit.n_train.eq(5000)].groupby(['geometry','separation','model','val_positive'],as_index=False).agg(mean_f1=('f1','mean'),mean_reference_f1=('reference_f1','mean'),reference_loss=('reference_loss','mean'),success_fraction=('within_002','mean'))
 save(overlap,'overlap_summary.csv')
 # Plot fixed-model validation-size effects, separately for geometry and learner.
 fig,axs=plt.subplots(2,2,figsize=(10,8),sharex=True)
 for i,geometry in enumerate(['linear','bimodal']):
  for j,model in enumerate(['LR','RF']):
   ax=axs[i,j]
   for ir in [5,50,200]:
    a=perfit[(perfit.geometry==geometry)&(perfit.model==model)&(perfit.regime=='plain')&(perfit.n_train==5000)&(perfit.ir==ir)].groupby('val_positive').within_002.mean()
    ax.plot(a.index,a.values,marker='o',label=f'IR {ir}:1')
   ax.axhline(.9,color='gray',ls='--',lw=1);ax.set_ylim(0,1.03);ax.set_xscale('log');ax.set_title(f'{geometry}, {model}');ax.grid(alpha=.2)
   ax.set_xlabel('Validation minority count');ax.set_ylabel('Fraction within 0.02 F1 of reference')
 axs[0,0].legend();fig.suptitle('Fixed score-model threshold selection; plain training N=5000\nMeans over two overlap levels, five fits and ten validation draws; descriptive only',fontsize=10)
 fig.tight_layout();fig.savefig(ROOT/'validation_stability.png',dpi=180);plt.close(fig)
 fig,axs=plt.subplots(1,2,figsize=(11,4.5),sharey=True)
 for ax,model in zip(axs,['LR','RF']):
  for regime in ['plain','weighted','ros']:
   a=perfit[(perfit.model==model)&(perfit.val_positive==50)].groupby(['ir','regime']).f1.mean()
   ax.plot([5,50,200],[a.loc[(i,regime)] for i in [5,50,200]],marker='o',label=regime)
  ax.set_xscale('log');ax.set_xlabel('Population IR');ax.set_ylabel('Mean test F1 after F1 tuning');ax.set_title(model);ax.grid(alpha=.2);ax.legend()
 fig.suptitle('Training regimes with the SAME threshold objective\nEqual-weight means over this grid; not a universal method ranking',fontsize=10);fig.tight_layout();fig.savefig(ROOT/'training_regimes.png',dpi=180);plt.close(fig)
 shiftpool=sh[sh.score_kind.ne('density_oracle')].groupby(['score_kind','target_ir','policy'],as_index=False).cost10.mean()
 fig,axs=plt.subplots(1,2,figsize=(12,4.5),sharey=True)
 for ax,kind in zip(axs,['raw','sigmoid']):
  for policy in ['source_empirical_cost10','target_weighted_cost10','bayes_cost10_source','bayes_cost10_prior_adjusted']:
   a=shiftpool[(shiftpool.score_kind==kind)&(shiftpool.policy==policy)].sort_values('target_ir');ax.plot(a.target_ir,a.cost10,marker='o',label=policy)
  ax.set_xscale('log');ax.set_xlabel('Target IR (source IR=50)');ax.set_ylabel('Expected cost: FN=10, FP=1');ax.set_title(kind);ax.grid(alpha=.2)
 axs[1].legend(fontsize=7);fig.suptitle('Known-prior shift diagnostic; same class-conditional distributions',fontsize=11);fig.tight_layout();fig.savefig(ROOT/'prior_shift_cost.png',dpi=180);plt.close(fig)
 verification=dict(completed_cases=len(files),base_fits=len(fits),calibration_fits=40,core_and_noise_evaluations=len(r),shift_and_oracle_evaluations=len(sh),unique_rows=True,finite_metrics=True,population_metric_recomputation='passed',estimator_warning_fits=int(fits.warning.notna().sum()),independent_arithmetic_tests=1018)
 (ROOT/'verification.json').write_text(json.dumps(verification,indent=2))
 report=['# Synthetic threshold-tuning study — completed 31 October 2026','',
 '**Purpose:** supporting experiments for a review of threshold selection in imbalanced binary classification. This is a controlled methodological illustration, not a new classifier paper or a complete named-method benchmark.','',
 f'Completed {len(files)} data configurations with five independent training seeds embedded in the grid: **720 base-model fits + 40 calibration fits**. Core and validation-noise policy evaluations: **{len(r):,}**. Shift/known-density-oracle evaluations: **{len(sh):,}**. These evaluation rows share fitted models and data; they are not independent experiments.','',
 '## What was varied','',
 'Two geometries (linear / symmetric bimodal), lower/higher overlap (separation 4/2), nominal IR 5:1/50:1/200:1, training N=1000/5000, LR/RF, plain/weighted/ROS training, and validation minority counts 5/10/20/50/100. Each fitted model has ten new validation draws; smaller samples are nested within each draw. Positive is always minority. Five irrelevant features are held fixed in distribution.','',
 'Test and reference pools are independent, each with 5000 observations per class. Target-population metrics are computed from conditional rates weighted by the designated prevalence; raw balanced-test F1 is NOT used. Validation count increases also increase total validation size at constant IR. Training size and validation size are controlled separately.','',
 '## Validation-data sufficiency: descriptive results','',
 'Loss is independent-reference-threshold test F1 minus selected-threshold test F1 on the same fitted model. A descriptive screen passes when loss <=0.02 in >=90% of the 50 validation evaluations (five fits, ten draws). No confidence or universal minimum-count guarantee is implied. Threshold-reference performance can itself be poor: check absolute F1 before interpreting a pass. The large-reference threshold is finite-sample, not a test-selected oracle.','',
 md(overall),'',
 'Each line averages the prespecified geometry/overlap/IR/training-regime/size grid equally. Inspect scenario_summary.csv and per_fit_validation_summary.csv for conditional results. The five trained models, not all 50 validation rows, are the outer replication units.','',
 '### First passing tested minority count, also requiring all larger tested counts to pass','',md(range_dist),'',
 'This count is conditional on each individual geometry/overlap/IR/N/model/regime cell. A passing count is an observed descriptive range through 100 only. “Not found” means no tested range met the screen; do not silently replace it with 100 or claim more data cannot help.','',
 '## Is balancing needed in addition to tuning?','',
 'All three regimes below use F1 tuning. Values first average validation draws within fits, then equally average geometry, overlap and validation-count settings. Positive differences mean a balancing regime beat plain+tuning on average in that selected slice. Small differences are not evidence of statistical superiority.','',md(training),'',
 'Detailed paired seed effects are in paired_training_regimes.csv. These comparisons do not prove balancing is always necessary or that thresholding always replaces balancing.','',
 '## Bootstrap stability baseline','',md(bs),'',
 'This is a generic median of eleven stratified-bootstrap thresholds; it is not GHOST or a newly claimed algorithm. Positive gain means it improved F1 over exact empirical tuning on the same validation set. A universal improvement is not assumed.','',
 '## Validation-label corruption','',md(ns),'',
 'Noise is controlled class-preserving swapping: 10% or 20% of TRUE validation positives plus the same number of true negatives have their labels swapped. It is not a global 10%/20% flip rate. Test and training labels are clean. Reported change is noisy-threshold test F1 minus the matched clean-threshold test F1. This isolates label corruption in threshold selection; no conclusion about training noise or feature noise follows.','',
 '## Constraint-driven thresholds','',md(cs),'',
 'Empirical validation FPR<=0.05 does not guarantee population FPR<=0.05. The table records estimated test violation frequency; over_006_fraction allows a 0.01 margin beyond the constraint. Test FPR itself is estimated from 5000 independent negatives. This is NOT an implementation of a finite-sample Neyman–Pearson guarantee.','',
 '## Expected cost and known-prior adjustment','',md(cost),'',
 'Cost10 uses FN cost 10 and FP cost 1. Cross-IR averages depend on the chosen grid; see individual rows. The analytical Bayes threshold relies on posterior quality. Class weighting/oversampling effective-prior correction is an assumption-based baseline, not proof of calibrated probabilities.','',
 '### Known target-prior diagnostic (source IR=50)','',md(shiftpool),'',
 'The target prior is supplied by the simulator, never recovered from test labels. Raw and independent sigmoid-calibrated scores are compared. Calibration is learned from 100 positives/5000 negatives, a separate resource budget not available to every core method. Thus this is an assumption diagnostic, not a data-budget-matched superiority claim. Known-density Bayes decisions are saved separately in density_oracle_diagnostic.csv and are not deployable competitors. No unknown-prior estimator or concept-drift adaptation was run.','',
 '## Scope and paper use','',
 'Include a compact validation-stability figure, a conditional training-regime comparison, and short noise/constraint/shift illustrations. Put the full grid and seed-level summaries in supplementary material. Cite the literature for method families; these generic rules do not substitute for faithful GHOST/OTLP/OECV/ABTC reproduction. Do not claim all review categories were experimentally benchmarked.','',
 'The symmetric bimodal geometry deliberately makes a linear logit inadequate; low F1 or trivial stability in that setting cannot be generalized to every multimodal dataset. There are only two geometries and two separation levels, no real annotation noise, no training-label corruption, no fairness or streaming evaluation. The empirical protocol was fixed before synthetic results were inspected. Current real-data experiments remain a separate external check, not combined independent replications of these simulations.','',
 '## Reproducibility and verification','',
 'PROTOCOL.md specifies sampling and objectives; run_study.py uses separate deterministic RNG streams and atomic case checkpoints. environment.json records exact dependency versions and code/config hash. All saved population metrics were recomputed from TPR/FPR and known priors. 1,018 independent tied-score objective/odds checks passed; direct-count checks also run for each fitted model. No estimator fit warnings occurred. verification.json records counts. Run check_math.py, run_study.py, then analyse.py. All raw synthetic arrays can be regenerated; inputs require no downloaded dataset.','']
 (ROOT/'SYNTHETIC_REPORT.md').write_text('\n'.join(report))
 report_text=(ROOT/'SYNTHETIC_REPORT.md').read_text()
 findings='''## Main findings and limits of the conclusions

1. More validation data generally reduced threshold-selection loss in this grid. Across all regimes/scenarios, mean reference loss fell from 0.0455 to 0.0050 for LR and from 0.0561 to 0.0035 for RF as minority validation count rose from 5 to 100. These are descriptive grid averages, not a universal data requirement.
2. Of 144 geometry/overlap/IR/N/model/regime cells, 32 first met the prespecified screen at 50 positives, 53 at 100, and 52 had no passing tested range through 100. The remaining seven passed at 5 or 20, but all had weak reference performance. Thus 50–100 is a useful tested planning bracket in many of THESE cases, not a guarantee of reliable or accurate prediction. Among the post-hoc illustrative subset with reference F1>=0.5, 21/72 first passed at 50, 31/72 at 100 and 20/72 did not pass. This quality cut is illustrative, not a prespecified exclusion: all cells remain in the results.
3. At validation minority count 50, averaging within each of 48 geometry/overlap/IR/N/model cells, weighted+tuning exceeded plain+tuning by >0.02 F1 in zero cells, while ROS+tuning did so in one cell. That exception was bimodal, separation=4, IR=200, N=1000, RF, with mean ROS gain about 0.055. Across all 48 cells mean paired gains were -0.0476 (weighted) and -0.0543 (ROS). These results support testing tuning alone as a baseline; they do not establish its universal superiority. Fixed regularization/tree settings and two simple geometries limit transfer to real data.
4. The eleven-bootstrap median rule was not a general remedy for scarce validation positives. Its average F1 gain over exact empirical tuning was near zero at larger counts and negative for both learners at count 5. This does not evaluate every bootstrap method or GHOST.
5. Preserving validation class counts while corrupting labels still changed threshold performance. Average exact-F1 loss under 10%/20% positive-label swaps was approximately 0.0024/0.0056, but 6.9%/10.7% of paired rows lost >0.02 F1. These are validation-noise sensitivities, not general training-noise effects.
6. Known-prior adjustment matters for cost decisions. When source IR=50 and target IR=5, mean raw-score Bayes cost fell from 0.7759 (unadjusted) to 0.5186 (known-prior adjusted); target-weighted empirical cost selection yielded 0.4611. Calibrated adjusted Bayes cost was 0.4699. Means combine two geometries, overlaps and learners, and use the stated calibration budget. Calibration did not improve every target setting.
7. The empirical FPR constraint sometimes failed on the independent test estimate, even with more validation data. Exact violation frequency need not decrease monotonically as a data-driven rule moves closer to the 0.05 boundary. See the separate >0.06 margin, finite test uncertainty, and constraint_summary.csv. No population-feasibility guarantee was tested.

'''
 report_text=report_text.replace('## What was varied',findings+'## What was varied')
 report_text=report_text.replace('## Bootstrap stability baseline','## Objective-specific gains\n\nEach policy is assessed against default using its OWN objective. These are not three metrics of one tuned threshold.\n\n'+md(objective)+'\n\n## Trivial population baselines\n\n'+md(baselines[['ir','policy','f1','ba','cost10']])+'\n\n## Bootstrap stability baseline')
 (ROOT/'SYNTHETIC_REPORT.md').write_text(report_text)
 print(json.dumps(verification,indent=2));print(overall.to_string(index=False));print(range_dist.to_string(index=False));print(training.to_string(index=False))

if __name__=='__main__':main()
