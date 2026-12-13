"""Delay the message envelope, leaving both carriers and the test suffix fixed."""
from adaptive import adapt
from lock import *

def delayed(w,p,ticks,both,side=1):
    a=np.repeat(w[:,None,:],T,axis=1)
    a[:40,:,1]=a[:40,:,0]
    for col in ([0,1] if both else [side]):
        a[1:40,:ticks,col]=w[:39,0,None]
    q=np.einsum('ntk,nktx->ntx',a,basis(p))
    return tree(q,True)

def main():
    rows=[]
    for i,seed in enumerate(range(61081,61093)):
        w=np.random.default_rng(seed).uniform(-1,1,(N,2))
        p=stimulus('joint',i%3)
        clean=waveform(w,p)
        for ticks in [0,1,2,4,8]:
            for both in [False,True]:
                y=delayed(w,p,ticks,both)
                np.testing.assert_allclose(y[40:],clean[40:],atol=1e-13)
                pred=adapt(y)
                drive=project(y,pred)
                assert abs(drive).max()<4
                rows.append(dict(ticks=ticks,both=both,seed=seed,wants=w[40:],
                                 drive=drive[40:],phase=phase_error(pred,p),swap=[]))
    evaluate(rows)
    Path('delay.json').write_text(json.dumps(rows,separators=(',',':')))
    for t in (0,1,2,4,8):
        for b in [False,True]:
            rs=[r for r in rows if r['ticks']==t and r['both']==b]
            swaps=[sum(r['swap'][k-1]<r[f's{k}']['rms'] for r in rs) for k in (1,2,3)]
            passes=sum(max(r[f's{k}']['rms'] for k in (1,2,3))<.15 for r in rs)
            stats=[r[f's{k}'] for r in rs for k in (1,2,3)]
            print(t,b,swaps,passes,*[round(np.mean([s[m] for s in stats]),5) for m in ['choice','rms']])
if __name__=='__main__':
    main()
