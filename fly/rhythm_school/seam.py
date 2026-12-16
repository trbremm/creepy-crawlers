"""Two-terminal spatial socket. Position supplies both orientation and attenuation."""
import json
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
def socket(cross=True, width=np.sqrt(2/np.log(7))):
    send = np.array([[-1.,0,0],[1.,0,0]])
    receive = send[::-1].copy() if cross else send.copy()
    receive[:,2] = 1.
    d2 = ((receive[:,None]-send[None,:])**2).sum(-1)
    w = np.exp(-.5*d2/width**2)
    return w/w.sum(axis=1,keepdims=True)

def read(x):
    return (x[0]-x[1])/2

seam = socket()
swap = np.eye(2)[::-1]
arms = dict(straight=np.eye(2),mirror=swap,parallel=socket(False),one=seam,two=seam@seam)
out = {}
for k,m in arms.items():
    x = np.array([3.,1.])
    y = m@x
    mirrored = (swap@m@swap)@(swap@x)
    assert np.allclose(mirrored,y[::-1]) and np.isclose(y.mean(),x.mean())
    out[k]=dict(matrix=m.tolist(),mean=y.mean(),difference=read(y),swapped=read(mirrored))
print(out)
# A separate reversible splitter has somewhere to hide the discarded component.
c = seam[0,0]-seam[0,1]
s = np.sqrt(1-c*c)
rot = np.array([[c,-s],[s,c]])
z = np.array([1.,0.])
pair = z.copy()
out['impulse']=[]
for i in range(1,13):
    z = rot@z
    pair = seam@pair
    assert np.isclose(z@z,1)
    out['impulse'].append([i,2*read(pair),z[0]])
print(out['impulse'][:5])
# Replay all six-gap binary strings on the exact frozen gap responses, including switches.
from itertools import product
worst=0.
seen=0
for seed in range(1,4):
    p=json.loads((here/f'rhythm_s{seed}.json').read_text())
    ear=np.array(p['ear'])
    def gap(dt):
        u=(dt-ear)/np.exp(p['width'])
        votes=1/(1+np.exp(-p['floor']-np.exp(p['gain']-.5*u*u)))
        return votes[0]-votes[1]
    for scene in json.loads((here/'worlds.json').read_text())[::2]:
        inputs=[gap(10*scene[key]) for key in ('short','long')]
        for word in product((0,1),repeat=6):
            state=np.zeros(2)
            ref=0.
            for bit in (0,1)*5+word*3+(0,1)*5:
                v=inputs[bit]
                state=seam@state+.25*np.array([v,-v])
                ref=-.75*ref+.25*v
                worst=max(worst,abs(read(state)-ref))
                assert (abs(read(state))>=.8)==(abs(ref)>=.8)
                seen+=1
out['test']=dict(ticks=seen,max_error=worst)
print(out['test'])
(here/'seam.json').write_text(json.dumps(out,indent=1))
