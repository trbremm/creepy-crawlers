"""Fresh, disjoint schools. All scheduling uses calibration data only."""
import json
import numpy as np
from .relation_relay import sample, examine, score, Field, Wire, develop, chorus


def schools(train):
    n = train.shape[1]
    sites = n*np.arange(n)+train
    edges = (sites[:, :, None]*n**2+sites[:, None, :]).reshape(len(train), -1)
    used = np.zeros(len(train), bool)
    for _ in range(3):
        seen = np.zeros(n**4, bool)
        take = []
        while True:
            gains = (~seen[edges]).sum(1)
            gains[used] = 0
            i = gains.argmax()
            if not gains[i]:
                break
            used[i] = True
            seen[edges[i]] = True
            take.append(int(i))
        yield take


def trial(seed):
    train, truth = sample(seed)
    rng = np.random.default_rng([seed, 278])
    x = np.arange(12)
    visible = [0,1,2,3,4,6,8,10]
    x[visible] = rng.permutation(visible)
    y = rng.permutation(12)
    train, truth = y[train[:, x]], y[truth[:, x]]
    picks = list(schools(train))
    lengths = [len(p) for p in picks]
    assert len(set(sum(picks, []))) == sum(lengths)
    random = np.split(rng.permutation(len(train)), np.cumsum(lengths))[:3]
    wires = [Wire(chorus.grow(chorus.write(points=600, seed=s, arms=["fixed"])))
             for s in (seed, seed+100)]

    def run(groups):
        fields = [develop(train[g]) for g in groups]
        pairs = [examine(fields[0], row.__getitem__) for row in truth]
        senders = [f for f, _ in pairs]
        stages = [senders]
        records = []
        for hop, wire in enumerate(wires):
            # An unresolved sender produces a fixed zero word. Count as a failure
            # even if a later decoding happens to match.
            packet = np.zeros((len(senders),12), bool)
            for i, f in enumerate(senders):
                if (f.live.sum(1) == 1).all():
                    packet[i] = f.emit()
            received = wire.send(packet, hop+1)
            senders = [Field(fields[hop+1]).receive(b) for b in received]
            stages.append(senders)
            records.append(dict(bit_errors=int((received != packet).sum()),
                                distinct=len(np.unique(packet, axis=0))))
        preserved = sum(all(np.array_equal(f.read(), r) for f in fs)
                        for fs,r in zip(zip(*stages), truth))
        return dict(contacts=[int(f.sum()) for f in fields],
                    queries=sorted(set(tuple(q) for _, q in pairs)),
                    counts=[score(fs, truth) for fs in stages], wires=records,
                    preserved=preserved,
                    unpermuted_mystery=np.argsort(y)[senders[0].read()][np.argsort(x)].tolist()
                    if (senders[0].read() >= 0).all() else None)

    return dict(seed=seed, sizes=lengths, x=x.tolist(), y=y.tolist(), trials=len(truth),
                coverage=run(picks), random=run(random))


if __name__ == "__main__":
    print(json.dumps([trial(s) for s in (74,75,76)], indent=2))
