"""Three interacting phase rings using only the mixed observation."""
from selection import *

def adapt(y,retain=True):
    phase=ring(np.zeros(3))
    velocity=np.zeros(3)
    states=[]
    for frame in y:
        p=read(phase)
        states.append(p)
        u,a,b=p
        # Opposed quadrature errors at the two decoder ports.
        temporal=frame.T@np.exp(1j*V[:,0])/(T*12)
        ca=np.cos(BINS-u)@temporal
        cb=np.sin(BINS-u)@temporal
        qa=ca*np.exp(-1j*a)
        qb=1j*cb*np.exp(-1j*b)
        error=np.array([qa.imag,qb.imag])
        jac=np.array([[(cb*np.exp(-1j*a)).imag,-qa.real,0],
                      [(-1j*ca*np.exp(-1j*b)).imag,0,-qb.real]])
        delta=-jac.T@np.linalg.solve(jac@jac.T+.0003*np.eye(2),error)
        if retain:
            velocity=.98*velocity+.16*delta
        phase=ring(p+.82*delta+velocity)
    return np.asarray(states)

def main():
    runs=[]
    for i,seed in enumerate([12731,12732,12733,38621,38622,38623]):
        rng=np.random.default_rng(seed)
        wants=rng.uniform(-1,1,(N,2))
        for name in ['joint','relative','simultaneous','step30','step120','noisy']:
            p=stimulus(name,i%3)
            if name in ('simultaneous','noisy'):
                p=stimulus('joint',i%3)+stimulus('relative',i%3)
            if i>=3 and name in ('simultaneous','noisy','joint','relative'):
                p=p*np.array([-.83,1.17,1.17 if name=="joint" else 1.09])
            y=waveform(wants,p)
            if name=='noisy':
                y+=rng.normal(0,.01,y.shape)
            for method,phase in [('adaptive',adapt(y)),('cut',adapt(y,False)),
                                 ('oracle',p),('fixed',p*0),('selected',choose(y)[0])]:
                drive=project(y,phase)
                assert np.max(abs(drive))<4
                runs.append(dict(case=name,method=method,seed=seed,phase=phase_error(phase,p),
                    wants=wants,drive=drive,lock=lock(phase_error(phase,p))))
    evaluate(runs)
    Path('adaptive.json').write_text(json.dumps(runs,separators=(',',':')))
    for fresh in [False,True]:
        for case in ['joint','relative','simultaneous','noisy','step30','step120']:
            for method in ['adaptive','cut','oracle','fixed','selected']:
                block=[r for r in runs if r['case']==case and r['method']==method and (r['seed']>30000)==fresh]
                stats=[r[f's{k}'] for r in block for k in [1,2,3]]
                if fresh or method=='adaptive':
                    print('new' if fresh else 'dev',case,method,*[round(np.mean([s[m] for s in stats]),4) for m in ['rms','choice']],
                          round(max(r['rms'] for r in stats),4),[r['lock'] for r in block] if case=='step30' else '')
if __name__=='__main__':
    main()
