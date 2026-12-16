"""Continuous drift, a temporarily invisible mode, and exact sign ambiguity."""
from adaptive import adapt
from lock import *

def main():
    runs=[]
    for i,seed in enumerate([49061,49062,49063]):
        rng=np.random.default_rng(seed)
        original=rng.uniform(-1,1,(N,2))
        for case in ['continuous','equal','ordinary']:
            wants=original.copy()
            p=stimulus('joint',i)
            if case=='continuous':
                p+=stimulus('relative',i)
                # Interpolate all phase coordinates at each individual sample.
                pos=np.arange(N)[:,None]+np.arange(T)/T
                q=np.stack([np.interp(pos,np.arange(N),col) for col in p.T],axis=2)
                phi,a,b=np.moveaxis(q,-1,0)
                x=X-phi[:,:,None]
                stack=np.stack([np.cos(x)*np.cos(V-a[:,:,None]),
                                np.sin(x)*np.sin(V-b[:,:,None])],axis=1)
                y=tree(np.einsum('nk,nktx->ntx',wants,stack),True)
                p=q.mean(axis=1)
            else:
                if case=='equal':
                    wants[:40,1]=wants[:40,0]
                y=waveform(wants,p)
            for method,state in [('adaptive',adapt(y)),('fixed',p*0),('coupled',track(y,'coupled'))]:
                drive=project(y,state)
                assert abs(drive).max()<4
                runs.append(dict(case=case,method=method,seed=seed,wants=wants,drive=drive,
                                 phase=phase_error(state,p)))
    evaluate(runs)
    Path('stress.json').write_text(json.dumps(runs,separators=(',',':')))
    for case in ['continuous','equal','ordinary']:
        for method in ['adaptive','fixed','coupled']:
            block=[r for r in runs if r['case']==case and r['method']==method]
            stats=[r[f's{k}'] for r in block for k in [1,2,3]]
            print(case,method,round(np.mean([s['rms'] for s in stats]),4),
                  round(max(s['rms'] for s in stats),4),round(np.mean([s['choice'] for s in stats]),4),
                  [round(r['phase'][40],1) for r in block])
if __name__=='__main__':
    main()
