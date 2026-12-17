"""Cold motor discrimination in naive descendants. No score enters development."""
from copy import copy
import json
import numpy as np
import torch
from .bud_life import Growing, Unary, anatomy, births, inputs, birth, FAMILIES

PARENTS = ['P', 'M', 'N']
CHILDREN = ['PP', 'MM', 'PM', 'MP', 'NN', 'PN', 'MN', 'NP', 'NM', 'reset']
BLOCKS = 16


def field(c, K, F, seed, cards=None):
    if cards is None:
        lengths, bends = births(c)
        lengths = lengths[:FAMILIES, 0].repeat(3, axis=0)
        bends = bends[:FAMILIES, 0].repeat(3, axis=0)
    else:
        # Use the project receiver on each pair of inherited fields.
        ls, zs = [], []
        for label in CHILDREN:
            reset = label == 'reset'
            pairs = [[row['N'] if reset else row[k] for k in ('NN' if reset else label)]
                     for row in cards]
            l, z = birth(c, 1, ['neither' if reset else 'swapped'], pairs)
            ls.append(l[::2])
            zs.append(z[::2])
        lengths = np.stack(ls, 1).reshape(-1, 2)
        bends = np.stack(zs, 1).reshape(-1, len(K))
    return Growing(c, K, F, seed, lengths, bends, ['both'] * len(lengths))


def readout(h, location, probe=91270):
    # Fresh fast state on every challenge. wave and pull assign new strain
    # and pressure. No breathe, learn or return path from the reader.
    trials = []
    for base in inputs(probe, 4, True):
        pair = []
        for sign in (1, -1):
            z = copy(h)
            z.cold()
            x = torch.tensor(base[:24] * [1, sign], dtype=torch.float32)
            if location:
                amplitude = x.norm(dim=1) * x[:, 0].sign()
                x.zero_()
                x[:, int(sign < 0)] = amplitude
            trace = []
            for t in range(40):
                z.wave(x[t] if t < 24 else torch.zeros(2))
                trace.append(z.pull(z.c.board['body']['drive']))
            pair.append(torch.stack(trace).square().mean(0).sqrt())
        trials.append(torch.stack(pair, 1))
    return torch.stack(trials, 1)


def develop(h, labels, schedule, noise_seed, axis=0, location=False, probe=91270, train=False, stop=None):
    rng = np.random.default_rng(noise_seed)
    checkpoints = {}
    dose = torch.full((h.B,), .1)
    blocks = 8 if location else BLOCKS
    for block in range(blocks+1):
        if block in (0, blocks//2, blocks):
            pulls = readout(h, location, probe).reshape(FAMILIES, len(labels), 4, 2)
            assert torch.isfinite(pulls).all()
            checkpoints[h.t] = dict(rms=pulls.tolist(), buds=h.count.tolist())
        if block == blocks or block == stop:
            break
        base = schedule[block]
        neutral = np.zeros_like(base)
        neutral[:, axis] = rng.choice([-1, 1], len(base))*np.linalg.norm(base, axis=1)
        waves = {'P': base, 'M': base*[1,-1], 'N': neutral}
        if location:
            amplitude = np.linalg.norm(base, axis=1, keepdims=True)
            signed = amplitude * np.sign(base[:, :1])
            neutral = rng.choice([-1, 1], base.shape)*amplitude/np.sqrt(2)
            waves = {'P': signed*[1,0], 'M': signed*[0,1], 'N': neutral}
        batch = np.stack([waves.get(k, neutral) for k in labels], axis=1)
        assert np.allclose((batch**2).sum(2), (base**2).sum(1)[:, None])
        if train:
            # PP and MM are exposed. Other siblings remain neutral.
            batch[:, 0] = waves['P']
            batch[:, 1] = waves['M']
        elif labels == CHILDREN:
            if location:
                assert (batch != 0).all()
            else:
                assert not batch[:,:,1-axis].any()
        for x in torch.tensor(batch, dtype=torch.float32):
            h.wave(x.repeat(FAMILIES, 1))
            h.breathe()
            h.learn(dose)
    return dict(labels=labels, ages=checkpoints, denied=h.denied.tolist())


def experiment(location=False):
    K, F, _, _ = anatomy()
    c = Unary(F)
    schedule = list(inputs(8101, BLOCKS, False))
    h = field(c, K, F, 4050)
    result = dict(parents=develop(h, PARENTS, schedule, 2700, location=location))
    cards = []
    for f in range(FAMILIES):
        row = {}
        for j, label in enumerate(PARENTS):
            i = f*3+j
            row[label] = dict(strand=c.write(h.lengths[i].tolist()),
                              seed=(.2*h.bend[i, h.docks]).tolist())
        cards.append(row)
    result['cards'] = cards
    for seed, axis in [(4051, 0), (4052, 1), (4053, 0)]:
        child = field(c, K, F, seed, cards)
        result[str(seed)] = develop(child, CHILDREN, schedule, seed+100, axis, location)
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--location", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    with torch.no_grad():
        print(json.dumps(experiment(args.location), allow_nan=False))
