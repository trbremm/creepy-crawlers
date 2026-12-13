"""Past fit selects the frame. Never supply the scenario or clean message."""
from lock import *

def choose(y):
    candidates=np.stack([track(y,m) for m in ('coupled','local')])
    energy=np.mean(y**2,axis=(1,2))
    # Each candidate has two orthogonal unit-scale carriers of mean square 1/4.
    fits=[]
    for p in candidates:
        coeff=(y[:,None]*basis(p)[:,:,:,::2]).mean(axis=(2,3))
        fits.append(4*(coeff**2).sum(1)/(energy+1e-12))
    use=[]
    for t in range(len(y)):
        past=slice(max(0,t-6),t)
        use.append(int(fits[1][past].sum()>fits[0][past].sum()))
    return candidates[use,np.arange(len(y))],use

def main():
    runs=[]
    for i,seed in enumerate([12731,12732,12733]):
        wants=np.random.default_rng(seed).uniform(-1,1,(N,2))
        for case in ['joint','relative','simultaneous','step120']:
            p=stimulus(case,i)
            if case=='simultaneous':
                p=stimulus('joint',i)+stimulus('relative',i)
            y=waveform(wants,p)
            selected,switch=choose(y)
            for name,state in [('fixed',p*0),('oracle',p),('coupled',track(y,'coupled')),
                               ('local',track(y,'local')),('selected',selected)]:
                drive=project(y,state)
                assert abs(drive).max()<4
                runs.append(dict(case=case,seed=seed,method=name,phase=phase_error(state,p),
                    wants=wants,drive=drive,local=switch if name=='selected' else None))
    evaluate(runs)
    Path('selection.json').write_text(json.dumps(runs,separators=(',',':')))
    for case in ['joint','relative','simultaneous','step120']:
        for name in ['fixed','oracle','coupled','local','selected']:
            block=[r for r in runs if r['case']==case and r['method']==name]
            metrics=[r[f's{k}'] for r in block for k in (1,2,3)]
            print(case,name,*[round(np.mean([s[m] for s in metrics]),4) for m in ['rms','choice']],
                round(max(s['rms'] for s in metrics),4),[sum(r['local']) for r in block] if name=='selected' else '')
if __name__=='__main__':
    main()
