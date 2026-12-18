"""Independent offline accounting. Only consume completed physical forks."""
from pathlib import Path
import json
import random


def held(target, arm):
    return int(arm[0] == target and arm[1] >= 25)


def schedule(block, donor, seed):
    # The donor sees the same distribution in a different order.
    order = list(range(16))
    random.Random(seed).shuffle(order)
    n = sum(r['ask'] for r in block)
    regular = {order[k * 16 // n] for k in range(n)}
    priority = sorted(order, key=lambda j: not donor[j]['ask'])
    # Transfer the donor's actual buys in its own order, truncate/fill to budget.
    positions = {order.index(j) for j in priority[:n]}
    for j, r in enumerate(block):
        assert r['bits'] == j
        assert r['ask'] == (r['loads'][1] > r['loads'][0])
        for key in ('paid', 'skip'):
            assert r[key][3] == 1 - held(r['target'], r[key]) + (key == 'paid') * r['fee']
        yield dict(live=r['ask'], never=False, always=True, cheap=r['fee'] < .5,
                   regular=j in regular, donor=j in positions, deaf=r['ask'], reverse=r['ask'])


def report(folder, transfer=False):
    exams = [json.loads((folder / f'exam{i}.json').read_bytes()) for i in range(3)]
    result = dict(peaks=[e['peak'] for e in exams],
                  common=[x[1][-1][1] for x in exams[0]['common']])
    if transfer:
        prefix = 'smooth' if transfer == 'slow' else 'transfer'
        exams = [json.loads((folder / f'{prefix}{i}.json').read_bytes()) for i in range(3)]
    for offset in ((1 if transfer == 'slow' else -2,) if transfer else (0, 2)):
        def panel(i, sham=False):
            rows = [r for r in exams[i]['rows'] if r['shift'] == offset and r['sham'] == sham]
            assert len(rows) == 32
            return rows

        if not transfer:
            arms = {k: 0 for k in ['live', 'fixed', 'swap', 'cut', 'dormant']}
            for i, e in enumerate(exams):
                for j, row in enumerate(panel(i)[:8]):
                    arms['live'] += held(row['target'], row['paid'])
                    for k, entries in e['arms'].items():
                        target, *reach = entries[8 * (offset // 2) + j]
                        assert row['target'] == target
                        arms[k] += held(target, reach)
            result[f'arms{offset}'] = arms
        for sham in (False, True):
            scores = {}
            by_pupil = []
            for i in range(3):
                counts = []
                for start in (0, 16):
                    rows = panel(i, sham)[start:start+16]
                    donor = panel((i+1) % 3, sham)[start:start+16]
                    counts.append([sum(r['ask'] for r in rows if ((r['bits'] ^ (r['bits'] >> 1)) & 1) == c)
                                   for c in (0, 1)])
                    for j, choices in enumerate(schedule(rows, donor, 71101 + 2*i + start//16)):
                        r = rows[j]
                        for name, ask in choices.items():
                            s = scores.setdefault(name, dict(first=0, sustained=0, low=0, high=0))
                            arm = r['skip']
                            if ask:
                                s['high' if start else 'low'] += 1
                                if name == 'reverse':
                                    arm = rows[j ^ (8 if sham else 4)]['paid']
                                elif name != 'deaf':
                                    arm = r['paid']
                            s['first'] += int(arm[0] == r['target'])
                            s['sustained'] += held(r['target'], arm)
                by_pupil.append(counts)
            for name, s in scores.items():
                s['loss'] = round(96 - s['sustained'] + .05*s['low'] + .65*s['high'], 2)
                if name in ('regular', 'donor', 'reverse', 'deaf'):
                    assert all(s[k] == scores['live'][k] for k in ('low', 'high'))
            result[('sham' if sham else 'useful') + str(offset)] = dict(scores=scores, buys=by_pupil)
    (folder / (prefix + '.json' if transfer else 'summary.json')).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
    return result


if __name__ == '__main__':
    import sys
    report(Path(sys.argv[1]))
