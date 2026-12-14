"""Run python -B sandbox/experiments/next_lesson/audit/twins.py from the root."""
import json
from pathlib import Path
import sys
import itertools
import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lesson as lab


def paired(seed, repeat):
    weights = torch.load(HERE.parents[1]/'blind_assembly'/'frozen'/f'{seed}.pt',
                         weights_only=True,map_location='cpu')
    models = {}
    for key,state in weights.items():
        m = lab.Bud(lab.GENOME)
        m.load_state_dict(state)
        models[key] = m.eval().requires_grad_(False)
    rng = np.random.default_rng(seed)
    truth = {key:lab.names[np.stack([rng.permutation(8) for _ in range(4)],1).flatten()]
             for key in 'ABCD'}
    rng = np.random.default_rng(130000 + seed*10 + repeat)
    grid = np.stack([i*4 + rng.permutation(4) for i in range(8)])
    fit,review,test = grid[:,:2].flatten(),grid[:,2],grid[:,3]
    assert len(set(fit)|set(review)|set(test)) == 32
    def misses(t):
        return int((truth['A'][review] != t[review]).sum())
    count = misses(truth['B'])
    # Sample only on baseline review error. No access to trial or test outcomes.
    for _ in range(10000):
        new = lab.names[rng.permutation(8)].repeat_interleave(4)
        if misses(new)==count:
            break
    else:
        raise ValueError('No matching translation')
    truth['N'] = new
    labels = {'u':truth['B'][fit], 'v':new[fit]}
    for i,k in enumerate(labels):
        models[k] = lab.audition(1300000+seed*100+repeat*2+i,fit,labels[k])
    out = dict(seed=seed,repeat=repeat,errors=count,twins=[])
    for active, goals in [('u',{'u':'B','v':'A'}), ('v',{'u':'A','v':'N'})]:
        feedback = {k:truth[v][review] for k,v in goals.items()}
        assert sum(int((t!=truth['A'][review]).sum()) for t in feedback.values())==count
        twin = dict(active=active)
        for policy in ('fit','review'):
            routes, trace = lab.assemble(models,fit,review,labels,feedback,policy)
            hits = {k:int((lab.predict(models[v],test)==truth[goals[k]][test]).sum())
                    for k,v in routes.items()}
            first = (trace[0]['port']+trace[0]['key']) if trace else '-'
            twin[policy] = dict(first=first,routes=routes,hits=hits,total=sum(hits.values()))
        out['twins'].append(twin)
    a,b = out['twins']
    assert a['fit']['routes']==b['fit']['routes']
    out['switch'] = (a['review']['first'],b['review']['first'])==('uB','vv')
    return out


if __name__ == '__main__':
    for s,i in itertools.product((11,29,47),range(4)):
        print(json.dumps(paired(s,i)),flush=True)
