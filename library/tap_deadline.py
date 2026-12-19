"""Refs #440. Fixed replay only. One retained detector timestamp per qualified run."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import torch
from library.tap_spacing import taps, replay, writes, score, ear


def measure(r, ticks, pulses, u):
    t = r['t']
    runs = writes(u)
    tag = []
    last = -1
    for a, _ in runs:
        # Oldest unspent onset in the original catch window. Never drop
        # an unmatched write, even if it is spurious.
        i = next((i for i, x in enumerate(ticks) if i > last and a-6 <= x <= a), None)
        if i is None:
            tag.append(t[a])
        else:
            tag.append(pulses[i])
            last = i
    events = dict(hand=ear.handwritten_pulses(r), ear=pulses,
                  delay3=[t[x+3] for x in ticks if x+3 < len(t)],
                  stretch=[t[a] for a, _ in runs],
                  confirm=[t[a+1] for a, _ in runs], tag=tag)
    c = score(u, ticks)
    for name, times in events.items():
        hits, extra = ear.pulse_score(r, times)
        c[name] = int(hits == len(r['taps']) and not extra)
        c[name+'_extra'] = extra
    c['lost'] = c['ear'] * (1-c['tag'])
    c['gain'] = c['tag'] * (1-c['ear'])
    c['late'] = c['tag'] * (1-c['confirm'])
    c['truncated'] = len(ticks)-len(events['delay3'])
    return c


def run():
    torch.set_num_threads(1)
    original = json.loads(Path('library/results/tap-spacing.json').read_bytes())
    results = []
    for seed in ear.SEEDS:
        data = [taps(level, seed) for level in (0, 1)]
        for m in (.5, 1, 2, 3):
            old = next(r['taps'] for r in original if r['seed'] == seed and r['density'] == m)
            totals = defaultdict(Counter)
            for lines, labels in data:
                for (_, ticks), (arm, gap, r, pulses), u in zip(lines, labels, replay(lines, m, seed)):
                    totals[f"{arm}/{r['d']}/{gap}"].update(measure(r, ticks, pulses, u))
            for k, c in totals.items():
                assert all(c[a] == v for a, v in old[k].items()), (seed, m, k)
            results.append(dict(seed=seed, density=m, taps=totals))
            print(seed, m, flush=True)
    Path('library/results/tap-deadline.json').write_text(json.dumps(results, indent=1)+'\n')
    for m in (.5, 1, 2, 3):
        for arm in ('easy', 'hard'):
            for d in (0, 1):
                prefix = f'{arm}/{d}/'
                c = Counter()
                for row in results:
                    if row['density'] == m:
                        for k, v in row['taps'].items():
                            if k.startswith(prefix) and k != prefix+'0':
                                c.update(v)
                print(m, prefix, *(c[a] for a in 'rows hand ear delay3 stretch confirm tag lost gain late truncated'.split()))


if __name__ == '__main__':
    run()
