"""Offline two-surface wave school on the Mendel spring graph."""
import os
for variable in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
    os.environ[variable]="1"

import json
from pathlib import Path
import numpy as np
from .shadow import dna, digest, save

OP="pandora/surfaces.py"
GOAL="Do it"
TONE=np.array([.45,.85])
DAMP=.92


def anatomy(board=None):
    if board is None:
        board=dna.grow(dna.write())
    xyz=np.array(board["geometry"]["xyz"])
    n=len(board["bonds"])
    incidence=np.zeros((48,n))
    x=np.zeros(n)
    for k,(i,j,_) in enumerate(board["bonds"]):
        incidence[[i,j],k]=1
        x[k]=(xyz[i,0]+xyz[j,0])/2
    incidence=incidence[incidence.any(axis=1)]
    neighbours=.5*incidence.T@(incidence/incidence.sum(1,keepdims=True))
    K=.08*np.eye(n)+.85*(np.eye(n)-neighbours)
    faces=np.zeros((2,n))
    faces[0,x.argsort()[:11]]=1
    faces[1,x.argsort()[-11:]]=1
    return K,faces,x,digest(board)


def push(K,faces,mass,u,p,f,learn):
    # Load across each seam and traction from the outside. Only the local
    # diagonal restoring term is excluded from the load.
    tension=u@K
    incoming=f@faces+u*K.diagonal()-tension
    old=p/mass
    p*=DAMP
    p+=f@faces-tension
    u+=p/mass
    if learn:
        mass-=.008*incoming*(p/mass-old)
        np.clip(mass,.40,3.,out=mass)


def expose(K,faces,seed,swap=False,split=False):
    rng=np.random.default_rng(seed)
    n=K.shape[0]
    m=np.ones(n);u=np.zeros(n);p=np.zeros(n)
    phase=rng.uniform(0,2*np.pi,2)
    trajectory=[]
    for t in range(1600):
        load=.23*np.cos(TONE*t+phase)
        push(K,faces,m,u,p,load[::-1] if swap else load,True)
        if split and t==798:
            m,u,p=map(np.asarray,json.loads(json.dumps([a.tolist() for a in (m,u,p)])))
        if t%100==99:
            trajectory.append((faces@m/11).tolist())
    if not np.isfinite(m).all():raise ArithmeticError("Unstable mass")
    return m,trajectory


def spectrum(K,faces,m):
    # Discrete fixed-mass transfer. Project each drive onto its own face.
    root=np.sqrt(m)
    freq=np.linspace(.15,1.35,481)
    lam,U=np.linalg.eigh(K/np.outer(root,root))
    poles=(1+DAMP)*(np.cos(freq)-1)+1j*(1-DAMP)*np.sin(freq)
    H=(1/(poles[:,None]+lam))@((U.T@(faces/root).T)**2)/11
    indices=np.argmax(abs(H),axis=0)
    peaks=[]
    for col in abs(H).T:
        ix=np.where((col[1:-1]>col[:-2])&(col[1:-1]>col[2:]))[0]+1
        peaks.append([[float(freq[i]),float(col[i])] for i in ix])
    return dict(peak=freq[indices].tolist(),gain=abs(H[indices,[0,1]]).tolist(),peaks=peaks,
                response=abs(H[[120,280]]).tolist(),limits=[float(lam.min()),float(lam.max())])


def direct(K,faces,m):
    for omega in TONE:
        phase=np.arange(360)*omega
        f=np.cos(phase)
        u=np.zeros_like(faces);p=u.copy()
        obs=[]
        for v in f:
            push(K,faces,m,u,p,np.eye(2)*v,False)
            obs.append((u*faces).sum(1)/11)
        # Displacement is observed immediately after the current impulse.
        Z=K+np.diag(m*((1+DAMP)*(np.cos(omega)-1)+1j*(1-DAMP)*np.sin(omega)))
        H=(np.linalg.solve(Z,faces.T).T*faces).sum(1)/11
        expected=np.real(np.exp(1j*(phase[-60:,None]+omega))*H)
        np.testing.assert_allclose(np.array(obs)[-60:],expected,atol=2e-5)


def streams(seed):
    rng=np.random.default_rng(seed*379)
    # Continuous history. One snapshot per episode, no reset or phase marker.
    labels=np.concatenate([rng.permutation(4) for _ in range(64)])
    force=[];read=[]
    for k,label in enumerate(labels):
        test=k>=128
        omega=TONE*(1+rng.uniform(-.045,.045) if test else 1)
        phases=rng.uniform(0,2*np.pi,2)
        duration=int(rng.integers(80,121))
        tones=np.cos(np.arange(duration)[:,None]*omega+phases)
        signs=1-2*((label>>np.arange(2))&1)
        weights=np.stack((np.ones(2),signs),axis=1)
        weights=weights*rng.uniform(.8 if test else .95,1.2 if test else 1.05,(2,2))
        series=.12*(tones@weights)+rng.normal(0,.01 if test else .003,(duration,2))
        force.extend(series)
        read.append(len(force)-1)
    return np.array(force),read,labels


def decode(X,y):
    # One ridge reader per animal, fixed after its first 128 snapshots.
    mu=X[:128].mean(0)
    x=(X-mu)/np.maximum(X[:128].std(0),1e-10)
    train=x[:128]
    W=np.linalg.solve(train.T@train+10*np.eye(x.shape[1]),train.T@np.eye(4)[y[:128]])
    pred=np.argmax(x[128:]@W,axis=1)
    errors=pred^y[128:]
    return [int(np.sum(errors==0)),int(np.sum((errors&1)==0)),int(np.sum((errors&2)==0))]


def probe(K,faces,m,seed,other):
    rng=np.random.default_rng(seed+817)
    names=['adaptive','fixed','mean','shuffled','one_face','disconnected']
    names+=['right_only','swapped']
    ms=np.stack((m,np.ones_like(m),np.full_like(m,m.mean()),rng.permutation(m),m,np.ones_like(m),m,other))
    f,read,y=streams(seed)
    mid=faces.sum(0)==0
    eig=np.linalg.eigvalsh(K/np.sqrt(np.outer(m,m)))
    ks=rng.permutation(eig)
    u=np.zeros_like(ms);p=u.copy()
    snapshots=[]
    j=0
    for t,input_ in enumerate(f):
        tension=u@K
        tension[5]=ks*u[5]
        drive=input_@faces
        p*=DAMP
        p+=drive-tension
        p[4]-=input_[1]*faces[1]
        p[6]-=input_[0]*faces[0]
        u+=p/ms
        if t==read[j]:
            snapshots.append(np.stack((u,p/ms),axis=-1))
            j+=1
    A=np.array(snapshots)
    np.testing.assert_allclose(A[:,0],A[:,4]+A[:,6],atol=1e-12)
    energy=A[:,:,:,0]**2+A[:,:,:,1]**2
    result={name:decode(energy[:,i,mid],y) for i,name in enumerate(names)}
    result["adaptive_all"]=decode(energy[:,0],y)
    result["disconnected_all"]=decode(energy[:,5],y)
    incoherent=energy[:,4,mid]+energy[:,6,mid]
    result["no_cross_term"]=decode(incoherent,y)
    result["cross_term_only"]=decode(energy[:,0,mid]-incoherent,y)
    result["fixed_all"]=decode(energy[:,1],y)
    result["mean_power"]=decode(energy[:,0,mid].mean(1,keepdims=True),y)
    result["signed"]=decode(A[:,0,mid].reshape(len(y),-1),y)
    return result


def single(seed):
    K,faces,x,_=anatomy()
    m,path=expose(K,faces,seed)
    other,_=expose(K,faces,seed,swap=True)
    if seed in (61,1201):
        direct(K,faces,m)
        np.testing.assert_array_equal(m,expose(K,faces,seed,split=True)[0])
    return dict(seed=seed,mass=m.tolist(),swapMass=other.tolist(),trajectory=path,
                adaptive=spectrum(K,faces,m),swap=spectrum(K,faces,other),
                bounds=int(np.sum((m==.4)|(m==3))),readout=probe(K,faces,m,seed,other))


def run(seeds):
    K,faces,x,anatomy_hash=anatomy()
    rows=[single(seed) for seed in seeds]
    summary={k:np.sum([r['readout'][k] for r in rows],axis=0).tolist() for k in rows[0]['readout']}
    for key in ('adaptive','swap'):
        summary[key+'_peak']=np.mean([r[key]['peak'] for r in rows],0).tolist()
    summary['trials']=128*len(rows)
    return dict(anatomy=anatomy_hash,baseline=spectrum(K,faces,np.ones(len(x))),rows=rows,summary=summary)


def grow(request,folder):
    if request!=GOAL:raise ValueError("This route is for the agreed two-surface experiment")
    path=Path(folder)
    path.mkdir(exist_ok=False,parents=True)
    save(path/'request.json',dict(request=request,operation=OP,hardware=False,
        scope='Independent drives on two surfaces. Test acquired resonances and simultaneous phase relations without a clock input.'))
    result=run(range(1201,1217))
    save(path/'evidence.json',result)
    return result['summary']


def verify(folder):
    result=run(range(1201,1217))
    if result!=json.loads((Path(folder)/"evidence.json").read_bytes()):raise ValueError("Replay differs")
    return dict(reproduced=True)
