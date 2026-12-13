"""Swap which want is late and test whether smooth sources supply enough novelty."""
from delay import *

def probe():
    rows=[]
    for i,seed in enumerate(range(72811,72823)):
        w=np.random.default_rng(seed).uniform(-1,1,(N,2))
        p=stimulus('joint',i%3)
        for smooth in [False,True]:
            v=w.copy()
            if smooth:
                for j in range(1,40):
                    v[j,0]=.9*v[j-1,0]+.1*w[j,0]
                v[:40,0]/=max(abs(v[:40,0]))
            for ticks in range(9):
                for side in [0,1]:
                    y=delayed(v,p,ticks,False,side)
                    phase=adapt(y)
                    drive=project(y,phase)
                    assert abs(drive).max()<4
                    rows.append(dict(seed=seed,side=side,ticks=ticks,smooth=smooth,
                              drive=drive[40:],wants=w[40:],phase=phase_error(phase,p),swap=[]))
    evaluate(rows)
    for smooth in [False,True]:
        for side in (0,1):
            print('smooth',smooth,'late',side)
            for t in range(9):
                block=[r for r in rows if r['smooth']==smooth and r['side']==side and r['ticks']==t]
                print(t,sum(max(r[f's{k}']['rms'] for k in (1,2,3))<.15 for r in block),
                      round(np.mean([r[f's{k}']['choice'] for r in block for k in (1,2,3)]),3))
    for r in rows:
        for k in ['wants','phase','readout']:del r[k]
    Path('transfer.json').write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':
    probe()
