"""Causal phase tracking from a shared Pascal signal. All angles in radians."""
from pathlib import Path
import sys,json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'modes'))
from modes import tree, carriers, pulses, counter_values, T, LANES

N,JUMP=128,48
SEEDS=[4193,4194,4195]
X=np.arange(24)*np.pi/12
V=np.arange(T)[:,None]*np.pi/4
BINS=X[::2]
REF=carriers(1,1)
SCALE=np.mean(tree(REF,True)*REF[:,:,::2],axis=(1,2))
CASES=['steady','joint','step30','step120','relative']
METHODS=['fixed','oracle','coupled','reset','local']

def basis(phase):
    # spatial frame and the two independent temporal angles
    x,a,b=phase.T
    space=X-x[:,None,None]
    return np.stack((np.cos(space)*np.cos(V-a[:,None,None]),
                     np.sin(space)*np.sin(V-b[:,None,None])),axis=1)

def stimulus(case,i):
    n=np.arange(N)
    p=np.zeros((N,3))
    sign=[1,-1,1][i]
    if case=='joint':
        p[:,0]=sign*3*n
        p[:,1:]=(-1 if i else 1)*2*n[:,None]
    elif case.startswith('step'):
        p[JUMP:,1:]=sign*float(case[4:])
    elif case=='relative':
        p[:,2]=sign*2*np.minimum(n,N-n)
    return np.deg2rad(p)

def ring(angle):
    return np.cos(BINS-angle[...,None])

def read(field):
    return np.angle(field@np.exp(1j*BINS))

def track(y,method):
    # The only input is the delayed 8 by 12 output of the nonlinear fan.
    # Store two first-harmonic fields. Each update takes effect NEXT cycle.
    state=ring(np.zeros(2))
    predicted=[]
    x=BINS
    if method=='local':
        masks=np.stack([np.cos(x)*np.exp(1j*V),np.sin(x)*1j*np.exp(1j*V)])
    else:
        masks=np.exp(1j*np.stack([x-V,x+V]))
    for frame in y:
        u,v=read(state)
        if method=='local':
            predicted.append((0,u,v))
            prior=np.array([u,v])
        else:
            predicted.append((u,v,v))
            prior=np.array([u-v,u+v])
        if method=='reset':
            prior=np.zeros(2)
        z=(masks*frame).mean(axis=(1,2))
        # Squaring removes the unknown sign. Weak components barely move the state.
        innovation=np.angle((z*np.exp(-1j*prior))**2)/2
        power=np.abs(z)**2
        next_phase=prior+.85*innovation*power/(power+1.e-6)
        if method=='local':
            state=ring(next_phase)
        else:
            # Keep the current full-turn branch of each field across wraparound.
            du,dv=next_phase-prior
            anchor=np.zeros(2) if method=='reset' else np.array([u,v])
            state=ring(anchor+np.array([(du+dv)/2,(dv-du)/2]))
    return np.asarray(predicted)

def waveform(wants,phase):
    return tree(np.einsum('nk,nktx->ntx',wants,basis(phase)),True)

def project(y,phase):
    return (y[:,None]*basis(phase)[:,:,:,::2]).mean(axis=3)/SCALE[None,:,None]

def metrics(pred,wants):
    error=pred-wants
    gap=(pred[:,0]-pred[:,1])*np.sign(wants[:,0]-wants[:,1])
    gap=gap[wants[:,0]!=wants[:,1]]
    return dict(rms=float(np.mean(error**2)**.5),choice=float(np.mean((gap>0)+.5*(gap==0))),
                jump=float(np.mean(error[JUMP]**2)**.5),tail=float(np.mean(error[JUMP+5:]**2)**.5))

def phase_error(p,q):
    # Compare complete signed carriers. Simultaneous half turns on both axes cancel.
    dx,da,db=(p-q).T
    dot=np.minimum(np.cos(dx)*np.cos(da),np.cos(dx)*np.cos(db))
    return np.degrees(np.arccos(np.clip(dot,-1,1)))

def lock(e):
    return next((j-JUMP for j in range(JUMP,len(e)-2) if max(e[j:j+3])<=5),None)

def evaluate(runs):
    events=pulses(np.stack([r.pop('drive') for r in runs]))
    ids,back=np.unique((events.astype(np.int32)+1)@(3**np.arange(T)),return_inverse=True)
    back=back.reshape(events.shape[:-1])
    strings=((ids[:,None]//3**np.arange(T))%3-1).astype(np.int8)
    assert np.array_equal(strings[back],events)
    print('Distinct event histories',len(ids),flush=True)
    for k in range(4):
        counts=(strings.sum(1) if k==0 else np.concatenate([
            counter_values(chunk,1,k) for chunk in np.array_split(strings,(len(ids)+511)//512)]))
        predictions=counts[back].mean(-1)*4/T
        for r,p in zip(runs,predictions):
            r['exact' if k==0 else f's{k}']=metrics(p,r['wants'])
            if 'swap' in r and k:
                r['swap'].append(float(np.mean((p-r['wants'][:,::-1])**2)**.5))
            if k==1:
                r['readout']=p
    for r in runs:
        for key in ['phase','wants','readout']:
            r[key]=r[key].tolist()

def main():
    runs=[]
    for i,seed in enumerate(SEEDS):
        wants=np.random.default_rng(seed).uniform(-1,1,(N,2))
        for case in CASES:
            true=stimulus(case,i)
            y=waveform(wants,true)
            for method in METHODS:
                phase=(np.zeros_like(true) if method=='fixed' else true if method=='oracle' else track(y,method))
                drive=project(y,phase)
                assert abs(drive).max()<4
                e=phase_error(phase,true)
                runs.append(dict(seed=seed,case=case,method=method,phase=e,lock=lock(e),
                    wants=wants,drive=drive,analog=metrics(drive.mean(-1),wants)))
    evaluate(runs)
    Path('scores.json').write_text(json.dumps(runs,separators=(',',':')))
    for case in CASES:
        for method in METHODS:
            sel=[r for r in runs if r['method']==method and r['case']==case]
            stats=[r[f's{k}'] for r in sel for k in [1,2,3]]
            print(case,method,*[round(np.mean([s[name] for s in stats]),4) for name in ('rms','choice','tail')],
                  [r['lock'] for r in sel])
if __name__=='__main__':
    main()
