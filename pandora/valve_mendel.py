"""Directional history intervention on branch relay checkpoints, lab 217."""
from collections import Counter
import json

from mendel.branch_field import grow_relay, relay
from volumes.branch_field import neighbour, Relay
from .branch_school import train, probes, PATHS, QUESTIONS
from .branch_relay import pair
from .branch_valves import links, Shuffled


def history(row, base, route, epochs):
    net = grow_relay(relay(route), row['ports'])
    f, r = epochs.count('F'), epochs.count('R')
    for p, cell in base.tissue.items():
        # Reversing each walk preserves visits with its source tag clamped.
        # Its outgoing steps become the transpose of the learned traffic.
        counts = []
        for k in range(6):
            other = base.tissue.get(neighbour(p, k))
            incoming = other[4+(k ^ 1)] if other else 0
            counts.append(f*cell[4+k] + r*incoming)
        net.field.tissue[p] = [len(epochs)*x for x in cell[:4]] + counts
    restored = Relay.restore(net.checkpoint())
    assert restored.checkpoint() == net.checkpoint()
    return restored


def score(net, paths):
    out = Counter()
    for q in QUESTIONS.values():
        net.field.settle(q, cut=True)
        for i, path, n, novel in paths:
            for d, walk in [('F', path), ('R', path[::-1])]:
                a, b = pair(net, walk, 2)
                net.tick(())
                for suffix in (('', '_new') if novel else ('',)):
                    prefix = d + suffix
                    out[prefix + '_n'] += n
                    out[prefix + '_both'] += n*(a == b == [q[i]])
                    out[prefix + '_silent2'] += n*(not b)
    return dict(out)


def assay(row):
    base = train(row)
    seen = [{row['walks'][key] for key in row['order'][128*i:128*i+128]}
            for i in range(4)]
    paths = []
    for i, path, n in probes(row):
        steps = ''.join(str(next(k for k in range(6) if neighbour(a, k) == b))
                        for a, b in zip(path, path[1:]))
        paths.append((i, path, n, steps not in seen[i]))
    arms = {}
    for h in ('F', 'R', 'FR', 'FRR', 'RFF', 'RRR', 'FFF'):
        valve = history(row, base, 'valve', h)
        ordinary = history(row, base, 'forward', h)
        assert ordinary.field.tissue == valve.field.tissue
        nets = {'valve': valve, 'ordinary': ordinary}
        if h in ('F', 'R', 'FRR', 'RFF'):
            nets['shuffle'] = Shuffled(valve, row['seed'])
            assert len(links(nets['shuffle'])) == len(links(valve))
        arms[h] = {key: dict(edges=len(links(net)), **score(net, paths))
                   for key, net in nets.items()}
    return dict(seed=row['seed'], arms=arms)


if __name__ == '__main__':
    rows = [assay(row) for row in json.loads(PATHS.read_bytes())
            if 237 <= row['seed'] <= 240]
    print(json.dumps(rows, indent=2))
