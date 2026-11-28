"""Independent small-case arithmetic tests, including weighted objectives and score ties."""
import numpy as np
from run_study import select,metrics,prior_cutoff,curves
g=np.random.default_rng(913)
checks=0
for n in range(8,108):
 y=np.r_[0,1,g.integers(0,2,n-2)];p=g.integers(0,10,n)/10
 ts=sorted(set(p),reverse=True);ts=[np.nextafter(max(p),np.inf)]+ts
 for pi in [float(y.mean()),1/201]:
  scores=[]
  for t in ts:
   h=p>=t;tp=np.sum(h&(y==1))/np.sum(y==1)*pi;fp=np.sum(h&(y==0))/np.sum(y==0)*(1-pi);fn=pi-tp
   f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0
   f2=5*tp/(5*tp+4*fn+fp) if 5*tp+4*fn+fp else 0
   tpr=tp/pi;fpr=fp/(1-pi)
   scores.append([f1,f2,(tpr+1-fpr)/2,-(10*fn+fp),tpr if fpr<=.05+1e-14 else -np.inf])
  for i,objective in enumerate(['f1','f2','ba','cost10','fpr05']):
   assert select(y,p,objective,pi)==ts[np.argmax(np.array(scores)[:,i])]
   checks+=1
for source in [.5,.1,.01]:
 for target in [.2,.02,.005]:
  p=g.uniform(.0001,.9999,1000);c=(target/(1-target))/(source/(1-source));q=c*p/(1-p+c*p)
  for t in [.5,1/11]:
   assert np.array_equal(q>=t,p>=prior_cutoff(t,source,target));checks+=1
print(checks,'independent arithmetic/objective/odds checks passed')
