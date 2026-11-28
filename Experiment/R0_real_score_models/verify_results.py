"""Validate saved evaluations against saved scores, including threshold selection."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from pilot import threshold,measures
root=Path(__file__).parent
checks=0
for path in (root/'results').glob('*_results.csv'):
 d=pd.read_csv(path)
 for (ds,seed,model,regime),g in d.groupby(['dataset','seed','model','regime']):
  a=np.load(root/'results'/f'{ds}_{seed}_{model}_{regime}_scores.npz')
  split=np.load(root/'results'/f'{ds}_split_{seed}.npz')
  assert len(a['validation_y'])==len(split['validation'])
  assert len(a['test_y'])==len(split['test'])
  joined=np.concatenate([split[k] for k in ['train','validation','test']])
  assert len(np.unique(joined))==len(joined)
  for z in g.itertuples():
   if z.policy.startswith('tuned_'):
    objective='f1' if z.policy=='tuned_f1' else 'balacc'
    expected=threshold(a['validation_y'],a['validation_score'],objective)
    assert np.isclose(z.threshold,expected,rtol=1e-14,atol=1e-15)
   else:expected=.5 if z.policy=='default' else z.train_1/(z.train_0+z.train_1)
   # Use exact in-memory reconstructed threshold to avoid decimal CSV rounding.
   m=measures(a['test_y'],a['test_score'],expected)
   for k,v in m.items():assert np.isclose(getattr(z,k),v,atol=1e-12), (ds,seed,model,regime,z.policy,k)
   checks+=1
report={'policy_rows_verified':checks,'score_to_metric_recomputation':'passed','threshold_reselection':'passed','partition_disjointness':'passed'}
(root/'verification.json').write_text(json.dumps(report,indent=2))
print(report)
