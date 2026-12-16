"""Forward mutation and selection in the #105 text hive. No path or optimum input."""
import json
from pathlib import Path
import random

import numpy as np
import dialogue as d

G = d.GENOMES
INDEX = {g:i for i,g in enumerate(G)}
START = INDEX[random.Random(47).choice(G)]
TIMES = (16,64,128,512)
EDITS = [(i,k) for i,a in enumerate(d.ALPHABETS) for k in range(1,len(a))]
ROOT = Path(__file__).parent


def change(g, edit):
    i,k = edit
    return g[:i]+((g[i]+k)%len(d.ALPHABETS[i]),)+g[i+1:]


def transcripts(g):
    return [d.converse(g,d.ROLES,dict(zip(('read '+s for s in d.ROLES),map(str,r))).__getitem__)
            for r in d.organ.CUBE]


def policies():
    train = list(d.cases(d.turn.ROOT,d.turn.TEST))
    fitness = np.array([d.score(d.trials(g),train)['net'] for g in G])
    ids = {}
    code = np.array([ids.setdefault(str(transcripts(g)),len(ids)) for g in G])
    child = np.array([[INDEX[change(g,e)] for e in EDITS] for g in G])
    assert all(len(set(row))==16 for row in child)
    parent = np.arange(len(G))[:,None]
    better = fitness[child]>fitness[parent]
    same = code[child]==code[parent]
    assert np.all(fitness[child][same]==np.broadcast_to(fitness[parent],child.shape)[same])
    rules = dict(strict=better,silent=better|same,ties=fitness[child]>=fitness[parent])
    return fitness,{k:np.where(v,child,parent) for k,v in rules.items()}


def forward(maps,starts):
    rng = np.random.default_rng(10847)
    state = {k:starts.copy() for k in maps}
    snapshots = {}
    focus = []
    for t in range(1,max(TIMES)+1):
        proposal = rng.integers(16,size=len(starts),dtype=np.uint8)
        state = {k:m[state[k],proposal] for k,m in maps.items()}
        focus.append(np.stack([v[:8192] for v in state.values()]).astype(np.int16))
        if t in TIMES:
            snapshots[t] = state
    return snapshots,np.stack(focus)


def discovery(g):
    # Evaluation only. Check both the next question and terminal behaviour.
    for r,(history,answer) in zip(d.organ.CUBE,transcripts(g)):
        if [q for q,_ in history]!=['read index','read '+d.ROLES[1+r[0]]]:
            return False
        if answer!=d.ACTIONS[d.target(r)]:
            return False
    return True


def lineage(path, fitness):
    steps = []
    prev = START
    for t,x in enumerate(path,1):
        if x==prev:
            continue
        i, = [j for j in range(7) if G[x][j]!=G[prev][j]]
        steps.append(dict(t=t,genome=G[x],codon=i,net=float(fitness[x]),
                          silent=transcripts(G[x])==transcripts(G[prev])))
        prev = x
    return steps


def reachable(m,win):
    # Retrospective audit only, after walks are complete.
    seen = win.copy()
    while True:
        new = seen[m].any(1)
        new |= seen
        if np.array_equal(new,seen):
            return seen
        seen = new


def audit(focus,fitness,win):
    # Descriptive only. Replay the same draw stream, without changing selection.
    roots = np.array([g[0] for g in G])
    out = {}
    for k,paths in zip(('strict','silent','ties'),focus.transpose(1,0,2)):
        departure = roots[paths]!=1
        first = paths[departure.argmax(0),np.arange(paths.shape[1])]
        labels = np.where(~departure.any(0),'unchanged',
                 np.where(roots[first]==0,'close',
                 np.where(fitness[first]==fitness[START],'equal question','better question')))
        hits = win[paths[-1]]
        out[k] = {label:[int((labels==label).sum()),int(hits[labels==label].sum())]
                  for label in ('unchanged','close','equal question','better question')}
        if k=='silent':
            j = int(np.flatnonzero(win[first])[0])
            out['direct'] = dict(walk=j,steps=lineage(paths[:,j],fitness))
    return out


def main():
    fitness,maps = policies()
    starts = np.concatenate([np.full(8192,START),np.repeat(np.arange(len(G)),32)])
    snapshots,focus = forward(maps,starts)
    win = np.array([discovery(g) for g in G])
    assert win.sum()==1 and np.all(fitness[win]>fitness[~win].max())
    records = {}
    for i,k in enumerate(maps):
        paths = focus[:,i]
        hits = np.flatnonzero(win[paths[-1]])
        records[k] = dict(first_walk=lineage(paths[:,0],fitness))
        if len(hits):
            j = int(hits[0])
            steps = lineage(paths[:,j],fitness)
            records[k].update(walk=j,first_success=steps)
            if k=='silent':
                first = next(s for s in steps if not s['silent'])
                assert first['codon']==0
                reset = first['genome'][:1]+G[START][1:]
                records[k].update(activation=first,reset=reset,reset_net=float(fitness[INDEX[reset]]))
    (ROOT/'drift_paths.json').write_text(json.dumps(dict(start=G[START],records=records),indent=2))
    test = list(d.cases(d.doubt.ROOT,d.doubt.GROUPS))
    net = np.array([d.score(d.trials(g),test)['net'] for g in G])
    strict = reachable(maps['strict'],win)
    ties = reachable(maps['ties'],win)
    assert (strict.sum(),ties.sum())==(213,1872)
    groups = {'strict_possible':strict,'ties_needed':ties&~strict,'blocked':~ties}
    report = {}
    for k,m in maps.items():
        reachable_k = reachable(m,win)
        final = snapshots[512][k]
        assert np.all(~win[final] | reachable_k[starts])
        def counts(sl):
            return {t:int(win[s[k][sl]].sum()) for t,s in snapshots.items()}
        r = report[k] = dict(reachable=int(reachable_k.sum()),focus=counts(slice(8192)),
                             all=counts(slice(8192,None)),from_nonwinners=counts((np.arange(len(starts))>=8192)&~win[starts]),
                             net_focus=float(net[final[:8192]].mean()),net_all=float(net[final[8192:]].mean()))
        r['groups'] = {name:int(win[final[8192:]][mask[starts[8192:]]].sum()) for name,mask in groups.items()}
        paths = focus[:,list(maps).index(k)]
        gained = fitness[paths] > fitness[START]
        first = paths[gained.argmax(0),np.arange(paths.shape[1])]
        r['improved'] = int(gained.any(0).sum())
        r['direct'] = int(win[first].sum())
        r['ends_asking'] = int((final[:8192]>=INDEX[(2,0,0,0,0,0,0)]).sum())
        if k=='silent':
            reset = np.array([INDEX[g[:1]+G[START][1:]] for g in G])
            r['hits_still_improve_after_reset'] = int((fitness[reset[first[win[paths[-1]]]]]>fitness[START]).sum())
    print(json.dumps(report))
    (ROOT/'drift.json').write_text(json.dumps(report,indent=2))
    (ROOT/'drift_audit.json').write_text(json.dumps(audit(focus,fitness,win),indent=2))


if __name__ == '__main__':
    main()

