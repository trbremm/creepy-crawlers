"""Continuous paired traffic. The scorer alone sees test onset times."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import random

import numpy as np
from mendel.branch_field import grow_relay, relay
from volumes.branch_field import neighbour
from .branch_school import train, PATHS, QUESTIONS
from .branch_valves import links


def traffic(row, test, *, spacing=None):
    rng = random.Random(row['seed']*2+test)
    events = defaultdict(set)
    requests = []
    t = 0
    for j in range(256):
        i = rng.randrange(4)
        gap = rng.choice([0, 1, 2, 3, 5]) if test else 0
        other = (i+rng.randrange(1, 4))%4 if gap == 0 else i
        key = rng.randrange(128)
        pair = [(i, t, key)]
        if test:
            pair.append((other, t+gap, key if gap else rng.randrange(128)))
        for src, onset, k in pair:
            site = tuple(row['ports'][src])
            events[onset].add(site)
            walk = row['walks'][row['order'][512*test+128*src+k]]
            assert len(walk) == 32
            for dt, move in enumerate(walk, 1):
                site = neighbour(site, int(move))
                events[onset+dt].add(site)
        requests.append((pair, gap))
        # Keep the random draw so a pacing change preserves every later pair.
        interval = rng.randint(8, 24) if test else rng.randint(35, 44)
        t += interval if spacing is None else spacing
    return [events[k] for k in range(t+65)], requests


def replay(net, q, stream):
    frames, requests = stream
    y = np.zeros((len(frames), 2), int)
    for pair, _ in requests:
        for i, t, _ in pair:
            y[t+32, int(q[i]>0)] += 1
    replies = [net.tick(frame) for frame in frames]
    counts = np.zeros_like(y)
    for t, frame in enumerate(replies):
        for v in frame.values():
            counts[t, int(v>0)] += 1
    x = np.lib.stride_tricks.sliding_window_view(np.pad(counts, ((32,0),(0,0))), 33, axis=0)
    return replies, x.reshape(len(y), -1).astype(float), y


def score(y, pred, requests):
    right = np.minimum(y, pred).sum()
    c = Counter(hit=int(right), missed=int(y.sum()-right), extra=int(pred.sum()-right),
                ticks=len(y), exact=int((y==pred).all(1).sum()))
    for pair, gap in requests:
        a, b = [v[1]+32 for v in pair]
        kind = 'collision' if gap == 0 else 'gap'+str(gap)
        c[kind] += 1
        c[kind+'_both'] += int(np.array_equal(y[[a,b]], pred[[a,b]]))
        if gap:
            c['silent_second'] += int(not pred[b].any())
    return c


def assay(row, *, spacing=None):
    fit, test = traffic(row, False), traffic(row, True, spacing=spacing)
    results = defaultdict(Counter)
    edges = {}
    for mode in ('valve', 'flip', 'open'):
        net = grow_relay(relay(mode), row['ports'])
        train(row, net.field)
        edges[mode] = links(net)
        for q in QUESTIONS.values():
            net.field.settle(q, cut=True)
            replies, x, y = replay(net, q, fit)
            beta = np.linalg.solve(x.T@x + np.eye(66), x.T@y)
            offsets = defaultdict(Counter)
            for pair, _ in fit[1]:
                start = pair[0][1]
                for dt in range(33):
                    for site in replies[start+dt]:
                        offsets[site][32-dt] += 1
            wait = {p: c.most_common(1)[0][0] for p, c in offsets.items()}
            replies, x, y = replay(net, q, test)
            pred = np.zeros_like(y)
            for t, frame in enumerate(replies):
                for site, v in frame.items():
                    if site in wait and t+wait[site] < len(y):
                        pred[t+wait[site], int(v>0)] += 1
            ridge = np.clip(np.rint(x@beta), 0, 2).astype(int)
            for k, a in [('site', pred), ('ridge', ridge)]:
                results[mode+'_'+k].update(score(y, a, test[1]))
    assert edges['flip'] == {(b,a) for a,b in edges['valve']}
    return dict(seed=row['seed'], contacts={k:len(v) for k,v in edges.items()}, results=results)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spaced', action='store_true', help='start each pair 48 ticks apart')
    args = parser.parse_args()
    rows = [assay(r, spacing=48 if args.spaced else None)
            for r in json.loads(PATHS.read_bytes()) if 237 <= r['seed'] <= 260]
    target = 'valve_spaced.json' if args.spaced else 'valve_chorus.json'
    (Path('pandora/results/valves') / target).write_text(json.dumps(rows, indent=1)+'\n', encoding='utf8')
    for k in rows[0]['results']:
        c = sum((r['results'][k] for r in rows), Counter())
        print(k, round(2*c['hit']/(2*c['hit']+c['missed']+c['extra']), 4), dict(c))
    print({k:sum(r['contacts'][k] for r in rows) for k in rows[0]['contacts']})
