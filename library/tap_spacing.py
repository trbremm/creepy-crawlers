"""Refs #440. Score distinct writes separately from overlapping catch windows."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import numpy as np
import torch

from library.stretch import Stretcher
from sphero import tapear as ear


def writes(u):
    edges = np.flatnonzero(np.diff(np.r_[False, u >= .7, False]))
    return [(int(a), int(b)) for a, b in edges.reshape(-1, 2) if b-a >= 2]


def score(u, ticks):
    runs = writes(u)
    quiet = np.arange(len(u)) >= 8
    caught = 0
    for t in ticks:
        caught += int(np.count_nonzero(u[t:t+8] >= .7) >= 2)
        quiet[max(t-1, 0):t+10] = False
    exact = len(runs) == len(ticks) and all(t <= a <= t+6 for (a, _), t in zip(runs, ticks))
    return Counter(rows=1, inputs=len(ticks), outputs=len(runs), exact=int(exact),
                   caught=caught, all_caught=int(caught == len(ticks)),
                   quiet=int(np.count_nonzero(u[quiet] <= .15)), away=int(quiet.sum()))


def replay(lines, density, seed):
    net = Stretcher(len(lines), density, np.random.default_rng(seed), n=6, theta=.2)
    x = np.zeros((max(n for n, _ in lines), len(lines)), np.float32)
    for i, (_, ticks) in enumerate(lines):
        x[ticks, i] = 1
    y = np.stack([net.step(row) for row in x]).T
    assert np.isfinite(y).all()
    return [v[:n] for v, (n, _) in zip(y, lines)]


def fly(grouped):
    # arena.cjs rising-edge contract, 1 ms ticks, 14 ms light, integer intervals.
    pattern = [50, 50, 120, 120] if grouped else [50, 120]
    ticks = [60]
    while ticks[-1] < 1000:
        ticks.append(ticks[-1] + pattern[(len(ticks)-1) % len(pattern)])
    return 1400, ticks[:-1]


def geometry(density, seed):
    lines = [(48, []), (48, [12])] + [(48, [12, 12+g]) for g in range(1, 17)]
    lines.extend([fly(False), fly(True)])
    out = replay(lines, density, seed)
    result = {}
    for key, (_, ticks), u in zip(['empty', 'single', *map(str, range(1, 17)),
                                  'alternating', 'grouped'], lines, out):
        result[key] = dict(score(u, ticks), runs=writes(u))
    return result


@torch.no_grad()
def taps(level, seed):
    rows = []
    for gap in (0, 120, 180, 240, 320, 480, 640, 960):
        for j in range(12):
            rng = np.random.default_rng(440000 + seed*100 + j)
            r = ear.record('quick' if gap else 'quiet', level, rng, gap=gap/1000)
            rows.append((gap, r))
    x, dt, _, _ = ear.batch_tensors([r for _, r in rows])
    dirs = ear.sphere(16, np.random.default_rng(716))
    lines, labels = [], []
    for arm in ('easy', 'hard'):
        net = ear.Ear()
        ck = torch.load(f'sphero/results/tapear/long/{arm}_s{seed}.pt',
                        map_location='cpu', weights_only=True)
        net.load_state_dict(ck['state'])
        p = net.eval()(x, dt, dirs).sigmoid().numpy()
        for (gap, r), prob in zip(rows, p):
            t = r['t']
            pulses = ear.pulses_from_prob(t, prob[:len(t)])
            ticks = np.searchsorted(t, pulses).tolist()
            lines.append((len(t), ticks))
            labels.append((arm, gap, r, pulses))
    return lines, labels


def test_taps(data, density, seed):
    totals = defaultdict(Counter)
    for lines, labels in data:
        for (_, ticks), (arm, gap, r, pulses), u in zip(lines, labels, replay(lines, density, seed)):
            runs = writes(u)
            c = totals[f"{arm}/{r['d']}/{gap}"]
            c.update(score(u, ticks))
            for key, events in [('hand', ear.handwritten_pulses(r)), ('ear', pulses),
                                ('stretch', [r['t'][a] for a, _ in runs])]:
                hits, extra = ear.pulse_score(r, events)
                c[key] += int(hits == len(r['taps']) and extra == 0)
                c[key+'_extra'] += extra
            if gap and ear.pulse_score(r, pulses) == (2, 0):
                g = ticks[1] - ticks[0]
                z = totals[f'spacing/{g}']
                z.update(score(u, ticks))
                z['one'] += int(len(runs) == 1)
                z['spans'] += int(len(runs) == 1 and runs[0][0] <= ticks[1] < runs[0][1])
                z['none'] += int(not runs)
                z['extra'] += int(len(runs) > 2)
    return totals


if __name__ == '__main__':
    torch.set_num_threads(1)
    assert writes(np.array([0, .8, .8, 0, .9, .9, .9])) == [(1, 3), (4, 7)]
    records = []
    for seed in ear.SEEDS:
        data = [taps(level, seed) for level in (0, 1)]
        for m in (.5, 1, 2, 3):
            geo = geometry(m, seed)
            results = test_taps(data, m, seed)
            print(seed, m, geo['single']['runs'], [g for g in range(1, 17)
                  if geo[str(g)]['exact']], flush=True)
            records.append(dict(seed=seed, density=m, geometry=geo, taps=results))
    Path('library/results/tap-spacing.json').write_text(
        json.dumps(records, indent=1) + '\n', encoding='utf8')
