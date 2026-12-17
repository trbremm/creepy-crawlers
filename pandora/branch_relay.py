"""Replay the branch school without a packet-boundary signal at the receiver."""
from collections import Counter
import json
from pathlib import Path

from mendel.branch_field import grow_relay, relay
from .branch_school import PATHS, QUESTIONS, probes, train
from volumes.branch_field import neighbour


class RecentControl:
    """Reference only. Withhold return to sites active one tick ago."""
    def __init__(self, ports):
        self.net = grow_relay(relay('all'), ports)
        self.field = self.net.field
        self.previous = set()

    def tick(self, active):
        current = set(active)
        result = self.net.tick(current)
        self.net.pending[0].difference_update(self.previous)
        self.previous = current
        return result


def pair(net, path, gap):
    # Self-avoiding paths ensure unique attribution, even in overlapping waves.
    replies = [[], []]
    for t in range(len(path)+gap):
        sites = {path[t-d]: i for i, d in enumerate((0, gap)) if 0 <= t-d < len(path)}
        for site, value in net.tick(sites.keys()).items():
            replies[sites[site]].append(value)
    return replies


def result(events, sign):
    if not events:
        return 'silent'
    if len(events) > 1:
        return 'multiple'
    return 'right' if events[0] == sign else 'wrong'


def assay(row):
    paths = list(probes(row))
    modes = [max((p for p in paths if p[0] == i), key=lambda p: p[2]) for i in range(4)]
    results = {}
    for route, lag in [('forward', 1), ('all', 1), ('reverse', 1), ('forward', 2)]:
        net = grow_relay(relay(route, lag), row['ports'])
        train(row, net.field)
        counts = Counter()
        for q in QUESTIONS.values():
            net.field.settle(q, cut=True)
            for i, path, n in paths:
                answers = []
                for p in path:
                    answers.extend(net.tick((p,)).values())
                counts[result(answers, q[i])] += n
                for _ in range(lag):
                    net.tick(())
            for i, path, _ in modes:
                for gap in (1, 2, 3):
                    for j, events in enumerate(pair(net, path, gap)):
                        counts[f'{gap}.{j}.{result(events, q[i])}'] += 1
                    for _ in range(lag):
                        net.tick(())
        results[route+str(lag)] = counts
    for route, identity in [('all', False), ('forward', False), ('forward', True), ('recent', False)]:
        net = RecentControl(row['ports']) if route == 'recent' else grow_relay(relay(route), row['ports'])
        train(row, net.field)
        counts = Counter()
        for q in QUESTIONS.values():
            net.field.settle(q, cut=True, identity=identity)
            for i, path, n in paths:
                for j, events in enumerate(pair(net, path, 2)):
                    counts[f'pair{j}.{result(events, q[i])}'] += n
                net.tick(())
            # No resets, empty ticks or packet flags between any of these walks.
            for j in range(512):
                i = j % 4
                site = tuple(row['ports'][i])
                events = list(net.tick((site,)).values())
                for k in row['walks'][row['order'][512+128*i+j//4]]:
                    site = neighbour(site, int(k))
                    events.extend(net.tick((site,)).values())
                counts['stream.' + result(events, q[i])] += 1
            net.tick(())
        results[route + ('_separate' if identity else '_stress')] = counts
    return dict(seed=row['seed'], arms=results)


def summarize(rows):
    for arm in rows[0]['arms']:
        t = sum((r['arms'][arm] for r in rows), Counter())
        if '_' in arm:
            print(arm, dict(t))
            continue
        print(arm, [t[k] for k in ('right','multiple','silent','wrong')],
              [[t[f'{gap}.{j}.right'] for j in (0, 1)] for gap in (1, 2, 3)])


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path)
    args = parser.parse_args()
    rows = [assay(r) for r in json.loads(PATHS.read_bytes())]
    for start in range(0, len(rows), 24):
        print(rows[start]['seed'])
        summarize(rows[start:start+24])
    if args.save:
        args.save.write_text('[\n'+',\n'.join(map(json.dumps, rows))+'\n]\n', encoding='utf8')
