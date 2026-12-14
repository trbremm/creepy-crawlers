"""Choose the first command of an informative two-step experiment."""
import json
import numpy as np
from .world import HERE, TABLE, START, SYMBOLS
from .reader import index, features
from .belief import read
from .tracking import worlds


def plans(model):
    # For each hidden state and command pair, predict all four output pairs.
    p = np.array(model["table"])
    h = model["hazard"]
    prev, seen, a, b, x, y = np.indices((5, 3, 4, 4, 2, 2))
    one = p[:, index(prev, a, seen, x)]
    two = p[:, index(a, b, x, y)]
    joint = (one * ((1-h)*two + h*two[::-1])).reshape(2, 5, 3, 16, 4)
    assert np.allclose(joint.sum(-1), 1)
    def entropy(q):
        return -(q*np.log(q)).sum(-1)
    # Grid only for choosing actions. The filter keeps full precision.
    return np.array([entropy((1-r)*joint[0]+r*joint[1])
                     - (1-r)*entropy(joint[0]) - r*entropy(joint[1])
                     for r in np.linspace(0, 1, 101)])


def fresh(seed=20261217, n=1024):
    rng = np.random.default_rng(seed)
    commands, other, spare = rng.integers(4, size=(3, n, 104))
    return commands[:, None], other, spare, rng.integers(40,64,n), rng.integers(2,size=n)


def trial(model, inputs, mode, policy, gain=None, replay=None, lag=None, controller=None, duration=None):
    cmd, other, spare, change, side = inputs
    a = cmd[:, 0].copy()
    if replay is not None:
        a[:] = replay
    n, ticks = a.shape
    h = model["hazard"]
    p = np.array(model["table"])
    delays = np.broadcast_to(-1 if lag is None else lag, n)
    state = np.full((2,n), START)
    last = np.full(n, 4)
    seen = np.full((2,n), 2)
    belief = np.full((2,n), .5)
    views = np.empty((2,n,ticks), int)
    online = np.empty((n,ticks), int)
    for t in range(ticks):
        prior = h + (1-2*h)*belief
        if policy in ("active", "interrupt", "learned"):
            utility = gain[np.rint(100*prior).astype(int), last, seen].sum(0)
            planned = utility.argmax(axis=1)//4
            if policy == "interrupt":
                planned = np.where((belief >= .9).all(0), a[:,t], planned)
            if policy == "learned":
                planned = controller(t, belief, planned, a[:,t])
            a[:,t] = planned
        action = a[:,t]
        early = t < change
        old = action if mode == "keep" else np.where(early, action, spare[:,t])
        new = np.where(early, other[:,t], action) if mode == "switch" else other[:,t]
        wire = np.array([np.where(side,new,old), np.where(side,old,new)])
        state, now = np.moveaxis(TABLE[state, wire], -1, 0)
        if lag is not None:
            present = ~early if duration is None else (~early & (t < change+duration))
            rows = np.flatnonzero(present & (delays >= 0) & (delays <= t))
            views[:,:,t] = now
            now[1-side[rows], rows] = views[side[rows], rows, t-delays[rows]]
        views[:,:,t] = now
        ids = index(last, action, seen, now)
        yes = prior*p[1,ids]
        belief = yes/(yes + (1-prior)*p[0,ids])
        online[:,t] = (belief[0]>=.9).astype(int) + 2*(belief[1]>=.9)
        last, seen = action, now
    assert np.array_equal(online, read(model, a, *views, .9))
    if policy == "static":
        evidence = np.log(p[1]/p[0])
        x, y = (np.cumsum(evidence[features(a, v)], axis=1) >= np.log(9) for v in views)
        online = x.astype(int) + 2*y
    return online, a, views


def summarize(inputs, runs):
    change, side = inputs[-2:]
    n = len(side)
    old, new = side+1, 2-side
    keep, switch, cut = [runs[m][0][np.arange(n)[:,None],change[:,None]+np.arange(41)]
                         for m in ("keep","switch","cut")]
    first = np.argmax(np.column_stack((switch == new[:,None],np.ones(n,bool))),axis=1)+1
    bad = np.flatnonzero((switch[:,31]!=new)|(keep[:,31]!=old)|(cut[:,31:]!=0).any(1))
    def example(i):
        start = change[i]
        return dict(trial=int(i), tick=int(start), initial="LR"[side[i]],
                    commands="".join(SYMBOLS[j] for j in runs["switch"][1][i,start:start+41]),
                    **{k:"".join(".LR?"[j] for j in v[i]) for k,v in
                       zip(("keep","switch","cut"), (keep,switch,cut))})
    return dict(n=n,median=float(np.median(first)), missed=int(sum(first==42)),
                old8=int(sum(switch[:,7]==old)), new8=int(sum(switch[:,7]==new)),
                keep32=int(sum(keep[:,31]==old)), switch32=int(sum(switch[:,31]==new)),
                cut10=int(sum((cut[:,31:]!=0).any(1))), first=example(0),
                failure=example(bad[0]) if len(bad) else None)


def evaluate(m, inputs):
    gain = plans(m)
    result = {}
    saved = {}
    for policy in ("random", "static", "active", "yoked"):
        runs = {}
        for mode in ("keep", "switch", "cut"):
            replay = np.roll(saved[mode],1,axis=0) if policy == "yoked" else None
            runs[mode] = trial(m,inputs,mode,policy,gain,replay)
            if policy == "active":
                saved[mode] = runs[mode][1]
        result[policy] = summarize(inputs,runs)
    _, a, (x, _) = trial(m,inputs,"keep","random")
    copy = read(m,a,x,x,.9)
    assert np.isin(copy,[0,3]).all()
    result["exact_copy_unique"] = int(np.isin(copy,[1,2]).sum())
    return result


if __name__ == "__main__":
    models = json.loads((HERE / "beliefs.json").read_text())
    print(json.dumps({name:{k:evaluate(m,data) for k,m in models.items()}
                      for name,data in (("development",worlds()),("fresh",fresh()))},indent=2))
