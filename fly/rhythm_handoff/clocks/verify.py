"""Audit deployed local state, batch simulation and the exact consumer path."""
from oscillator import load_pair
from final import final_panel
from replay import *
from report import report

def main():
    checks=bench()
    final=final_panel()
    for i in range(1,4):
        a,b=[json.loads(Path(f'{tag}{i}.json').read_text()) for tag in ('clock','mixed')]
        assert a['initial']==b['initial']
        assert len(a['loss'])==len(b['loss'])==20
    for case,idx,w,p,raw,arms in final:
        for name,seed,ev in arms:
            if name not in ('learned','mixed'):
                continue
            cs=load_pair(seed,name=='mixed')
            actual=np.array([[cs[j].step(float(r[j])) for j in range(2)] for r in raw])
            assert np.array_equal(actual[:,:,1],ev)
            assert np.array_equal(actual[:,:,0],hold(raw,ev))
            if idx==0:
                y=batch_reconstruct(hold(raw,ev).reshape(1,N,T,2),basis(p).transpose(0,2,1,3))
                np.testing.assert_allclose(y[0],circuit(raw,ev,p).mean(-1),atol=1e-7)
    # Reconstruct the first common-prefix trajectory through real counters.
    samples=evaluate_small(checks[0])
    old=json.loads(Path('results.json').read_text())
    for r in samples:
        orig=next(t for t in old if (t['case'],t['index'],t['arm'],t['seed'])==(r['case'],r['index'],r['arm'],r['seed']))
        for key in ['s1','s2','s3']:
            np.testing.assert_allclose(orig[key],r[key],atol=1e-6)
    block=report('results.json',lambda k:k!='independent')
    assert block==json.loads(Path('summary.json').read_text())['common']
    for n in '123':
        pair=block['learned'+n]
        assert pair['swaps']<block['sync0']['swaps']
        for control in ['sync0','shared0'+n,'shared1'+n]:
            assert pair['rms']<block[control]['rms']
    print('Verified 360 streamed clock-pair traces, carrier predictions, physical counter replays and shared controls.')

def evaluate_small(row):
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as tmp:
        return evaluate([row],Path(tmp)/'verify.json')

if __name__=='__main__':
    main()
