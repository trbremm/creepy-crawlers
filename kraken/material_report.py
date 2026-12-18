"""Audit material writes from immutable neural recordings. No access to control."""
from pathlib import Path
import numpy as np
import json
import sys

def write(x):
    bend=np.zeros_like(x[0])
    rest=bend.copy()
    a,b=-np.expm1(-.01/np.array([.08,.4]))
    for row in x:
        for _ in range(2):
            bend+=a*(np.clip(rest+.75*row,-1,1)-bend)
            strain=bend-rest
            rest=np.clip(rest+b*abs(row)*np.sign(strain)*np.maximum(abs(strain)-.3,0),-.35,.35)
    return rest

def peak(x):
    # Average power across cells before selecting the largest non-DC bin.
    y=np.fft.rfft(x-x.mean(axis=0),axis=0)
    power=abs(y)**2
    if power.ndim>1: power=power.mean(axis=1)
    k=1+power[1:].argmax()
    return [float(k*50/len(x)),float(power[k]/max(power.sum(),1e-20))]

def audit(folder,i):
    data=json.loads((folder/f'run{i}.json').read_bytes())
    x=np.fromfile(folder/f'tape{i}.bin',dtype='<f8').reshape(2800,256)
    rest=np.array(data['rest'])
    rng=np.random.default_rng(20261218)
    # Shuffle entire population frames together in one-second blocks.
    def scramble():
        idx=np.concatenate([j+rng.permutation(50) for j in range(0,len(x),50)])
        return x[idx]
    replay=write(np.stack([x]+[scramble() for _ in range(8)],axis=1))
    np.testing.assert_allclose(replay[0],rest,atol=1e-11)
    tail=x[2400:]
    mean=lambda x:float(np.mean(np.abs(x)))
    eyes=[]
    for eye in data['eyes']:
        rows=np.array(eye['rows'])[180:]
        counts=np.bincount(rows[:,0,0].astype(int),minlength=256)
        j=int(np.argmax(counts))
        eyes.append(dict(seed=eye['seed'],top=j,visits=int(counts[j]),hits=(rows[:,:,1]>.25).sum(0).tolist(),
            laterPeak=peak(tail[:,j]),rest=rest[j],span=float(np.ptp(tail[:,j])),
            response=mean(replay[1:,j]-rest[j])))
    # Fresh material exposed to just the last 8 s. Compare the same 400
    # population snapshots in different orders, and constant per-cell means.
    k=round(peak(tail)[0]*8)
    def notch(index):
        y=np.fft.rfft(tail,axis=0)
        y[index]=0
        return np.clip(np.fft.irfft(y,axis=0),-1,1)
    near=k+1 if k<200 else k-1
    short=write(np.stack([tail,tail[::-1],tail[rng.permutation(len(tail))],
                          np.broadcast_to(tail.mean(0),tail.shape),notch(k),notch(near)],axis=1))
    shortStats=dict(rest=[mean(r) for r in short],difference=[mean(r-short[0]) for r in short],
                    notchHz=k/8,controlHz=near/8)
    for e in eyes:
        e['tailWrites']=short[:,e['top']].tolist()
    delta=np.array(data['retained'])-np.array(data['erased'])
    summary=dict(tail=shortStats,layout=i,eyes=eyes,peak=peak(tail),rest=mean(rest),
        saturated=int((abs(rest)>=.34999).sum()),shuffled=[mean(r) for r in replay[1:]],
        changed=mean(replay[1:]-rest),firstTorqueRMS=float(np.sqrt((delta[0]**2).mean())),
        torqueRMS=float(np.sqrt((delta**2).mean())),
        movement=[data[k]['net'] for k in ['full','elasticOnly','rigid']])
    return summary

if __name__=='__main__':
    folder=Path(sys.argv[1])
    out=[audit(folder,i) for i in range(3)]
    (folder/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
    for s in out:
        print(s['layout'],s['peak'],s['rest'],np.mean(s['shuffled']),s['saturated'],s['changed'],s['firstTorqueRMS'])
        for e in s['eyes']:print(e['top'],e['visits'],e['hits'],e['laterPeak'],e['rest'],e['response'])
