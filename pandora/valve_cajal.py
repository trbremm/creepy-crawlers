"""One preselected edge per board, with a forward deletion control."""
from collections import Counter
import json

from mendel.branch_field import grow_relay, relay
from volumes.branch_field import Relay, neighbour
from .branch_school import PATHS, QUESTIONS, probes, train
from .branch_relay import pair, result
from .branch_valves import links


class Fixed(Relay):
    def __init__(self, field, edges):
        super().__init__(field, 'forward', 1)
        self.edges = edges

    def permits(self, site, k, target):
        return (site, target) in self.edges


def assay(row):
    strict = grow_relay(relay('valve'), row['ports'])
    field = train(row, strict.field)
    ordinary = Relay(field, 'forward', 1)
    s, o = links(strict), links(ordinary)
    live = set(field.tissue)
    for q in QUESTIONS.values():
        field.settle(q, cut=True)
        live &= {p for p in field.tissue if field.current(p)}
    traffic = {(a, b): field.tissue[a][4+k] for a in live for k in range(6)
               if (b := neighbour(a, k)) in live and (a, b) in s and (b, a) not in o}
    edge = min(traffic, key=lambda e: (-traffic[e], e))
    back = edge[::-1]
    assert edge in o
    nets = dict(strict=strict, cut=Fixed(field, s-{edge}),
                flip=Fixed(field, (s-{edge}) | {back}),
                ordinary=Fixed(field, o), ordinary_flip=Fixed(field, (o-{edge}) | {back}))
    counts = Counter()
    for q in QUESTIONS.values():
        field.settle(q, cut=True)
        for i, path, n in probes(row):
            scores = {}
            used = edge in zip(path, path[1:])
            counts['used'] += n * used
            for name, net in nets.items():
                replies = pair(net, path, 2)
                net.tick(())
                scores[name] = tuple(result(r, q[i]) for r in replies)
                counts[name] += n * (scores[name] == ('right', 'right'))
            for a, b in [('strict', 'flip'), ('strict', 'cut'), ('cut', 'flip'),
                         ('strict', 'ordinary'), ('flip', 'ordinary_flip')]:
                for j, (x, y) in enumerate(zip(scores[a], scores[b]), 1):
                    if x != y:
                        counts[f'{a}>{b}.{j}.{x}>{y}'] += n
                if scores[a] != scores[b] and not used:
                    counts[f'{a}>{b}.off_path'] += n
            counts['pairs'] += n
    return dict(seed=row['seed'], edge=edge, training=traffic[edge], counts=counts)


if __name__ == '__main__':
    rows = [assay(r) for r in json.loads(PATHS.read_bytes()) if 237 <= r['seed'] <= 260]
    total = sum((r['counts'] for r in rows), Counter())
    assert len(rows) == 24 and total['strict'] == 36113 and total['pairs'] == 36864
    print(json.dumps(dict(total=total, boards=rows), indent=2))

