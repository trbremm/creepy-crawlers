"""Fixed histories only. Run python capture.py first, then python probe.py."""
from pathlib import Path
import sys,json
import numpy as np
sys.path.insert(0,str(Path('../../../decide').resolve()))
from integrator import Counter

rows=json.loads(Path('windows.json').read_text())
def complex_array(name):
    v=np.array([r[name] for r in rows])
    return v[...,0]+1j*v[...,1]
h,z=complex_array('history'),complex_array('z')
target=np.exp(1j*np.array([r['a'] for r in rows]))
step=np.diff(h,axis=1)/h[:,:-1]
weights=np.array([.25,.5,.25])
def score(rate):
    err=np.degrees(np.angle((z-h[:,-1]*(1+rate))/target))
    return float(np.mean(err**2)**.5)
out={}
def test(name,rate):
    out[name]=dict(radial=score(rate.real),tangent=score(1j*rate.imag),both=score(rate))
    print(name,*(round(v,5) for v in out[name].values()),flush=True)
test('straight',0j)
test('last',step[:,-1])
lengths=[2,4,8]
avg=np.stack([step[:,-n:].mean(1) for n in lengths],1)
for i,n in enumerate(lengths):test(str(n),avg[:,i])
test('integrated',avg@weights)
# One event per counter per tick at most. Use stratified thresholds,
# interleaved across the window. No residual value is added to the readout.
events=np.zeros((8,len(rows),3,2),dtype=np.int8)
for i,n in enumerate(lengths):
    seq=np.arange(n)
    threshold=((seq*(n//2+1)%n)+.5)*.01/n if n>2 else (seq+.5)*.01/n
    for j,signal in enumerate([step.real,step.imag]):
        x=signal[:,-n:].T
        events[-n:,:,i,j]=np.sign(x)*(np.abs(x)>=threshold[:,None])
def read(count):
    v=(count[...,0]+1j*count[...,1])*.01/np.array(lengths)
    return v@weights
ideal=events.sum(0)
test('exact',read(ideal))
for seed in [1,2,3]:
    c=Counter(ideal.size,part=f'twoway_s{seed}',ns=16,start=.5)
    for row in events.reshape(8,-1):
        c.tick(row>0,row!=0)
    count=c.level().reshape(ideal.shape)*16-8
    test(f's{seed}',read(count))
    slices=(c.tp.ar[:,1:c.tp.S-1,0]>0).float().sum(1).numpy().reshape(ideal.shape)-8
    test(f'count{seed}',read(slices))
    out[f'count{seed}']['wrong']=int(np.count_nonzero(slices!=ideal))
    out[f's{seed}']['countRMSE']=float(np.mean((count-ideal)**2)**.5)
Path('probe.json').write_text(json.dumps(out,indent=2))
