"""Independent audit of the frozen assemblies. Run from the repository root."""
import itertools
import json
from pathlib import Path
import numpy as np
import torch
import grow as g

HERE = Path(__file__).resolve().parent
F = HERE/'frozen'


@torch.no_grad()
def audit(seed):
    data = json.loads((F/f'{seed}.json').read_text())
    models = {}
    for key, state in torch.load(F/f'{seed}.pt',map_location='cpu',weights_only=True).items():
        model = g.Bud(g.GENOME)
        model.load_state_dict(state)
        models[key] = model.eval()
    rng = np.random.default_rng(seed)
    truth = {k:np.stack([rng.permutation(8) for _ in range(4)],1) for k in 'ABCD'}
    rules = dict(zip('EF',data['rounds']))

    # Runtime never reads a target, a training record or a cached compound.
    def emit(k, x, ops, slip=None, repair=False):
        if k in models:
            x = torch.stack((g.names[x],g.verbs[ops[:,0]]),dim=1)
            ids = models[k](x)[:, -1].argmax(-1)
            return np.array([g.NAMES.index(g.VOCAB[t]) for t in ids.tolist()])
        a,b,u,v = rules[k]['plan']
        raw = emit(a,x,ops[:,np.array(u)-1],slip,repair)
        d = np.array(rules[k]['dictionary'])
        if slip == k:
            raw = (raw+1)%8
            if repair:
                d = np.roll(d,1)
        return emit(b,d[raw],ops[:,np.array(v)-1],slip,repair)

    shelf = {k:g.transition(models[k]) for k in 'DCBA'}
    assert all(np.array_equal(shelf[k],truth[k]) for k in shelf)
    for depth,k in enumerate('EF',2):
        r = rules[k]
        grid = np.array(list(itertools.product(range(8), *[range(4)]*depth)))
        a,b,u,v = r['target']
        def expected(rows):
            mid = truth[a][tuple(rows[:,[0]+u].T)]
            return truth[b][(np.array(r['key'])[mid], *rows[:,v].T)]
        y = expected(grid)
        def hits(*args):
            return int((emit(k,grid[:,0],grid[:,1:],*args)==y).sum())
        assert hits()==len(y)
        interventions = {}
        for edge in 'EF'[:depth-1]:
            interventions[edge] = (hits(edge),hits(edge,True))
            assert interventions[edge]==(0,len(y))
        # Change only the order of the shelf, replay the identical questions.
        pool = np.array([e['row'] for e in r['log']])
        assert expected(pool).tolist()==[e['answer'] for e in r['log']]

        shelf = dict(sorted(shelf.items(),reverse=True))
        winner, log = g.discover(shelf,pool,expected,np.random.default_rng(42),False)
        assert log[-1]['remaining']==1
        assert np.array_equal(g.run(shelf,*winner,grid),y)
        print(seed,k,'live',len(y),'slip/repair',interventions,'reverse order',winner[0])
        shape=(8,)+(4,)*depth
        truth[k]=y.reshape(shape)
        shelf[k]=emit(k,grid[:,0],grid[:,1:]).reshape(shape)


if __name__=='__main__':
    for s in (11,29,47):
        audit(s)

