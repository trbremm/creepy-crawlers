"""Mean reach of a one-bit difference between two worlds, over all 2**16 worlds of a ring of 16 (reversible ring, see between_worlds_probe.py). Run: python volumes/between_worlds_cone.py"""
import sys; sys.path.insert(0,'volumes')
import numpy as np
from between_worlds_probe import step_fn, NAMES
n=16; c0=8
x=np.arange(1<<n,dtype=np.int64)
dist=np.array([min(abs(k-c0),n-abs(k-c0)) for k in range(n)])
def mean_reach(rule,T):
    st=step_fn(n,rule)
    p1,c1=np.zeros_like(x),x.copy(); p2,c2=np.zeros_like(x),x^(1<<c0)
    out=[]
    for t in range(T):
        d=(c1^c2)|(p1^p2)
        far=np.zeros(len(x),dtype=np.int64)
        for k in range(n):
            far=np.where((d>>k)&1, np.maximum(far,dist[k]), far)
        out.append(round(float(far.mean()),2))
        p1,c1=st(p1,c1); p2,c2=st(p2,c2)
    return out
for rule in (6,8,4,2,14,7):
    r=mean_reach(rule,64)
    print(f"{NAMES[rule]:5}", r[:12], '... t=16,32,48,63:', r[16],r[32],r[48],r[63])
