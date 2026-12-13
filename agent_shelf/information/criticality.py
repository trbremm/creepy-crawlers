"""Run python -m agent_shelf.information.criticality [--seed 0]."""
import argparse
import json
from itertools import permutations

import numpy as np

from .breadth import CUTS, EDITS, FAMILY, PAIRS, WORLDS, requirement, up

X = 2*((np.arange(8)[:, None] >> np.arange(2, -1, -1)) & 1)-1
I, J = np.array([(a,b) for a,b in PAIRS if a//4 == b//4]).T
MASK = np.array([1 << PAIRS.index(pair) for pair in zip(I,J)])
NEEDS = {f: requirement(f, EDITS["once"]) for f in CUTS}
ALL = (1 << len(PAIRS))-1
METRICS = ("readings", "cuts", "remember", "pause", "fixed", "full")
SCENES = ("clean", "fresh", "angle", "coarse", "weights", "late")


def choices(w):
    # Three ports, one in each pair of sites. Include the unchanged placement.
    routes = np.array(list(permutations((0,2,4))))
    gains = np.array([.50, .75, .90, 1., 1.15, 1.40, 1.75, 2.10])
    a,b = np.nonzero(w)
    cuts = np.repeat(w[None], len(a), axis=0)
    cuts[np.arange(len(a)),a,b] = 0
    for name, matrices, ports, labels in (
        ("route", np.repeat(w[None],6,axis=0), routes, routes.tolist()),
        ("gain", gains[:,None,None]*w, [routes[0]]*len(gains), gains.tolist()),
        ("cut", cuts, [routes[0]]*len(a), np.stack((a,b),1).tolist()),
    ):
        yield name, matrices, np.eye(6)[ports], labels


def responses(w, ports, pulses, delay=3):
    h = np.tanh(pulses.reshape(-1,3) @ ports)
    for _ in range(delay):
        h = np.tanh(h @ w.transpose(0,2,1))
    return h.reshape(len(w),8,-1,6)[...,1::2]


def quantize(h, threshold=.18):
    return (h > threshold).astype(int) - (h < -threshold).astype(int)


def hist(q):
    code = (q+1) @ [1,3,9]
    return (code[...,None] == np.arange(27)).mean(axis=2)


def entropy(p):
    return -(p*np.log2(np.maximum(p,1e-20))).sum(axis=-1)


def loop_score(w, z=1.):
    return -np.log(np.maximum(abs(np.linalg.det(np.eye(6)-z*w)),1e-12))


def conflicts(q):
    p = hist(q)
    return ((p[:,I]*p[:,J]).sum(axis=2)>0) @ MASK


def scores(w, h):
    # Condition on the raw L channel, shared by every design.
    p = hist(quantize(h))
    output = entropy(p.reshape(len(w),2,4,27).mean(axis=2)).mean(axis=1)
    mu, sd = h.mean(axis=2), h.std(axis=2)
    gap = abs(mu[:,I]-mu[:,J])
    spread = sd[:,I]+sd[:,J]
    robust = (gap/(.18+spread)).max(axis=2)
    rho = abs(np.linalg.eigvals(w)).max(axis=1)
    return dict(uniform=np.zeros(len(w)), edge=-abs(rho-1),
                zeta=loop_score(w), offset=loop_score(w,.95),
                entropy=output, info=output-entropy(p).mean(axis=1),
                gap=gap.max(axis=2).min(axis=1), margin=robust.min(axis=1),
                memory=robust[:,(I^J)&2 != 0].min(axis=1))


def evaluate(q, reference):
    conflict = conflicts(q)
    # Fixed nearest clean prototype within the visible half, lowest ID wins ties.
    dist = abs(q[:,:,:,None,:]-reference[:,None,None,:,:]).sum(axis=-1)
    dist += 100*(X[:,None,None,0] != X[None,None,:,0])
    guess = dist.argmin(axis=-1)
    rows = []
    for c, g in zip(conflict,guess):
        ok = up(ALL ^ int(c), NEEDS)
        rows.append([sum(f in ok for f in FAMILY.values()), len(ok),
                     int(FAMILY["remember"] in ok), int(FAMILY["pause"] in ok),
                     (g == np.arange(8)[:,None]).mean(), int(c==0)])
    return np.array(rows)


def winners(values):
    return np.flatnonzero(np.isclose(values, values.max(), rtol=0, atol=1e-10))


def inputs(seed):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(6,6))
    # Exactly three incoming edges per site.
    w[np.arange(6)[:,None],np.argsort(rng.random((6,6)),axis=1)[:,:3]] = 0
    w /= abs(np.linalg.eigvals(w)).max()
    clean = X[:,None,:]
    def noisy(n):
        return clean*rng.uniform(.55,1.45,(8,n,3))
    train = np.concatenate([clean,noisy(8)],axis=1)
    fresh = noisy(16)
    return w, train, fresh, rng


def trial(seed, trace=False):
    w, train, fresh, rng = inputs(seed)
    clean = X[:,None,:]
    angle = np.repeat(clean,16,axis=1).astype(float)
    t = np.arctan2(clean[:,:,2],clean[:,:,1])+rng.uniform(-.45,.45,(8,16))
    angle[:,:,1:] = np.stack((np.cos(t),np.sin(t)),2)*np.sqrt(2)
    drift = rng.uniform(.9,1.1,w.shape)
    result = {}
    for kind, ws, ports, labels in choices(w):
        h = responses(ws,ports,train)
        score = scores(ws,h)
        if kind == "cut":
            score["weak"] = -abs(w[np.nonzero(w)])
        ref = quantize(h[:,:,0])
        f = responses(ws,ports,fresh)
        scenes = (ref[:,:,None], quantize(f), quantize(responses(ws,ports,angle)),
                  quantize(f,.30), quantize(responses(ws*drift,ports,fresh)),
                  quantize(responses(ws,ports,fresh,4)))
        outcomes = np.stack([evaluate(q,ref) for q in scenes],axis=1)
        if trace:
            result[kind] = dict(labels=labels, scores={k:v.tolist() for k,v in score.items()},
                                outcomes=outcomes.tolist(), fresh=scenes[1].tolist())
        else:
            result[kind] = {k:outcomes[winners(v)].mean(axis=0) for k,v in score.items()}
            result[kind]["ceiling"] = outcomes.max(axis=0)
    return result


def summarize(n=128):
    runs = [trial(i) for i in range(n)]
    report = dict(seeds=n, scenes=SCENES, metrics=METRICS)
    for kind, methods in runs[0].items():
        report[kind] = {}
        for method in methods:
            a = np.stack([r[kind][method] for r in runs])
            d = a-np.stack([r[kind]["uniform"] for r in runs])
            report[kind][method] = dict(mean=a.mean(axis=0).round(5).tolist(),
                paired_se=(d.std(axis=0,ddof=1)/np.sqrt(n)).round(5).tolist())
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed",type=int)
    args = parser.parse_args()
    print(json.dumps(summarize() if args.seed is None else trial(args.seed,True)))
