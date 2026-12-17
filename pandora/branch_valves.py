"""Zeta control on the inhibition wiring. Scores come from actual event replay."""
import argparse
from collections import Counter
import json
from pathlib import Path
import random

from mendel.branch_field import grow_relay, relay
from volumes.branch_field import Relay, neighbour
from .branch_school import train, probes, PATHS, QUESTIONS
from .branch_relay import pair, result


def links(net):
    return {(p, t) for p in net.field.tissue for k in range(6)
            if net.permits(p, k, t := neighbour(p, k))}


class Shuffled(Relay):
    """Fixed support and number of links. One independent fair flip per bond."""
    def __init__(self, base, seed):
        super().__init__(base.field, 'valve', 1)
        rng = random.Random(seed)
        self.edges = {(a, b) if rng.getrandbits(1) else (b, a) for a, b in sorted(links(base))}

    def permits(self, site, k, target):
        return (site, target) in self.edges


def loops(net):
    import numpy as np
    from volumes.chorus_loops import factorization
    ids = {x: i for i, x in enumerate(net.field.tissue)}
    matrix = np.zeros((len(ids), len(ids)))
    for a, b in links(net):
        matrix[ids[b], ids[a]] = 1/8
    side = np.array([x[0] < 0 for x in ids])
    return factorization(matrix, side, lengths=6)


def measure(net, paths):
    counts = Counter()
    for q in QUESTIONS.values():
        net.field.settle(q, cut=True)
        for i, path, n in paths:
            events = []
            for p in path:
                events.extend(net.tick((p,)).values())
            counts['single.'+result(events, q[i])] += n
            net.tick(())
            first, second = pair(net, path, 2)
            for label, replies in [('first', first), ('second', second)]:
                counts[label+'.'+result(replies, q[i])] += n
            counts['both'] += n * (first == second == [q[i]])
            net.tick(())
    return counts


def assay(row):
    seed = row['seed']
    paths = list(probes(row))
    nets = {k: grow_relay(relay(k), row['ports']) for k in ('forward', 'valve', 'flip', 'open')}
    for net in nets.values():
        train(row, net.field)
    nets['shuffle'] = Shuffled(nets['valve'], seed)
    old, strict, flipped, shuffled = (links(nets[k]) for k in ('forward', 'valve', 'flip', 'shuffle'))
    assert flipped == {(b, a) for a, b in strict}
    assert len(strict) == len(shuffled) and shuffled <= strict | flipped
    return dict(seed=seed, original=len(old), reciprocal=sum((b, a) in old for a, b in old)//2,
                valves=len(strict), arms={k: measure(v, paths) for k, v in nets.items()},
                zeta={k: loops(nets[k]) for k in ('forward', 'valve', 'flip')}
                if seed in (237, 238, 239) else {})


def report(rows):
    for k in ('original','reciprocal','valves'):
        print(k, sum(r[k] for r in rows))
    for k in rows[0]['arms']:
        print(k, dict(sum((Counter(r['arms'][k]) for r in rows), Counter())))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path)
    args = parser.parse_args()
    rows = [assay(row) for row in json.loads(PATHS.read_bytes())]
    for i in range(0, len(rows), 24):
        report(rows[i:i+24])
    if args.save:
        args.save.write_text('[\n'+',\n'.join(map(json.dumps, rows))+'\n]\n', encoding='utf8')
