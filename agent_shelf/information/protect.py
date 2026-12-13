"""Three successive cuts. Run python -m agent_shelf.information.protect."""
import json

import numpy as np

from .breadth import FAMILY, up
from .criticality import (ALL, NEEDS, X, choices, conflicts, evaluate, inputs, loop_score,
                          quantize, responses, scores)

RULES = ("weak", "stable_zeta", "info3", "both", "guard")
READINGS = {f: NEEDS[f] for f in FAMILY.values()}


def prune(w, train, rule):
    path = []
    for _ in range(3):
        _, cuts, ports, labels = list(choices(w))[-1]
        matrices = np.concatenate((w[None],cuts))
        if rule == "weak":
            rank = -abs(w[np.nonzero(w)])
        elif rule == "stable_zeta":
            z = loop_score(matrices)
            rank = -abs(z[1:]-z[0])
        else:
            rank = np.zeros(len(cuts))
            for delay in ([3] if rule == "info3" else [3,4]):
                h = responses(matrices,ports[:1],train,delay)
                rank += scores(matrices,h)["info"][1:]
                if rule == "guard":
                    c = conflicts(quantize(h))
                    rank[(c[1:] & ~c[0]) != 0] = -np.inf
        if not np.isfinite(rank).any():
            break
        j = rank.argmax()
        path.append(labels[j])
        w = cuts[j]
    return w, path


def test_seed(seed):
    w, train, fresh, _ = inputs(seed)
    edits = [prune(w,train,rule) for rule in RULES]
    ws = np.stack([w]+[v for v,_ in edits])
    ports = np.eye(6)[[0,2,4]][None]
    paths = [path for _,path in edits]
    data = {}
    for d in (3,4):
        q = quantize(responses(ws,ports,fresh,d))
        ref = quantize(responses(ws,ports,X[:,None],d))[:,:,0]
        if d == 3:
            frozen = ref
        ok = [set(up(ALL^int(c),READINGS)) for c in conflicts(q)]
        data[d] = np.array([[len(s),len(ok[0]-s),int(bool(ok[0]-s)),
                             len(s-ok[0])] for s in ok])
    reader = [evaluate(q[:1],p[:1])[0,4] for p in (frozen,ref)]
    return paths, np.stack(list(data.values()),axis=1), reader


def report():
    paths, results, reader = zip(*(test_seed(s) for s in range(128,256)))
    complete = np.array([len(p[-1])==3 for p in paths])
    a = np.stack(results)
    delta = a[:,-1]-a[:,-2]
    return dict(order=("uncut",)+RULES, delays=[3,4],
                metrics=["breadth","lost","any_loss","added"],
                completed=int(complete.sum()), cuts=np.bincount([len(p[-1]) for p in paths]).tolist(),
                all_seeds=a.mean(axis=0).tolist(),
                matched=a[complete].mean(axis=0).tolist(),
                guard_minus_both_se=(delta.std(axis=0,ddof=1)/np.sqrt(len(a))).tolist(),
                frozen_refit=np.mean(reader,axis=0).tolist())


if __name__ == "__main__":
    print(json.dumps(report(),indent=2))
