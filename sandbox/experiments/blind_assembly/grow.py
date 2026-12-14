"""Run from the repo root. Only the teacher and scorer see true transitions."""
import argparse
import itertools as it
import json
from pathlib import Path
import sys
import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "agent_shelf" / "sprout"))
from sprout import Bud, GENOME, VOCAB, NAMES, COLORS

torch.set_num_threads(1)
D = np.array(list(it.permutations(range(8))), dtype=np.int16)
# 0..7 are the names in the port. Verbs use four other tokens.
names = torch.tensor([VOCAB.index(n) for n in NAMES])
verbs = torch.tensor([VOCAB.index(v) for v in COLORS[:4]])
pairs = torch.tensor(list(it.product(range(8),range(4))))
prefix = torch.stack((names[pairs[:,0]], verbs[pairs[:,1]]), 1)


def school(seed, target):
    torch.manual_seed(seed)
    bud = Bud(GENOME)
    optimizer = torch.optim.AdamW(bud.parameters(), lr=.012)
    for _ in range(120):
        logits = bud(prefix)[:, -1]
        loss = torch.nn.functional.cross_entropy(logits, names[torch.tensor(target.flatten())])
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    return bud.eval().requires_grad_(False)


def transition(bud):
    out = bud(prefix)[:, -1].argmax(-1)
    # A non-name emission invalidates the donor. Never force a choice among names.
    assert torch.isin(out, names).all()
    return (out - names[0]).numpy().reshape(8,4)


def apply(table, rows, x, positions):
    return table[(x,) + tuple(rows[:, i] for i in positions)]


def plans(shelf, depth):
    # Each candidate may ignore verbs but must preserve order.
    for a, ta in shelf.items():
        na = ta.ndim-1
        for b, tb in shelf.items():
            nb = tb.ndim-1
            for pos in it.combinations(range(1, depth+1), na+nb):
                yield (a,b,pos[:na],pos[na:])


def run(shelf, plan, adapters, rows, cut=False):
    a,b,p,q = plan
    msg = apply(shelf[a], rows, rows[:,0], p)
    if cut:
        msg = np.zeros_like(msg)
    return apply(shelf[b], rows, adapters[...,msg], q)


def discover(shelf, pool, ask, rng, active=True):
    # Version space of programs. Sample only to order questions. Eliminate
    # a program iff it gave a wrong answer to an actually labelled example.
    candidates = {p:np.arange(len(D)) for p in plans(shelf,pool.shape[1]-1)}
    log = []
    left = np.arange(len(pool))
    for k in range(24):
        size = sum(map(len,candidates.values()))
        if size < 2:
            break
        if active:
            sample = rng.choice(size, min(1024,size), replace=False)
            votes = []
            for p, ids in candidates.items():
                idx = sample[(sample>=0)&(sample<len(ids))]
                if len(idx):
                    votes.append(run(shelf,p,D[ids[idx]],pool[left]))
                sample -= len(ids)
            answers = np.concatenate(votes)
            impurity = sum(((answers==i).sum(0))**2 for i in range(8))
            pick = impurity.argmin()
        else:
            pick = 0
        row = pool[left[pick]:left[pick]+1]
        left = np.delete(left,pick)
        y = int(ask(row)[0])
        old = candidates
        candidates = {}
        for p, ids in old.items():
            pred = run(shelf,p,D[ids],row)[:,0]
            kept = ids[pred==y]
            if len(kept):
                candidates[p] = kept
        log.append(dict(row=row[0].tolist(), answer=y, remaining=sum(map(len,candidates.values())),
                        orders=len(candidates)))
    if not candidates:
        return None, log
    p = next(iter(candidates))
    return (p,D[candidates[p][0]]),log


def score(shelf, winner, cases, y):
    p,d = winner
    def hits(z):
        return int((z==y).sum())
    x = cases[:,0]
    single = max(hits(apply(t,cases,x,pos)) for t in shelf.values()
                 for pos in it.combinations(range(1,cases.shape[1]), t.ndim-1))
    return dict(n=len(y), hits=hits(run(shelf,p,d,cases)), best_single=single,
                cut=hits(run(shelf,p,d,cases,True)),
                shift=hits(run(shelf,p,np.roll(d,1),cases)),
                identity=hits(run(shelf,p,np.arange(8),cases)))


def experiment(seed, folder):
    rng = np.random.default_rng(seed)
    teacher = {c:np.stack([rng.permutation(8) for _ in range(4)],1) for c in 'ABCD'}
    buds = {c:school(100*seed+i,t) for i,(c,t) in enumerate(teacher.items())}
    shelf = {c:transition(m) for c,m in buds.items()}
    result = dict(seed=seed, original={c:int((t==teacher[c]).sum()) for c,t in shelf.items()})
    order = rng.permutation(list('ABCD')).tolist()
    rounds = []
    for depth in (2,3):
        if depth==2:
            target = (order[0],order[1],(1,),(2,))
        elif rng.integers(2):
            target = ('E',order[2],(1,2),(3,))
        else:
            target = (order[2],'E',(1,),(2,3))
        key = rng.permutation(8)
        def ask(rows):
            return run(teacher,target,key,rows)
        grid = np.array(list(it.product(range(8), *[range(4)]*depth)))
        pool,test = np.split(rng.permutation(grid),2)
        winner,log = discover(shelf,pool,ask,rng)
        passive,random_log = discover(shelf,pool,ask,rng,False)
        labels = ask(test)
        report = dict(target=target,key=key.tolist(),log=log,passive=random_log,
                      passive_hits=score(shelf,passive,test,labels)['hits'] if passive else None)
        rounds.append(report)
        if winner is None:
            break
        p,d = winner
        report.update(plan=p,dictionary=d.tolist(),**score(shelf,winner,test,labels))
        seen = np.array([e['row'] for e in log])
        nearest = (test[:,None,:]!=seen).sum(-1).argmin(1)
        report['memory'] = int((np.array([e['answer'] for e in log])[nearest]==labels).sum())
        if depth==3:
            stripped = {k:v for k,v in shelf.items() if k!='E'}
            rival,trial = discover(stripped,pool,ask,rng)
            report['without_compound'] = trial
            report['rival_hits'] = score(stripped,rival,test,labels)['hits'] if rival else None
            # A stronger no-growth rival. Best possible pair of simple donors,
            # even if allowed to choose a dictionary on test answers.
            best = 0
            for a,b,u,v in plans(stripped,3):
                msg = apply(stripped[a],test,test[:,0],u)
                counts = np.zeros((8,8),dtype=int)
                for j in range(8):
                    good = apply(stripped[b],test,j,v)==labels
                    counts[:,j] = np.bincount(msg[good],minlength=8)
                best = max(best,int(counts.max(axis=1).sum()))
            report['oracle_pair_upper_bound'] = best
        shots = run(shelf,p,d,test)
        change = run(shelf,p,np.roll(d,1),test)
        i = int(np.argmax((shots==labels)&(change!=labels)))
        report['case'] = dict(row=test[i].tolist(), answer=int(labels[i]), shifted=int(change[i]))
        shape = (8,)+(4,)*depth
        teacher['EF'[depth-2]] = ask(grid).reshape(shape)
        shelf['EF'[depth-2]] = run(shelf,p,d,grid).reshape(shape)
    result['rounds'] = rounds
    result['retained'] = {c:int((transition(m)==shelf[c]).sum()) for c,m in buds.items()}
    torch.save({c:m.state_dict() for c,m in buds.items()},folder/f'{seed}.pt')
    (folder/f'{seed}.json').write_text(json.dumps(result,indent=2))
    print(seed,result['original'],flush=True)
    for r in rounds:
        print({k:v for k,v in r.items() if k not in ('log','passive','without_compound')},
              'labels',len(r['log']),len(r['passive']),flush=True)


def replay(seed, folder, words):
    data = json.loads((folder/f'{seed}.json').read_text())
    buds = {}
    for c,state in torch.load(folder/f'{seed}.pt',map_location='cpu',weights_only=True).items():
        bud = Bud(GENOME)
        bud.load_state_dict(state)
        buds[c] = bud.eval().requires_grad_(False)
    r = data['rounds'][-1]
    row = words or r['case']['row']
    print('input',row,'saved example',r['case'])
    def fire(c,x,ops,shift):
        if c in buds:
            v, = ops
            idx = buds[c](torch.tensor([[names[x],verbs[v]]]))[0,-1].argmax().item()
            print(c,NAMES[x],COLORS[v],'->',VOCAB[idx])
            return NAMES.index(VOCAB[idx])
        cfg = data['rounds']['EF'.index(c)]
        a,b,u,v = cfg['plan']
        raw = fire(a,x,[ops[i-1] for i in u],shift)
        wired = cfg['dictionary'][(raw-int(c==shift))%8]
        print('join',c,NAMES[raw],'->',NAMES[wired])
        return fire(b,wired,[ops[i-1] for i in v],shift)
    for shift in ('none','F','E'):
        print('shift',shift)
        print('answer',fire('F',row[0],row[1:],shift))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--train',type=Path)
    parser.add_argument('--play',type=int,nargs='+')
    args = parser.parse_args()
    if args.train:
        args.train.mkdir(exist_ok=False)
        for seed in (11,29,47):
            experiment(seed,args.train)
    elif args.play:
        replay(args.play[0],HERE/'frozen',args.play[1:])
    else:
        parser.print_help()
