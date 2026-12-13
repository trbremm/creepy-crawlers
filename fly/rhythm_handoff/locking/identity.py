"""Measure when the two outputs exchange identities after a partially hidden mode."""
from adaptive import adapt
from lock import *

def main(holdout=False):
    rows=[]
    slopes={str(x):x for x in [1,.99,.95,.9,.75,.5]}
    for size in [.01,.05,.10,.25]:
        slopes['alternate'+str(size)]=.75+size*(-1.)**np.arange(40)
        slopes['block'+str(size)]=.75+size*np.repeat([1.,-1.],20)
    if holdout:
        slopes={k:v for k,v in slopes.items() if k.endswith('0.25')}
        slopes.update({k+'reverse':1.5-v for k,v in list(slopes.items())})
    for i,seed in enumerate(range(50181,50193) if holdout else range(49061,49073)):
        w=np.random.default_rng(seed).uniform(-1,1,(N,2))
        p=stimulus('joint',i%3)
        for slope in slopes:
            v=w.copy()
            v[:40,1]=slopes[slope]*v[:40,0]
            y=waveform(v,p)
            phase=adapt(y)
            drive=project(y,phase)
            assert abs(drive).max()<4
            rows.append(dict(seed=seed,swap=[],slope=slope,drive=drive[40:],wants=w[40:],
                             phase=phase_error(phase,p)[40:]))
    evaluate(rows)
    for r in rows:
        truth=np.array(r['wants'])
        est=np.array(r['readout'])
        r['swapped_rms']=float(np.mean((truth[:,::-1]-est)**2)**.5)
        r['swapped']=r['swapped_rms']<r['s1']['rms']
    Path('holdout.json' if holdout else 'identity.json').write_text(json.dumps(rows,separators=(',',':')))
    for slope in slopes:
        rs=[r for r in rows if r['slope']==slope]
        print(slope, sum(r['swapped'] for r in rs[:3]),sum(r['swapped'] for r in rs[3:]),
            sum(max(r[f's{k}']['rms'] for k in (1,2,3))<.15 for r in rs),
            np.mean([r[f's{k}']['choice'] for r in rs for k in (1,2,3)]))
if __name__=='__main__':
    main('holdout' in sys.argv)
