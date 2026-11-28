"""Independent brute-force check of tied-score threshold selection."""
import numpy as np
from sklearn.metrics import f1_score, balanced_accuracy_score
from pilot import threshold

rng=np.random.default_rng(7)
for _ in range(100):
    y=np.r_[0,1,rng.integers(0,2,18)]
    p=rng.integers(0,10,len(y))/10
    for objective,metric in [('f1',f1_score),('balacc',balanced_accuracy_score)]:
        t=threshold(y,p,objective)
        candidates=np.r_[np.nextafter(max(p),np.inf),np.unique(p)]
        values=np.array([metric(y,p>=x) for x in candidates])
        assert np.isclose(metric(y,p>=t),values.max(),rtol=0,atol=1e-12)
        assert t==max(candidates[values==values.max()])
print('200 independent threshold objective/tie checks passed.')
