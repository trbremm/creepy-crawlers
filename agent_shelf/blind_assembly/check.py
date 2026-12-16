"""Replay full grids through saved neural modules and diagnose missed words."""
import itertools
import json
import numpy as np
import torch
from grow import HERE, names, verbs, Bud, GENOME, NAMES

@torch.inference_mode()
def check(seed):
    folder = HERE/'frozen'
    data = json.loads((folder/f'{seed}.json').read_text())
    buds = {}
    for c,state in torch.load(folder/f'{seed}.pt',map_location='cpu',weights_only=True).items():
        bud = Bud(GENOME)
        bud.load_state_dict(state)
        buds[c] = bud.eval()
    rng = np.random.default_rng(seed)
    tables = {c:torch.tensor(np.stack([rng.permutation(8) for _ in range(4)],1)) for c in 'ABCD'}
    def fire(c,x,ops,ref=False):
        if c in buds:
            op, = ops
            if ref:
                return tables[c][x,op]
            logits = buds[c](torch.stack([names[x],verbs[op]],1))[:,-1]
            return logits.argmax(-1)-names[0]
        record = data['rounds']['EF'.index(c)]
        a,b,u,v = record['target' if ref else 'plan']
        raw = fire(a,x,[ops[i-1] for i in u],ref)
        adapter = torch.tensor(record['key' if ref else 'dictionary'])
        return fire(b,adapter[raw],[ops[i-1] for i in v],ref)
    for n,c in enumerate('EF',2):
        grid = torch.tensor(list(itertools.product(range(8),*[range(4)]*n)))
        x,*ops = grid.T
        expected = fire(c,x,ops,True)
        actual = fire(c,x,ops)
        assert torch.equal(actual,expected)
        record = data['rounds'][n-2]
        a,_,u,_ = record['plan']
        def coverage(rows):
            x,*ops = rows.T
            return fire(a,x,[ops[i-1] for i in u]).tolist()
        seen = coverage(torch.tensor([e['row'] for e in record['passive']]))
        missing = [NAMES[i] for i in range(8) if i not in seen]
        print(seed,c,len(grid),'correct. Passive unseen at stop',missing)
        if seed==47 and c=='F':
            # Optimistic bound. Assume correct order is already known.
            trial = np.random.default_rng(479).random((10000,len(grid))).argsort(1)[:,:24]
            outputs = np.array(coverage(grid))[trial]
            for k in (8,24):
                distinct = 1 + (np.diff(np.sort(outputs[:,:k],axis=1),axis=1)>0).sum(axis=1)
                print('At',k,'labels, >=7 words observed',sum(distinct>=7),'/10000',
                      'and <=5 words',sum(distinct<=5),'/10000')

for seed in (11,29,47):
    check(seed)
