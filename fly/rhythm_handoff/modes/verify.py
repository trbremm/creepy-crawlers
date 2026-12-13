"""Check propagation against an independent closed form and re-score saved windows."""
from modes import *
from sweep import direct

trace=np.load('trace.npz')
u,v=trace['inputs'],trace['updates']
a=np.repeat(u[:,:,None],T,2)
b=a.copy()
b[:,1,4:]=v[:,1,None]
sample=np.random.default_rng(90).normal(size=(5,8,24))
for nl in (False,True):
    f=np.tanh if nl else lambda x:x
    # Independent circular convolution by the Pascal row after the first activation.
    y=f(sample)
    expected=f((np.roll(y,-2,2)+2*y+np.roll(y,2,2))/4)[:,:,::2]
    np.testing.assert_allclose(tree(sample,nl),expected,atol=1e-12)
    mirror=lambda z:np.roll(z[:,:,::-1],1,2)
    np.testing.assert_allclose(tree(mirror(sample),nl),mirror(tree(sample,nl)),atol=1e-12)
    np.testing.assert_allclose(tree(mirror(mirror(sample)),nl),expected,atol=1e-12)
    for arm in ARMS:
        switched=signals(a[:,::-1],arm,nl)
        expected=signals(a,arm,nl)
        np.testing.assert_allclose(switched.mean(-1)[:,:,::-1],expected.mean(-1),atol=1e-12)
        if not nl and arm!='same':
            np.testing.assert_allclose(expected[0].mean(-1),u,atol=1e-12)

runs=json.loads(Path('scores.json').read_text())['runs']
assert len(runs)==280
for seed in (1,2,3):
    saved=np.load(f'output{seed}.npz')
    rows=[r for r in runs if r['seed']==seed and r['density']==1]
    for row,pred in zip(rows,saved['pred'],strict=True):
        data=b if row['switch'] else a
        s=score(pred,data.mean(2))
        for key in s: np.testing.assert_allclose(row[key],s[key])
    # A real counter replay without deduplication, including simultaneous masked ticks.
    patterns=trace['events']
    idx=np.random.default_rng(seed).integers(len(patterns),size=128)
    np.testing.assert_allclose(counter_values(patterns[idx],1,seed),saved['counts'][idx],atol=1e-5)
for row in runs:
    if row['stage']=='relay' and row['nonlinear'] and not row['switch']:
        passed=max(row['error'])<.15 and max(row['leak'])<.08
        assert passed==(row['arm']!='same')
sweep=json.loads(Path('sweep.json').read_text())
assert len(sweep)==320
for row in sweep:
    if row['path']=='tree' and row['cut'] in [4,8]:
        match=[r for r in runs if r['nonlinear'] and r['switch']==(row['cut']==4)
             and r['arm']==row['arm'] and ((row['stage']=='analog' and r['stage']=='analog')
             or (r['density']==1 and r['seed']==row['stage']))]
        assert len(match)==1
        np.testing.assert_allclose(row['leak'],match[0]['leak'][0],atol=1e-6)
print('Verified Pascal propagation, mirrors, swapped wants, relay replays, density gates and switch controls.')
