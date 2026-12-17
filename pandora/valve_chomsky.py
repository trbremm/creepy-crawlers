"""Matched delayed copy and independent launch. Offline supplied transport."""
import json
from collections import Counter

from mendel.branch_field import grow_relay, relay
from .branch_school import PATHS, QUESTIONS, probes, train
from .branch_relay import result


def replay(net, path, after, birth):
    # The second path starts at 2 in either case. A copy retains its source bit.
    before = QUESTIONS['AB']
    stamp = (before if birth == 0 else after)[1]
    assert not any(net.pending)
    history, second = [], []
    for t in range(len(path) + 2):
        question = before if t < 2 else after
        net.field.settle(question, cut=True)
        sites = {path[t-d]: d for d in (0, 2) if 0 <= t-d < len(path)}
        events = net.tick(sites.keys())
        history.append((question, tuple(sites), tuple(events.items()), tuple(map(frozenset, net.pending))))
        second.extend(v for p, v in events.items() if sites[p] == 2)
    net.tick(())
    return history, second, stamp


def main():
    for name in ('AD', 'AB'):
        q = QUESTIONS[name]
        counts = Counter()
        witness = None
        for row in json.loads(PATHS.read_bytes()):
            if not 237 <= row['seed'] <= 239:
                continue
            net = grow_relay(relay('valve'), row['ports'])
            train(row, net.field)
            for i, path, n in probes(row):
                old, echo, a = replay(net, path, q, 0)
                new, renewal, b = replay(net, path, q, 2)
                assert old == new and echo == renewal
                counts['matched'] += n
                counts[result(renewal, q[i])] += n
                counts['bare_joint'] += n * (not echo and renewal == [q[i]])
                counts['stamp_distinct'] += n * (a != b)
                for label, x, y in [('stamp', a, b), ('swap', b, a)]:
                    passed = echo if x == q[1] else []
                    fresh = renewal if y == q[1] else []
                    counts[label+'_joint'] += n * (not passed and fresh == [q[i]])
                if witness is None and i == 1 and renewal == [q[i]]:
                    witness = dict(seed=row['seed'], port=i, path=path, stamps=[a,b],
                                   replies=[echo,renewal], ticks=[
                                       t for t, (_, _, events, _) in enumerate(old)
                                       if t >= 2 and path[t-2] in dict(events)])
        assert counts['matched'] == 1536 and witness
        print(json.dumps(dict(after=name, counts=counts, witness=witness)))


if __name__ == '__main__':
    main()
