"""Summarize the saved #440 counters, keeping repeated density draws separate."""
from collections import Counter
import json
from pathlib import Path


def summarize(rows):
    for m in (.5, 1, 2, 3):
        group = [r for r in rows if r['density'] == m]
        assert [r['seed'] for r in group] == [11, 29, 47]
        print('density', m)
        for r in group:
            geo = r['geometry']
            assert geo['empty']['outputs'] == 0 and geo['single']['runs'] == [[15, 17]]
            for pattern in ('alternating', 'grouped'):
                assert geo[pattern]['exact'] and geo[pattern]['inputs'] == 12
            print('first stable gap', 1+max(i for i in range(1, 17) if not geo[str(i)]['exact']))
        totals = Counter()
        for arm in ('easy', 'hard'):
            for level in (0, 1):
                prefix = f'{arm}/{level}/'
                c = sum((Counter(v) for r in group for k, v in r['taps'].items()
                         if k.startswith(prefix) and k != prefix+'0'), Counter())
                q = sum((Counter(r['taps'][prefix+'0']) for r in group), Counter())
                assert c['rows'] == 252 and q['rows'] == 36
                print(prefix, 'hand, ear, stretch', c['hand'], c['ear'], c['stretch'],
                      'quiet trials', q['hand'], q['ear'], q['stretch'])
                totals.update(c)
        print('caught/inputs, quiet/away', totals['caught'], totals['inputs'],
              totals['quiet'], totals['away'])
        clean = 0
        for lo, hi in [(1, 3), (4, 4), (5, 5), (6, 1000)]:
            z = sum((Counter(v) for r in group for k, v in r['taps'].items()
                     if k.startswith('spacing/') and lo <= int(k.split('/')[1]) <= hi), Counter())
            clean += z['rows']
            print(lo, hi, 'rows, distinct, both caught, one', z['rows'], z['exact'],
                  z['all_caught'], z['one'])
        assert clean == totals['ear']


if __name__ == '__main__':
    summarize(json.loads(Path('library/results/tap-spacing.json').read_bytes()))
