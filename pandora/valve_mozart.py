"""Fixed-path timing assay for lab 217. Only coordinates enter Relay.tick."""
from collections import Counter, defaultdict
import json
from pathlib import Path

from mendel.branch_field import grow_relay, relay
from .branch_school import PATHS, QUESTIONS, probes, train
from .branch_relay import result


def trace(net, path, step, gap):
    events = [[], []]
    for tick in range(step * (len(path) - 1) + gap + 1):
        active = {}
        for pulse, age in enumerate((tick, tick - gap)):
            if 0 <= age < step * len(path) and age % step == 0:
                site = path[age // step]
                assert site not in active
                active[site] = pulse
        for site, value in net.tick(active.keys()).items():
            events[active[site]].append((tick, value))
    for _ in range(len(net.pending)):
        net.tick(())
    return events


def measure(row):
    counts = defaultdict(Counter)
    paths = list(probes(row))
    field = train(row)
    for route in ('valve', 'flip', 'forward'):
        nets = [grow_relay(relay(route, lag), row['ports']) for lag in (1, 2)]
        for net in nets:
            net.field = field
        for q in QUESTIONS.values():
            field.settle(q, cut=True)
            for i, path, n in paths:
                base = {}
                for step in (1, 2):
                    for lag, net in enumerate(nets, 1):
                        for gap in (*range(1, 9), 68):
                            a, b = trace(net, path, step, gap)
                            if step == lag == 1:
                                base[gap] = (a, b)
                            if step == lag == 2 and gap // 2 in base and gap % 2 == 0:
                                assert [a, b] == [[(2*t, v) for t, v in seq]
                                                  for seq in base[gap // 2]]
                            if gap == 68:
                                assert b == [(t + gap, v) for t, v in a]
                            c = counts[f'{route}/{step}/{lag}/{gap}']
                            for label, seq in [('first', a), ('second', b)]:
                                c[label + '.' + result([v for _, v in seq], q[i])] += n
                            merged = bool({t for t, _ in a} & {t for t, _ in b})
                            c['shared_tick'] += n * merged
                            if len(a) == len(b) == 1 and a[0][1] == b[0][1] == q[i]:
                                c['both'] += n
                                c['both_shared_tick'] += n * merged
    return counts


if __name__ == '__main__':
    rows = {r['seed']: measure(r) for r in json.loads(PATHS.read_bytes())
            if 237 <= r['seed'] <= 260}
    assert len(rows) == 24
    for key in rows[237]:
        total = sum((row[key] for row in rows.values()), Counter())
        assert sum(total['second.' + k] for k in ('right', 'wrong', 'silent', 'multiple')) == 36864
        print(key, *(total[k] for k in ('both', 'second.multiple', 'second.silent',
                                        'second.wrong', 'shared_tick', 'both_shared_tick')))
    Path('valve_mozart.json').write_text(json.dumps(rows, sort_keys=True).replace(
        '}, "', '},\n"') + '\n', encoding='utf8')
