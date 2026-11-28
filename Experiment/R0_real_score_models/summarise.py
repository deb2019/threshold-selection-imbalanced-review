"""Create a compact pilot report; do not interpret seeds as independent studies."""
from pathlib import Path
import pandas as pd
root=Path(__file__).parent
r=pd.concat([pd.read_csv(p) for p in (root/'results').glob('*_results.csv')],ignore_index=True)
plain=r[r.regime.eq('plain')]
keys=['dataset','model','seed']
b=plain[plain.policy.eq('default')].set_index(keys)
t=plain[plain.policy.eq('tuned_f1')].set_index(keys)
delta=(t.f1-b.f1).groupby(['dataset','model']).agg(['mean','min','max'])
text=['# Pilot execution report','',
'Completed: 3 datasets, 3 predefined seeds, 2 learners, 3 training regimes = 54 model fits and 180 threshold-policy evaluations. All use original-source files supplied by the user. Remaining 9 tasks have loaders and inventory/split checks, but have NOT been model-evaluated in this delivered batch.','',
'Training, threshold validation and testing are separated. Threshold objective checks independently compare the vectorised search with brute force, including score ties. All 12 tasks were checked for two classes in each seed-42 partition; Shill auction groups were disjoint. This does not establish absence of all upstream or subject/session dependence.','',
'## Plain training: F1-tuned versus default threshold','',
'Each value below is a paired test-F1 difference, averaged across 3 seeds. Minimum/maximum are observed seed results, not confidence intervals. These results are exploratory and do not establish an imbalance-ratio trend.','',
'| Dataset | Learner | Mean ΔF1 | Minimum | Maximum |','|---|---|---:|---:|---:|']
for (ds,model),row in delta.iterrows():
 text.append(f'| {ds} | {model} | {row["mean"]:+.4f} | {row["min"]:+.4f} | {row["max"]:+.4f} |')
text+=['','## Validation minority counts','',
'| Dataset | Counts across seeds |','|---|---|']
for ds,d in r.groupby('dataset'):
 a=d.drop_duplicates('seed'); text.append(f'| {ds} | '+', '.join(str(int(min(v.validation_0,v.validation_1))) for v in a.itertuples())+' |')
text+=['','With very few minority validation examples, test improvements can vary substantially. Report threshold stability and performance stability together; avoid choosing a favourite seed or dropping a dataset because gains are negative.','',f'Estimator warnings recorded: {r.warning.notna().sum()} policy rows (warnings are repeated across policies belonging to one fit).',
'','Scope: no named GHOST/OTLP/OECV/ABTC comparison yet; no controlled N×IR experiment yet; no full-benchmark conclusions. The next execution stage is the remaining 9 tasks under the documented split rules, with BETH and exploratory intrusion treated separately.']
(root/'PILOT_REPORT.md').write_text('\n'.join(text)+'\n')
print('\n'.join(text))
