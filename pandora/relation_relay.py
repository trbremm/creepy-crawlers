"""Pandora offline relation school and independent evaluator for #278."""
import json
import numpy as np
from mendel import chorus
from volumes.relation_relay import develop, Field, Wire


def sample(seed):
    x = np.arange(12)
    coeff = np.indices((12,)*4).reshape(4, -1).T
    worlds = np.unique((coeff @ (x**np.arange(4)[:, None])) % 12, axis=0)
    mystery = np.array([2,1,0,11,10,9,8,7,6,5,4,3])
    others = worlds[(worlds != mystery).any(1)]
    np.random.default_rng(seed).shuffle(others)
    return others[:1296], np.vstack((mystery, others[1296:]))


def examine(tissue, observe):
    field = Field(tissue)
    allowed = np.ones(12, bool)
    allowed[[5,7,9,11]] = False
    asks = []
    while (x := field.focus(allowed)) is not None:
        asks.append(x)
        field.observe(x, observe(x))
    return field, asks


def score(fields, truth):
    got = np.array([f.read() for f in fields])
    return dict(exact=int((got == truth).all(1).sum()), unknown=int((got < 0).any(1).sum()),
                reserved=int((got[:, [5,7,9,11]] == truth[:, [5,7,9,11]]).sum()),
                mystery=got[0].tolist())


def run(seed):
    train, truth = sample(seed)
    links = develop(train)
    out = dict(seed=seed, training=len(train), trials=len(truth), contacts=int(links.sum()))
    pairs = [examine(links, row.__getitem__) for row in truth]
    source = [f for f, _ in pairs]
    out["queries"] = sorted(set(tuple(q) for _, q in pairs))
    out["sender"] = score(source, truth)
    out["no_learning"] = score([examine(np.ones_like(links), r.__getitem__)[0] for r in truth], truth)
    out["contradiction"] = int(examine(links, lambda x: int(x == 2))[0].live.sum())
    # No timing or validity flag is transmitted. An incomplete sender emits silence.
    def encode(fields):
        return np.array([f.emit() if f.focus() is None and (f.live.sum(1)==1).all()
                         else np.zeros(12, bool) for f in fields])
    def decode(bits):
        return [Field(links).receive(b) for b in bits]
    packet = encode(source)
    out["mystery_bits"] = packet[0].astype(int).tolist()
    out["distinct"] = len(np.unique(packet, axis=0))
    out["short"] = score(decode(packet[:, :10]), truth)
    out["direct"] = score(decode(packet), truth)
    wire = Wire(chorus.grow(chorus.write(points=600, seed=seed, arms=["fixed"])))
    first = wire.send(packet, 1)
    assert np.array_equal(first, wire.send(packet, 1, restart=True))
    out["replay"] = True
    out["cut"] = score(decode(wire.send(packet, 1, cut=True)), truth)
    swap = decode(wire.send(np.roll(packet, 1, axis=0), 1))
    out["swap"] = score(swap, truth)
    out["donor"] = score(swap, np.roll(truth, 1, axis=0))["exact"]
    relay = decode(first)
    out["first"] = score(relay, truth)
    second = wire.send(encode(relay), 2)
    end = decode(second)
    out["second"] = score(end, truth)
    out["bit_errors"] = [int((first != packet).sum()), int((second != encode(relay)).sum())]
    return out


if __name__ == "__main__":
    print(json.dumps([run(i) for i in (71,72,73)], indent=2))

