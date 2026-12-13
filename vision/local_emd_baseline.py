"""Rung 5a hand baseline: per-column Reichardt detector (raw / contrast-normalised) vs true local motion. LN=<columns> LW=<figure width scale>."""
import sys,os; sys.path.insert(0,'vision'); os.environ['DERIV']='0'
import numpy as np, localmed as LM
def lpf(a,tau):
  s=np.zeros_like(a); v=a[:,0]
  for t in range(a.shape[1]): v=v+(a[:,t]-v)/tau; s[:,t]=v
  return s
rng=np.random.default_rng(99); out={}
for k in range(4):
  x,y,fresh=LM.scenes(32,rng); x=x.numpy(); y=y.numpy(); mk=(1-fresh.numpy())[...,None]
  h=x-lpf(x,5); d=np.roll(h,1,axis=1); d[:,0]=0
  r=np.roll(h,-1,axis=2); rd=np.roll(d,-1,axis=2); l2=np.roll(h,1,axis=2); ld=np.roll(d,1,axis=2)
  e=(d*r-h*rd)+(ld*h-l2*d)
  en=lpf(h*h+r*r+l2*l2,4)
  for name,s in (('emd',lpf(e,2)),('norm',lpf(e,2)/(en+1e-3)),('norm_lp6',lpf(e/(en+1e-3),6))):
    A=(s-s.mean(-1,keepdims=True))*mk; B=(y-y.mean(-1,keepdims=True))*mk
    out.setdefault(name,[]).append(round(float((A*B).sum()/np.sqrt((A*A).sum()*(B*B).sum())),3))
print(os.environ.get('LN'),os.environ.get('LW'),out)
