from pathlib import Path
import json,sys,platform
import numpy as np,pandas as pd,scipy,sklearn
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score,average_precision_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import threshold_core as tc
R=Path(__file__).resolve().parent

def md(d):
 d=d.reset_index();return '| '+' | '.join(map(str,d.columns))+' |\n| '+' | '.join(['---']*len(d.columns))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in d.itertuples(index=False,name=None))

if __name__=='__main__':
 d=pd.concat([pd.read_csv(p,float_precision='round_trip') for p in (R/'results').glob('*_results.csv')],ignore_index=True);fits=pd.concat([pd.read_csv(p) for p in (R/'results').glob('*_fits.csv')],ignore_index=True);support=pd.concat([pd.read_csv(p) for p in (R/'results').glob('*_support.csv')],ignore_index=True);audit=pd.read_csv(R/'dataset_audit.csv')
 assert len(d)==11682 and len(fits)==1062 and len(support)==531
 assert not d.duplicated(['id','seed','model','regime','policy']).any()
 m=tc.metrics(d.tp/(d.tp+d.fn),d.fp/(d.fp+d.tn),d.evaluation_prior)
 for k,v in m.items():assert np.allclose(d[k],v,atol=1e-12),k
 checks=0
 for (ds,seed,model,regime),g in d.groupby(['id','seed','model','regime']):
  z=np.load(R/f'results/{ds}_{seed}_{model}_{regime}_scores.npz');y=z['test_y'];p=z['test_score'];p0=np.sort(p[y==0]);p1=np.sort(p[y==1])
  for row in g.itertuples():
   assert len(p1)-np.searchsorted(p1,row.threshold,'left')==row.tp
   assert len(p0)-np.searchsorted(p0,row.threshold,'left')==row.fp
   checks+=1
  assert np.isclose(roc_auc_score(y,p),g.roc_auc.iloc[0]);assert np.isclose(average_precision_score(y,p),g.average_precision.iloc[0])
 for name,a in [('all_results',d),('all_fits',fits),('split_support',support)]:a.to_csv(R/f'{name}.csv',index=False)
 idx=['id','name','domain','family','positive_is_minority','model','regime'];metrics=['f1','f2','ba','mcc','precision','recall','fpr','cost10','roc_auc','average_precision'];task=d.groupby(idx+['policy'])[metrics].mean().reset_index();task.to_csv(R/'task_policy_means.csv',index=False)
 p=d.pivot(index=idx+['seed'],columns='policy',values='f1').reset_index();p['tuning_gain']=p.exact_f1-p.default;p['bootstrap_gain']=p.bootstrap_f1-p.exact_f1
 means=p.groupby(idx)[['default','exact_f1','tuning_gain','bootstrap_gain']].mean().reset_index();means.to_csv(R/'paired_tuning.csv',index=False)
 ds=means[means.regime.eq('plain')].groupby(['id','name','domain','family','positive_is_minority'])[['default','exact_f1','tuning_gain','bootstrap_gain']].mean().reset_index().merge(audit[['id','n','ir','feature_duplicate_rows']],on='id');ds.to_csv(R/'dataset_plain_tuning.csv',index=False)
 main=ds[ds.positive_is_minority];domain=main.groupby('domain').agg(tasks=('id','count'),default_f1=('default','mean'),tuned_f1=('exact_f1','mean'),gain=('tuning_gain','mean'),wins_over_002=('tuning_gain',lambda x:int((x>.02).sum())),losses_over_002=('tuning_gain',lambda x:int((x<-.02).sum())));domain.to_csv(R/'domain_summary.csv')
 family=main.groupby('family')[['default','exact_f1','tuning_gain']].mean();family.to_csv(R/'family_sensitivity.csv')
 b=d[d.policy.eq('exact_f1')].pivot(index=['id','name','domain','family','positive_is_minority','model','seed'],columns='regime',values='f1').reset_index();b['weighted_gain']=b.weighted-b.plain;b['ros_gain']=b.ros-b.plain;b=b.groupby(['id','name','domain','family','positive_is_minority','model'])[['plain','weighted','ros','weighted_gain','ros_gain']].mean().reset_index();b.to_csv(R/'paired_balancing.csv',index=False)
 objs=[]
 for metric,pols in [('f1',['default','exact_f1','prevalence','bootstrap_f1']),('f2',['default','exact_f2']),('ba',['default','exact_ba']),('cost10',['default','empirical_cost10','bayes_cost10'])]:
  for (regime,policy),val in task[task.positive_is_minority&task.policy.isin(pols)].groupby(['regime','policy'])[metric].mean().items():objs.append(dict(objective=metric,regime=regime,policy=policy,mean=val))
 pd.DataFrame(objs).to_csv(R/'objective_summary.csv',index=False)
 c=d[d.policy.eq('empirical_fpr05')].groupby(['id','name','model','regime']).agg(mean_test_fpr=('fpr','mean'),mean_recall=('recall','mean'),violation_fraction=('fpr',lambda x:float((x>.05+1e-12).mean())));c.to_csv(R/'constraint_summary.csv')
 vp=support[support.partition.eq('validation')].groupby('id')[['positive_rows','positive_feature_groups']].mean();a=main.merge(vp,on='id');assoc=[]
 for k in ['n','ir','positive_rows','positive_feature_groups']:assoc.append(dict(variable=k,rho=float(spearmanr(a[k],a.tuning_gain).statistic),tasks=len(a)))
 pd.DataFrame(assoc).to_csv(R/'descriptive_associations.csv',index=False)
 v=dict(tasks=int(d.id.nunique()),split_runs=len(list((R/'results').glob('*_done.json'))),base_fits=len(fits),verified_score_confusion_rows=checks,metric_recomputed_rows=len(d),roc_auc_ap_checks=len(fits),warning_fits=int(fits.warning.notna().sum()),error_files=[p.name for p in R.glob('error*')]);(R/'VERIFICATION.json').write_text(json.dumps(v,indent=2))
 (R/'environment.json').write_text(json.dumps(dict(python=sys.version,numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__),indent=2))
 fig,ax=plt.subplots(figsize=(10,5),constrained_layout=True);xx=np.arange(len(domain));ax.bar(xx-.18,domain.default_f1,.36,label='Default 0.5');ax.bar(xx+.18,domain.tuned_f1,.36,label='Validation F1 tuning');ax.set_xticks(xx,[x.replace(' Dectection(1)',' Detection').replace(' Data(1)','') for x in domain.index],rotation=15,ha='right');ax.set(ylim=(0,1),ylabel='Mean test F1',title='Plain training: equal-task means within supplied domains\nMinority-positive tasks; exploratory ready-data benchmark');ax.legend();fig.savefig(R/'domain_tuning.png',dpi=170);plt.close(fig)
 fig,axs=plt.subplots(1,3,figsize=(12,4),constrained_layout=True)
 for ax,k,label in zip(axs,['n','ir','positive_feature_groups'],['Dataset rows N','Imbalance ratio','Validation positive feature groups']):ax.scatter(a[k],a.tuning_gain,s=22,alpha=.65);ax.set(xscale='log',xlabel=label,ylabel='F1 tuning gain over0.5');ax.axhline(0,color='black',lw=.8)
 fig.suptitle('Between-task associations; not controlled causal effects');fig.savefig(R/'size_ir_associations.png',dpi=170);plt.close(fig)
 mb=b[b.positive_is_minority];wins=[int((mb[k]>.02).sum()) for k in ['weighted_gain','ros_gain']];losses=[int((mb[k]<-.02).sum()) for k in ['weighted_gain','ros_gain']]
 report=f'''# Final five-category benchmark: results

Completed59 tasks,177 task–seed runs,1062 base fits,11682 policy evaluations. All reported results are retained rerun outputs after workspace maintenance interrupted an initial run. Evaluations and seeds are not independent datasets. No task removed for performance.

## Collection and endpoint interpretation
{md(audit.groupby('domain').agg(tasks=('id','count'),min_rows=('n','min'),max_rows=('n','max')))}

Encoded1 stays positive. d018/d056 are majority-positive and remain in full tables, but the primary minority-positive summary uses57 tasks. d033 predicts police-report availability, not fraud. Supplied category names are not verified domain ontologies.59 files are not59 confirmed independent original sources; five provisional related families are documented in PROTOCOL.md. Ready data may have altered imbalance or global preprocessing; no claim of natural prevalence or pristine raw-data validation.

## Plain training: default versus F1 tuning
Averages combine three seeds within each task/model, then the two learners per task. Every task is weighted equally within domain. F1 objective is uniform here; cost/F2/BA have separate intended-objective summaries.

{md(domain.round(4))}

Across57 minority-positive tasks, mean default F1={main.default.mean():.4f}; tuned F1={main.exact_f1.mean():.4f}; gain={main.tuning_gain.mean():.4f}. Family-weighted sensitivity: default={family.default.mean():.4f}, tuned={family.exact_f1.mean():.4f}. These are descriptive aggregates of these tasks, not prospective performance claims.

## Balancing and objective differences
Among {len(mb)} minority-positive task/model cells (three seeds averaged), weighted+tuned improves over plain+tuned by >.02 in {wins[0]}, worsens by >.02 in {losses[0]}; ROS+tuned improves in {wins[1]}, worsens in {losses[1]}. Cells are not independent studies. Full paired changes are in paired_balancing.csv.

objective_summary.csv compares rules on their intended objectives. FN10/FP1 is hypothetical. Bayes rules applied to uncalibrated scores depend on posterior/effective-prior assumptions, not guaranteed calibration. Empirical FPR<=.05 on validation can violate that bound on test; see constraint_summary.csv. Bootstrap median uses11 stratified resamples; no named-method reproduction claim.

## Sample size and imbalance
{md(pd.DataFrame(assoc).set_index('variable').round(4))}

Spearman associations are descriptive and confounded by task/domain/feature construction/separability. They do not establish causal IR cutoffs or sufficient validation counts. Positive rows and distinct feature groups are both reported because duplicated rows are not independent observations; conflicting-label groups can contribute to both class-group counts. Read alongside controlled synthetic and focused real-data experiments.

## Data and verification limits
Exact-feature groups are disjoint across partitions, with chronological treatment for d030. This cannot recover patient/session IDs or detect prior SMOTE near-duplicates. Newly fitted training-only preprocessing cannot undo unknown original global preprocessing. Explicit alternate label columns/IDs/outcome summaries were excluded before fitting (datasets.json); remaining derived-endpoint and temporal availability questions limit substantive domain claims. No feature was removed based on test performance.

Verified {checks} confusion-count rows directly from saved scores and recomputed their metrics; ROC-AUC/AP verified for1062 score models. Warning fits={v['warning_fits']}; error files={v['error_files']}. Split disjointness was asserted during fitting; support counts and indices are stored. Full model warnings are in all_fits.csv. The exploratory ready-data benchmark is complete, but it is not a certificate of source-data validity.

## Reproduction and evidence use
See PROTOCOL.md. Five input archives remain external; datasets.json and archive_manifest.json record targets, source notes and checksums. Code, saved scores, indices, model metadata and all tables are bundled. This broad layer complements rather than repeats the earlier N/IR/calibration/validation-size experiments. Review questions about streaming/fairness/instance costs/certificates still require literature synthesis.
'''
 (R/'FULL_REPORT.md').write_text(report)
 bn=f'''# ৫৯টি task-এর ফল: সহজ ব্যাখ্যা

আপনার দেওয়া পাঁচটি category-র সব৫৯টি CSV task নিয়ে নির্ধারিত experiment সম্পূর্ণ হয়েছে। তিনটি split seed, LR/RF, plain/weighted/oversampling মিলিয়ে১০৬২টি base model fit এবং১১,৬৮২টি threshold-policy evaluation হয়েছে। Evaluation মানে স্বাধীন experiment নয়। আগের অসমাপ্ত run-এর হারানো ফল এই সংখ্যায় নেই।

## প্রধান ফল

Encoded positive minority এমন৫৭টি task-এ plain training-এর পরে default0.5-এর গড় F1={main.default.mean():.4f}; validation-এ F1 অনুযায়ী threshold tune করলে={main.exact_f1.mean():.4f}। পার্থক্য={main.tuning_gain.mean():.4f} F1 units; এটি relative percentage improvement নয়। প্রতিটি task-এর তিনটি seed এবং দুই learner-এর ফল গড় করে task-গুলিকে সমান ওজন দেওয়া হয়েছে।

{md(domain.round(4))}

একই F1 objective-এ plain+tuning-এর সঙ্গে তুলনায়১১৪টি task/model condition-এর মধ্যে weighting+tuning >0.02 বেশি হয়েছে{wins[0]}টিতে, >0.02 খারাপ হয়েছে{losses[0]}টিতে। Oversampling+tuning-এর ক্ষেত্রে সংখ্যাগুলি{wins[1]} এবং{losses[1]}। তাই balancing সবসময় প্রয়োজন বা সবসময় অপ্রয়োজনীয়—কোনোটিই বলা যাবে না।

## কীভাবে সতর্কভাবে ব্যাখ্যা করব

এই তুলনা supplied ready data-র ফল। আগে কোন preprocessing/resampling হয়েছিল তা সব file-এর ক্ষেত্রে জানা নেই। নতুন imputation/scaling শুধু training-এ করেছি; oversampling-ও শুধু training-এ। Exact feature duplicates একই partition-এ রেখেছি, কিন্তু পুরোনো SMOTE বা patient/session dependence সম্পূর্ণ শনাক্ত করতে পারিনি।

সব৫৯টি task রাখা হয়েছে। দুটি task-এ encoded1 majority, তাই তাদের label উল্টে না দিয়ে main minority-positive summary থেকে আলাদা দেখিয়েছি। Insurance Fraud Detection folder-এর target police-report availability—এটি fraud detection ফল হিসেবে লিখব না। কিছু file একই উৎসের version হতে পারে; তাই family-weighted sensitivity-ও দেওয়া আছে।

N/IR/validation support-এর সঙ্গে ফলের সম্পর্ক দেখা হয়েছে, কিন্তু ভিন্ন dataset-এর correlation থেকে universal threshold বা causal effect বলা যাবে না। Synthetic experiment সেই ব্যাখ্যার জন্য প্রয়োজনীয়।

## যাচাই ও পরের ধাপ

সব১১,৬৮২টি evaluation-এর confusion count saved test score থেকে মিলেছে; metrics ও ROC-AUC/AP-ও যাচাই হয়েছে। Fitting warning পাওয়া গেছে{v['warning_fits']}টি fit-এ; বিস্তারিত all_fits.csv।

এখন dataset বাড়ানোর বদলে এই broad ফল, আগের focused real ফল এবং synthetic ফল research-question-to-evidence table-এ বসাব। FULL_REPORT.md-এ বিস্তারিত ব্যাখ্যা, dataset_audit.csv-তে feature exclusions, আর task_policy_means.csv/paired_balancing.csv-তে individual task/model ফল আছে। Code ও checkpointsসহ পুরো package দেওয়া হয়েছে।
'''
 (R/'Final_59_Tasks_Bangla.md').write_text(bn)
 print(json.dumps(v,indent=2));print(domain.to_string());print('mean',main[['default','exact_f1','tuning_gain']].mean().to_dict());print('balancing',wins,losses)
