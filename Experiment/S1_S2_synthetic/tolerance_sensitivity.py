"""Post-hoc descriptive sensitivity analysis of saved outcomes; no new fitting."""
from pathlib import Path
import json, hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

P=Path(__file__).resolve().parent
DIMS=['geometry','separation','ir','n_train','model','regime']
def md(df):
 def f(x):return f'{x:.4f}' if isinstance(x,(float,np.floating)) else str(x)
 return '\n'.join(['| '+' | '.join(df.columns)+' |','| '+' | '.join(['---']*len(df.columns))+' |']+['| '+' | '.join(map(f,row))+' |' for row in df.itertuples(index=False,name=None)])

data=pd.read_csv(P/'all_evaluations.csv')
r=data[data.noise_positive_fraction.eq(0)&data.policy.eq('exact_f1')].copy()
assert len(r)==36000
assert r.groupby(DIMS+['val_positive']).size().eq(50).all()
assert np.allclose(r.reference_test_f1-r.f1,r.reference_loss)
details=[];ranges=[];byfit=[]
for eps in [.01,.02,.05]:
 r['success']=(r.reference_loss<=eps+1e-12).astype(int)
 pf=r.groupby(DIMS+['val_positive','seed'],as_index=False).agg(success_fraction=('success','mean'),mean_f1=('f1','mean'),reference_f1=('reference_test_f1','first'))
 pf['loss_tolerance']=eps;byfit.append(pf)
 cells=pf.groupby(DIMS+['val_positive'],as_index=False).agg(success_fraction=('success_fraction','mean'),minimum_fit_success=('success_fraction','min'),mean_f1=('mean_f1','mean'),reference_f1=('reference_f1','mean'))
 for required in [.8,.9,.95]:
  c=cells.copy();c['loss_tolerance']=eps;c['required_fraction']=required;c['passes']=c.success_fraction>=required-1e-12;details.append(c)
  for key,g in c.groupby(DIMS):
   g=g.sort_values('val_positive');first=None
   for i in range(len(g)):
    if g.iloc[i:].passes.all():first=int(g.iloc[i].val_positive);break
   ranges.append(dict(zip(DIMS,key))|dict(loss_tolerance=eps,required_fraction=required,first_passing_count=first,reference_f1=float(g.reference_f1.iloc[0]),mean_f1_at_100=float(g[g.val_positive.eq(100)].mean_f1.iloc[0]),pass_through_100=first is not None))
cells=pd.concat(details,ignore_index=True);ran=pd.DataFrame(ranges);pf=pd.concat(byfit,ignore_index=True)
cells.to_csv(P/'tolerance_cells.csv',index=False);ran.to_csv(P/'tolerance_ranges.csv',index=False);pf.to_csv(P/'tolerance_per_fit.csv',index=False)
summary=[]
for (eps,req),g in ran.groupby(['loss_tolerance','required_fraction']):
 summary.append(dict(loss_tolerance=eps,required_success_percent=int(round(req*100)),cases=len(g),first_5=int(g.first_passing_count.eq(5).sum()),first_10=int(g.first_passing_count.eq(10).sum()),first_20=int(g.first_passing_count.eq(20).sum()),first_50=int(g.first_passing_count.eq(50).sum()),first_100=int(g.first_passing_count.eq(100).sum()),no_range=int(g.first_passing_count.isna().sum()),passed=int(g.pass_through_100.sum())))
summ=pd.DataFrame(summary);summ.to_csv(P/'tolerance_overview.csv',index=False)
quality=ran.assign(reference_context=np.where(ran.reference_f1.ge(.5),'reference_F1_at_least_0.5','reference_F1_below_0.5')).groupby(['reference_context','loss_tolerance','required_fraction'],as_index=False).agg(cases=('pass_through_100','size'),passed=('pass_through_100','sum'))
quality.to_csv(P/'tolerance_quality_context.csv',index=False)
# Verify exact recovery of original prespecified result, without changing it.
original=pd.read_csv(P/'validation_ranges.csv');base=ran[ran.loss_tolerance.eq(.02)&ran.required_fraction.eq(.9)].merge(original,on=DIMS,validate='one_to_one')
assert np.array_equal(base.first_passing_count.fillna(-1).to_numpy(),base.first_stably_passing_tested_count.fillna(-1).to_numpy())
assert len(base)==144
for _,g in cells.groupby(DIMS+['val_positive','required_fraction']):assert np.all(np.diff(g.sort_values('loss_tolerance').passes.astype(int))>=0)
for _,g in cells.groupby(DIMS+['val_positive','loss_tolerance']):assert np.all(np.diff(g.sort_values('required_fraction').passes.astype(int))<=0)
matrix=summ.pivot(index='required_success_percent',columns='loss_tolerance',values='passed')
fig,ax=plt.subplots(figsize=(7,4.7));im=ax.imshow(matrix.to_numpy(),vmin=0,vmax=144,cmap='Blues')
ax.set_xticks(range(3),['0.01','0.02','0.05']);ax.set_yticks(range(3),['80%','90%','95%']);ax.set_xlabel('Allowed test-F1 loss relative to finite reference');ax.set_ylabel('Required observed success fraction')
for i in range(3):
 for j in range(3):
  v=int(matrix.iloc[i,j]);ax.text(j,i,f'{v} / 144',ha='center',va='center',color='white' if v>85 else 'black',fontsize=13)
ax.set_title('Cells with a passing tested range through 100 positives\nDescriptive criterion sensitivity; not a confidence guarantee',fontsize=11)
fig.colorbar(im,ax=ax,label='Passing cells');fig.tight_layout();fig.savefig(P/'tolerance_sensitivity.png',dpi=180);plt.close(fig)
verification=dict(source_sha256=hashlib.sha256((P/'all_evaluations.csv').read_bytes()).hexdigest(),selected_rows=len(r),cells=144,settings=9,new_model_fits=0,baseline_002_90_recovered=True,criterion_monotonicity='passed',analysis_status='post-hoc sensitivity; original protocol unchanged')
(P/'tolerance_verification.json').write_text(json.dumps(verification,indent=2))
text=['# Tolerance sensitivity analysis — 31 October 2026','','Completed using saved clean-validation exact-F1 results only. No new models or synthetic data were generated. This is explicitly a post-hoc sensitivity analysis; the original prespecified 0.02/90% screen remains unchanged.','','## Definition','','For the same fitted model, loss = test F1 of a threshold selected on an independent large reference sample minus test F1 of the small-validation-selected threshold. Negative loss (small validation outperforms the finite reference on test) counts as success. Loss tolerances: 0.01,0.02,0.05. Required observed success fractions: 80%,90%,95%. Each cell contains five fitted models and ten validation draws per model. These 50 rows share five models; they are clustered, not 50 independent training experiments. At 95%, at least 48/50 rows must pass.','','A tested count passes the stable-range screen only if it and all larger tested counts also meet the criterion. Counts tested are 5,10,20,50,100. No interpolation, no extrapolation beyond 100. A 100-only pass does not establish behavior above 100.','','## All 144 cells','','A cell is one geometry/separation/IR/training-size/model/training-regime combination. First_50 means 50 and 100 pass, while no smaller tested count starts a fully passing sequence. These counts are descriptive grid summaries, not population prevalence estimates.','',md(summ),'','## Absolute-quality context','','The reference-F1=0.5 split below is an illustrative post-hoc context, not a universal quality standard or an exclusion rule. All 144 cells remain in the study. A weak model can be stably close to a weak reference.','',md(quality),'','## Interpretation','','The number of apparently sufficient validation positives depends on the accepted performance loss and repeat-success requirement. Therefore do not promote 50–100 to a universal sufficient range. Report the full sensitivity table and conditional cell results. More data generally improved the average reference-loss curves in the original experiment; this sensitivity analysis evaluates how a chosen pass/fail definition changes conclusions, not a new learning algorithm.','','The independent reference and test samples remain finite (5000 observations per class each). This analysis does not remove Monte Carlo uncertainty in their thresholds or metrics. Numerical recommendations would require additional confirmation; the review can instead report conditional sensitivity illustrations.','','## Verification and outputs','','Original 0.02/90% range decisions reproduced exactly for all 144 cells. Success monotonically increases as the loss tolerance is relaxed and decreases as required success is tightened. No new fitting occurred. Files: tolerance_overview.csv, tolerance_ranges.csv, tolerance_cells.csv, tolerance_per_fit.csv, tolerance_quality_context.csv, tolerance_verification.json, tolerance_sensitivity.png.','']
(P/'TOLERANCE_SENSITIVITY.md').write_text('\n'.join(text))
print(summ.to_string(index=False));print(quality.to_string(index=False))
