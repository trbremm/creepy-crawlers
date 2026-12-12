"""Loop the transform itself, then compare feedback through one Fourier mode."""
from itertools import product
import json
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
p = json.loads((here / 'rhythm_s1.json').read_text())
ear = np.array(p['ear'])
def sample(gap):
    d = (gap - ear)/np.exp(p['width'])
    vote = 1/(1+np.exp(-p['floor'] - np.exp(p['gain']-.5*d*d)))
    return vote[0]-vote[1]

signal = dict(S=sample(.65), L=sample(1.35))
def transform(x):
    return np.fft.fft(x, norm='ortho')

def inject(word, leak):
    z = np.zeros(6,complex)
    for c in word:
        z = leak*transform(z)
        z[1] += signal[c]
    return z

def mode(word):
    z=0.
    for c in word:
        z = -.75*z + .25*signal[c]
        yield abs(z)

words = [''.join(w) for w in product('SL',repeat=6) if w.count('L')==3]
x = np.array([signal[c] for c in 'SSLSLL'])
frames = [x]
for _ in range(4):
    frames.append(transform(frames[-1]))
assert np.allclose(frames[2], x[(-np.arange(6))%6])
assert np.allclose(frames[4], x)
# Exchange first and fifth gaps.
a,b='SSLSLL','LSLSSL'
assert sorted(a)==sorted(b)
diffs={r:float(np.linalg.norm(inject(a,r)-inject(b,r))) for r in [1,.75]}
scores={w:list(mode(w*20))[-6:] for w in words}
start=list(mode('SL'*8))
switches={}
for first,second in [('SL','SSLSLL'),('SSLSLL','SL'),('SL','SSLL'),('SSLL','SL')]:
    delays=[]
    for i in range(len(first)):
        for j in range(len(second)):
            trace=list(mode((first[i:]+first[:i])*30+(second[j:]+second[:j])*15))
            tail=trace[len(first)*30:]
            delays.append(max([k+2 for k,v in enumerate(tail) if (v>=.8)!=(second=='SL')],default=1))
    switches[first+' to '+second]=delays
print('Return error',max(abs(frames[4]-x)),'swap distances',diffs)
print('Largest scramble',max(max(v) for w,v in scores.items() if w not in ('SLSLSL','LSLSLS')))
print('Start',start[:7], 'switches',switches)
out=dict(signal=signal,frames=[dict(real=z.real.tolist(),imag=z.imag.tolist()) for z in frames],
         distances=diffs,steady=scores,start=start,switches=switches)
(here/'fourier.json').write_text(json.dumps(out,indent=1))
