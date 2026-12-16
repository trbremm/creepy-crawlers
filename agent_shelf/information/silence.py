"""Outcome-only arbitration at the index port of the #110 hive."""
from itertools import product
import json
from pathlib import Path
import numpy as np
import torch
import dormant as d

vr, b = d.vr, d.b
HERE = Path(__file__).parent
X = np.array(list(product(range(2),repeat=4)))  # index, cue, resident, proposal
FEE = .05
torch.set_num_threads(1)


def links(rng,density):
    n = round(8*density)
    patches = np.array([[.45,0,0],[0,1.45,0],[0,0,2.45],[-3.45,0,0]])
    fields = patches[:,None]+rng.normal(0,.05,(4,n,3))
    cells = rng.normal(0,.05,(n,3))
    r = np.linalg.norm(cells[:,None,None]-fields,axis=-1)
    return torch.Tensor(np.exp(-((r[...,None]-np.arange(9)*.5)/.42)**2).mean(2))


def predict(p,basis,x):
    hidden = torch.tanh((2*x-1) @ (basis@p['curve']) + p['bias'])
    return hidden.mean(0) @ p['read'] + p['offset']


def school(seed):
    # Each observation contributes to just one action's sample mean.
    rng = np.random.default_rng(112000+seed)
    n = 512
    a = np.arange(n)
    count = np.zeros((16,2),int)
    payoff = np.zeros_like(count,dtype=float)
    for t in range(1024):
        if t%16==0:
            bodies = np.zeros((2,n,d.K,9))
        answers = []
        i,c = rng.integers(2,size=(2,n))
        for layer in bodies:
            layer[a,rng.integers(d.K,size=n)] = rng.normal(size=(n,9))
            answers.append((d.signal(layer,d.geometry(seed))[a,2*c+i]>0).astype(int))
        r,p = answers
        action = rng.integers(2,size=n)
        route = np.where(action,p,r)
        reports = rng.integers(2,size=(n,2))
        reward = (reports[a,route]==reports[a,i^c]).astype(float)-FEE*action
        key = 8*i+4*c+2*r+p
        np.add.at(count,(key,action),1)
        np.add.at(payoff,(key,action),reward)
    assert count.min()>0
    means = torch.Tensor(payoff/count)
    torch.manual_seed(seed)
    params = {k:(torch.randn(*s)*.3).requires_grad_() for k,s in
              dict(curve=(9,24),bias=(24,),read=(24,2),offset=(2,)).items()}
    opt = torch.optim.Adam(params.values(),lr=.02)
    for _ in range(1000):
        basis = links(rng,rng.choice([.5,1,2,3]))
        loss = (predict(params,basis,torch.Tensor(X))-means).square().mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return ({k:v.detach() for k,v in params.items()},
            dict(min_trials=int(count.min()),fixed=(payoff.sum(0)/count.sum(0)).tolist(),
                 means=means.tolist()))


def gate(params):
    basis = links(np.random.default_rng(112),1)
    def value(x):
        return predict(params,basis,torch.Tensor(x)).numpy()
    return value


def histories():
    saved = json.loads((HERE/'dormant_audit.json').read_text())
    for seed in b.SEEDS:
        rng = np.random.default_rng(110000+seed)
        pop = np.zeros((d.N,d.K,9))
        for t in range(1,max(e['switch'] for e in saved[str(seed)])+1):
            if t%9:
                slot = rng.integers(d.K,size=d.N)
                pop[np.arange(d.N),slot] = rng.normal(size=(d.N,9))
            for e in saved[str(seed)]:
                if t>e['switch']:
                    continue
                x = pop[e['lineage']]
                if t==e['switch']:
                    assert np.array_equal(x,e['layer'])
                    continue
                yield seed,e['lineage'],t,(d.signal(x,d.geometry(seed))>0).astype(int)


def metrics(x,speak):
    i,c,r,p = x.T
    target = i^c
    chosen = np.where(speak,p,r)
    helpable = (r!=target)&(p==target)
    harm = (r==target)&(p!=target)
    wrong = chosen!=target
    # Mean over all four report contents. A wrong route is right half the time.
    return dict(n=len(x),rescues=int((helpable&speak).sum()),available=int(helpable.sum()),
                damage=int((harm&speak).sum()),at_risk=int(harm.sum()),
                old_damage=int((harm&speak&(c==0)).sum()),
                redundant=int(((p==r)&speak).sum()),agreements=int((p==r).sum()),
                wrong=int(wrong.sum()),unavoidable=int(((p==r)&(r!=target)).sum()),
                net=float(1-.5*wrong.mean()-FEE*speak.mean()))


def audit(value):
    scores = value(X)
    say = scores.argmax(1).astype(bool)
    i,c,r,p = X.T
    pairs = (r==0)&(p==1)
    correct = say==((p==(i^c))&(r!=p))
    tests = dict(local=metrics(X,say),values=scores.tolist(),
                 failures=X[~correct].tolist(),
                 swap_pairs=int((pairs&correct&correct[np.arange(16)^3]).sum()),
                 cue_pairs=int(((c==0)&(r!=p)&correct&correct[np.arange(16)^4]).sum()),
                 resident_pairs=int(((r==0)&(p==(i^c))&correct&correct[np.arange(16)^2]).sum()))
    rows = []
    for seed,lineage,t,proposal in histories():
        for j,q in enumerate(proposal):
            for resident in (0,1):
                rows.append([j%2,j//2,resident,q])
    x = np.array(rows)
    speak = value(x).argmax(1).astype(bool)
    tests['growth'] = {name:metrics(x,a) for name,a in dict(
        learned=speak, silent=np.zeros(len(x),bool), always=np.ones(len(x),bool),
        cue=x[:,1].astype(bool), inverted=~speak).items()}
    return tests


if __name__=='__main__':
    data = {}
    for seed in b.SEEDS:
        params,stats = school(seed)
        tests = audit(gate(params))
        data[seed] = dict(school=stats,params={k:v.tolist() for k,v in params.items()},tests=tests)
        print(seed,stats['fixed'],tests['failures'],tests['growth']['learned'],flush=True)
        (HERE/'silence.json').write_text(json.dumps(data,indent=2))

