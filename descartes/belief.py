"""Two anonymous regimes per screen. Fit offline, filter causally at runtime."""
import json
import sys
import numpy as np
from .reader import features
from .world import HERE, run


def experience(seed, rate):
    rng = np.random.default_rng(seed)
    a, b = rng.integers(4, size=(2, 512, 96))
    flip = rng.random(a.shape) < rate
    flip[:, 0] = rng.random(len(a)) < .5
    side = flip.cumsum(axis=1) % 2
    x = run(np.where(side, a, b))
    y = run(np.where(side, b, a))
    return np.tile(a, (2, 1)), np.vstack((x, y))


def forward(ids, emission, rate):
    belief = np.empty(ids.shape)
    p = .5
    for t, f in enumerate(ids.T):
        prior = rate + (1 - 2*rate)*p
        yes = prior * emission[1, f]
        no = (1-prior) * emission[0, f]
        p = belief[:, t] = yes / (yes + no)
    return belief


def fit(seed, rate):
    actions, screen = experience(seed, rate)
    ids = features(actions, screen)
    rng = np.random.default_rng(seed + 500)
    emission = rng.uniform(.25, .75, (2, 60, 2))
    emission = (emission / emission.sum(axis=2, keepdims=True)).reshape(2, 120)
    h = .05
    for _ in range(24):
        p = forward(ids, emission, h)
        smooth = p.copy()
        changes = 0.
        for t in range(ids.shape[1]-2, -1, -1):
            prev = p[:, t]
            prior = h + (1-2*h)*prev
            up = smooth[:, t+1] / prior
            down = (1-smooth[:, t+1]) / (1-prior)
            changes += h * ((1-prev)*up + prev*down).sum()
            smooth[:, t] = prev * ((1-h)*up + h*down)
        h = changes / (ids.size - len(ids))
        for state, weights in enumerate((1-smooth, smooth)):
            counts = np.bincount(ids.ravel(), weights.ravel(), minlength=120).reshape(-1, 2) + .5
            emission[state] = (counts / counts.sum(axis=1, keepdims=True)).ravel()
    # Resolve arbitrary state names by variation across command pairs.
    variation = emission.reshape(2, 5, 4, 3, 2)[:, :4, :, :2, 1].var(axis=(1, 2)).mean(axis=1)
    order = np.argsort(variation)
    return dict(hazard=float(h), variation=variation[order].tolist(), table=emission[order].tolist())


def confidence(model, commands, screen):
    return forward(features(commands, screen), np.array(model["table"]), model["hazard"])


def read(model, commands, left, right, threshold=.97):
    l = confidence(model, commands, left)
    r = confidence(model, commands, right)
    return (l >= threshold).astype(int) + 2*(r >= threshold)


def sample(model, inputs, mode, threshold):
    commands, other, spare, change, side = inputs
    a = commands[:, 0]
    early = np.arange(a.shape[1]) < change[:, None]
    old = run(a if mode == "keep" else np.where(early, a, spare))
    new = run(np.where(early, other, a) if mode == "switch" else other)
    left, right = np.where(side[:, None], new, old), np.where(side[:, None], old, new)
    calls = read(model, a, left, right, threshold)
    assert np.array_equal(read(model, a, right, left, threshold), np.array([0,2,1,3])[calls])
    return calls[np.arange(len(a))[:, None], change[:, None]+np.arange(41)]


def metrics(model, inputs, threshold=.97):
    side = inputs[-1]
    old, new = side + 1, 2 - side
    keep, switch, cut = [sample(model, inputs, m, threshold) for m in ("keep", "switch", "cut")]
    first = np.argmax(np.column_stack((switch == new[:, None], np.ones(len(side), bool))), axis=1)+1
    bad = np.flatnonzero((switch[:, 31] != new) | (keep[:, 31] != old) | (cut[:, 31:] != 0).any(1))
    def trace(i):
        return {k: "".join(".LR?"[j] for j in v[i]) for k,v in zip(("keep","switch","cut"),(keep,switch,cut))}
    return dict(n=len(side), hazard=model["hazard"], variation=model["variation"],
                median=float(np.median(first)), missed=int(sum(first==42)),
                old8=int(sum(switch[:,7]==old)), keep32=int(sum(keep[:,31]==old)),
                switch32=int(sum(switch[:,31]==new)), cut10=int(sum((cut[:,31:]!=0).any(1))),
                first=trace(0), failure=[int(bad[0]),trace(bad[0])] if len(bad) else None)


if __name__ == "__main__":
    if sys.argv[1] == "train":
        out = {k:fit(k,.02) for k in (11,29,47)}
    else:
        from .tracking import worlds
        inputs = worlds()
        out = {k:metrics(m,inputs) for k,m in json.loads((HERE/"beliefs.json").read_text()).items()}
    print(json.dumps(out, indent=2))

