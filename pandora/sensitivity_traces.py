"""Compare the time course of a single field and paired local contact traces."""
from .sensory_gland import batch, genome, cells
import sys


def compare(seed):
    board=genome.grow(genome.sensitive(seed))
    active=0 if seed!=29 else 2
    states=[None,None]
    for phase in range(2):
        jobs=[dict(active=active,stream=10007*phase,saved=s,lessons=12000,opts=dict(opponent=bool(i)))
              for i,s in enumerate(states)]
        states=[r['state'] for r in batch(board,jobs)]
        a,b=states
        assert {k:v for k,v in a.items() if k!='cells'}=={k:v for k,v in b.items() if k!='cells'}
        error=0.
        for u,v in zip(cells(a),cells(b)):
            error=max(error,abs(u['fluid']-sum(v.get('traces',[]))))
            assert {k:x for k,x in u.items() if k!='fluid'}=={k:x for k,x in v.items() if k not in ('fluid','traces')}
        assert error<1e-12
        checks=batch(board,[dict(saved=s,active=active,opts=dict(opponent=bool(i))) for i,s in enumerate(states)])
        assert checks[0]['rows']==checks[1]['rows']
        print(seed,phase,len(a['births']),error,flush=True)
        active=2-active


if __name__=='__main__':
    for s in map(int,sys.argv[1:] or (11,29,47)):
        compare(s)
