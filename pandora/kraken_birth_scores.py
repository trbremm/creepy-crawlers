"""Independent scoring of measured physical outcomes. Run after all three schools."""
import json
from pathlib import Path
import math
import sys


def report(root):
    def read(name, i=0):
        return json.loads((root / ('birth-' + name) / f'result{i}.json').read_bytes())

    gaps = {2, 4, 8, 11, 24, 27, 31, 33}
    audit = read('audit')
    for i in range(3):
        studies, mixed = read('v1', i), read('mixed', i)
        assert len(mixed['practice']) == 240
        assert all(j < 3 and d not in gaps for j, d, *_ in mixed['practice'])
        assert len(studies) == len(mixed['exams']) == len(audit) == 4
        totals = dict.fromkeys(['choice', 'blind', 'swapped', 'skip', 'look', 'grow'], 0)
        price_best = [dict.fromkeys(range(3), 0) for _ in range(2)]
        print('founder', i)
        for study, exam, check in zip(studies, mixed['exams'], audit):
            h = study['h']
            assert h == exam['h'] == check['h']
            assert len(study['practice']) == 128
            assert all(d not in gaps for d, *_ in study['practice'])
            assert study['orders'] == exam['orders'] == check['orders']
            expected = {(d, s) for d in gaps for s in (-1, 1)}
            assert {(r['d'], r['s']) for r in study['exam']} == expected
            for r in study['exam']:
                target = r['s'] if not h else (1 if math.sin(math.tau*h*r['d']/35) > 0 else -1)
                assert target == r['target']
                for ok, side, duration, at in r['arms']:
                    assert ok == (side == target and duration >= 25 and 0 < at < 80)
            cuts = [0, 0]
            for row in check['rows']:
                for j, (side, duration, at) in enumerate(row['outcomes']):
                    cuts[j] += sum(side == r['target'] and duration >= 25 and 0 < at < 80
                                   for r in study['exam'] if r['d'] == row['d'])
            scores = [sum(r['arms'][a][0] for r in study['exam']) for a in range(5)]
            assert scores == study['scores']
            decisions = []
            for p, policy in enumerate(exam['decisions']):
                cost = round(policy['price'] * 100)
                assert cost == (8, 65)[p]
                a = policy['choice']
                assert len(policy['rows']) == len(study['exam']) == 16
                for r, row in zip(study['exam'], policy['rows']):
                    assert (r['d'], r['s']) == (row['d'], row['s'])
                    assert r['arms'][a] == row['out']
                values = [100 * wins - (cost * 16 if k else 0) for k, wins in enumerate(scores[:3])]
                for k, value in enumerate(values):
                    price_best[p][k] += value
                for key in totals:
                    action = policy.get(key, dict(skip=0, look=1, grow=2).get(key))
                    totals[key] += values[action]
                decisions.append((a, sorted({r['next'] for r in policy['rows']}),
                                  policy['blind'], policy['swapped'], scores[a]))
            print(h, study['orders'][1], scores, cuts, [x['choice'] for x in study['decisions']],
                  decisions, exam['signals'])
        print({k: v / 100 for k, v in totals.items()},
              'best by price', sum(max(p.values()) for p in price_best) / 100)


if __name__ == '__main__':
    report(Path(sys.argv[1]))
