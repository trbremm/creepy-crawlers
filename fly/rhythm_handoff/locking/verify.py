"""Audit causality, ambiguous observations and controls on saved results."""
from adaptive import adapt
from selection import choose
from lock import *

def load(name):
    return json.loads(Path(name+'.json').read_text())

def main():
    wants=np.random.default_rng(8456).uniform(-1,1,(N,2))
    p=stimulus('step120',0)
    alt=p.copy()
    alt[JUMP:,1:]-=np.pi
    neg=wants.copy()
    neg[JUMP:]*=-1
    np.testing.assert_allclose(waveform(wants,p),waveform(neg,alt),atol=2e-15)
    # When both amplitudes coincide, only the phase DIFFERENCE is visible.
    eq=wants.copy()
    eq[:,1]=eq[:,0]
    np.testing.assert_allclose(waveform(eq,p),waveform(eq,p+.43),atol=2e-15)
    y=waveform(wants,stimulus('joint',0))
    for infer in [lambda a:track(a,'coupled'),lambda a:track(a,'local'),
                  lambda a:choose(a)[0],adapt]:
        changed=y.copy()
        changed[JUMP:]*=-.4
        changed[JUMP:]=np.roll(changed[JUMP:],2,axis=2)
        np.testing.assert_allclose(infer(y)[:JUMP+1],infer(changed)[:JUMP+1],atol=1e-12)
    # Check the decoder's phase metric against actual ring patterns.
    q=adapt(y)
    sim=(basis(q)*basis(p)).mean(axis=(2,3))*4
    np.testing.assert_allclose(np.cos(np.deg2rad(phase_error(q,p))),sim.min(1),atol=1e-12)
    # Replay one case end-to-end through the three physical counter checkpoints.
    old=load('scores')
    w=np.random.default_rng(SEEDS[0]).uniform(-1,1,(N,2))
    signal=waveform(w,stimulus('joint',0))
    test=[dict(wants=w,phase=phase_error(track(signal,'coupled'),stimulus('joint',0)),
               drive=project(signal,track(signal,'coupled')))]
    evaluate(test)
    source=next(r for r in old if r['case']=='joint' and r['method']=='coupled' and r['seed']==SEEDS[0])
    for k in ['s1','s2','s3','exact']:
        for m in source[k]:
            np.testing.assert_allclose(test[0][k][m],source[k][m],atol=1e-6)
    for name,total in [('scores',75),('selection',60),('adaptive',180),('stress',27)]:
        runs=load(name)
        assert len(runs)==total
        for row in runs:
            m=metrics(np.array(row['readout']),np.array(row['wants']))
            assert m==row['s1']
            if row['method']=='adaptive' and row['case'] not in ('step120','equal'):
                assert max(row[k]['rms'] for k in ('s1','s2','s3'))<.15
    for name,size in [('identity',168),('holdout',48),('delay',120),('transfer',432)]:
        rows=load(name)
        assert len(rows)==size
        for r in rows:
            assert len(r['swap'])==3
            if 'readout' in r:
                pred=np.array(r['readout'])
                w=np.array(r['wants'])
                assert metrics(pred,w)==r['s1']
                np.testing.assert_allclose(np.mean((pred-w[:,::-1])**2)**.5,r['swap'][0])
    rows=load('delay')
    for t,n in [(0,8),(1,8),(2,4),(4,0),(8,0)]:
        for k in [1,2,3]:
            sel=[r for r in rows if r['ticks']==t and not r['both']]
            assert sum(r['swap'][k-1]<r[f's{k}']['rms'] for r in sel)==n
    for seed in range(61081,61093):
        block=[r for r in rows if r['seed']==seed]
        assert all(r['wants']==block[0]['wants'] for r in block)
    print('Verified both ambiguities, causal updates, phase errors, relay replay and saved scores.')

if __name__=='__main__':
    main()
