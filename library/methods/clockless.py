"""Four sources on one tributary lattice. Calibration and scoring stay outside."""
from collections import Counter
from itertools import product
from pathlib import Path
import argparse
import json
import sys

from .question_flow import panel

N = 128
SOURCES = range(4)
ALL = (1 << (4*N))-1
LABELS = [((1 << N)-1) << (i*N) for i in SOURCES]
DATA = Path(__file__).with_suffix('.json')


def sample(seed, train, pulse, directions):
    import numpy as np

    def stream(channel, n):
        return np.random.default_rng([seed, channel]).random((n, 32)).tolist()

    board, paths = train(seed, 2)
    trunk = Counter(tuple(p[:25]) for p in paths[-128:] if len(p) > 24).most_common(1)[0][0]
    origins = [trunk[0]]
    junctions = [trunk[i] for i in (8, 16, 24)]
    for site in junctions:
        neighbours = [tuple(a+b for a, b in zip(site, d)) for d in directions]
        origins.append(next(x for x in neighbours if x not in trunk and x not in origins))
    for draws in zip(*(stream(60+i, 512) for i in SOURCES)):
        for origin, u in zip(origins, draws):
            pulse(board, u, True, origin)

    def distant(site):
        return all(sum(abs(a-b) for a, b in zip(site, s)) >= 3 for s in origins)

    def observe(channel):
        edges = {}
        traces = []
        crossings = Counter()
        for i, origin in enumerate(origins):
            for j, u in enumerate(stream(channel+i, N)):
                path = pulse(board, u, source=origin)
                traces.append(path)
                crossings[sum(x in path for x in junctions)] += 1
                for a, b in zip(path, path[1:]):
                    if distant(a) and distant(b):
                        edges[a, b] = edges.get((a, b), 0) | (1 << (i*N+j))
        return edges, traces, [crossings[k] for k in range(4)]

    fit, training, _ = observe(70)
    test, testing, counts = observe(170)
    # Store only edges shortlisted by calibration. No test ranking.
    keep = set()
    for trunk_only in (False, True):
        for label in LABELS:
            edges = [e for e in fit if (not trunk_only or e[1] in trunk) and fit[e] & label]
            for penalty in (0, 1):
                def rank(e):
                    hits = (fit[e] & label).bit_count()
                    return -(hits - penalty*(fit[e] & ~label).bit_count()), e
                keep.update(sorted(edges, key=rank)[:5])
    def history(traces):
        buckets = {edge: {} for edge in keep}
        for j, path in enumerate(traces):
            for i, edge in enumerate(zip(path, path[1:])):
                if edge in keep:
                    turns = ''.join(str(directions.index(tuple(b-a for a, b in zip(path[k], path[k+1]))))
                                    for k in range(i-3, i))
                    group = buckets[edge]
                    group[turns] = group.get(turns, 0) | (1 << j)
        return [{k: hex(v) for k, v in buckets[edge].items()} for edge in sorted(keep)]

    row = dict(history=[history(training), history(testing)], seed=seed, origins=origins, trunk=trunk, crossings=counts,
                edges=[[a, b, hex(fit[a, b]), hex(test.get((a, b), 0))] for a, b in sorted(keep)])


    ids = choose(row, 'specific')
    readers = [sorted(keep)[i] if i >= 0 else None for i in ids]
    row['writers'] = writer_masks(readers, origins, training, testing)
    masks, writer, gates = flagged(row, 'flag')
    for j, path in enumerate(testing):
        events = sorted(receive(path, readers, writer, gates))
        if events != [i for i in SOURCES if masks[i] & (1 << j)]:
            raise AssertionError('Packet replay disagrees with batch count')
    return row


def receive(path, readers, writer, gates):
    """The packet carries one flag. Only the evaluator groups its replies."""
    bit = False
    for edge in zip(path, path[1:]):
        for i, reader in enumerate(readers):
            if edge == reader and (True, False, bit, not bit)[gates[i]]:
                yield i
        if edge == writer:
            bit = True


def writer_masks(readers, origins, training, testing):
    """For each possible writer record arrivals strictly after it at each reader."""
    def scan(paths, allowed=None):
        data = {}
        for j, path in enumerate(paths):
            prefix = []
            for edge in zip(path, path[1:]):
                if edge in readers:
                    for writer in prefix:
                        values = data.setdefault(writer, [0]*4)
                        for i, reader in enumerate(readers):
                            if reader == edge:
                                values[i] |= 1 << j
                if (allowed is None or edge in allowed) and all(v not in origins for v in edge):
                    prefix.append(edge)
        return data

    fit = scan(training)
    test = scan(testing, fit)
    # Equal calibration signatures use the lexicographically first writer.
    unique = {}
    for edge in sorted(fit):
        key = tuple(fit[edge])
        if key not in unique:
            unique[key] = [edge, list(map(hex, key)), list(map(hex, test.get(edge, [0]*4)))]
    return list(unique.values())


def collect(root):
    sys.path.insert(0, str(root.resolve()))
    from pandora.river import train
    from volumes.river import DIRECTIONS, pulse
    rows = [sample(seed, train, pulse, DIRECTIONS) for seed in range(141, 165)]
    DATA.write_text('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n', encoding='utf8')


def outcomes(masks):
    seen = multiple = 0
    for m in masks:
        multiple |= seen & m
        seen |= m
    return [m & ~multiple for m in masks], (ALL ^ seen).bit_count(), multiple.bit_count()


def correct(masks):
    single, _, _ = outcomes(masks)
    return sum((m & label).bit_count() for m, label in zip(single, LABELS))


def choose(row, method, trunk_only=False):
    """Fit event subscriptions. One output for every trigger, even a duplicate."""
    masks = [int(e[2], 16) for e in row['edges']] + [0]
    options = []
    for label in LABELS:
        def score(i):
            hits = (masks[i] & label).bit_count()
            return hits if method == 'busy' else hits - (masks[i] & ~label).bit_count()
        ids = [i for i, e in enumerate(row['edges'])
               if masks[i] & label and (not trunk_only or e[1] in row['trunk'])]
        ranked = sorted(ids, key=score, reverse=True)
        if method == 'joint':
            options.append(ranked[:5] + [-1])
        else:
            options.append([max(ranked + [-1], key=score)])
    return max(product(*options), key=lambda ids: correct([masks[i] for i in ids]))


def score(masks, answers):
    single, missed, multiple = outcomes(masks)
    counts = Counter(missed=missed, multiple=multiple)
    for i, label in enumerate(LABELS):
        for j, mask in enumerate(single):
            n = (mask & label).bit_count()
            counts['right' if i == j else 'wrong'] += n
            counts['sign'] += n * sum(answers[16*i+x] == answers[16*j+x] for x in range(16))
            counts['low'] += n * int((i ^ j) & 1 == 0)
            counts['high'] += n * int((i ^ j) & 2 == 0)
    return counts


def filtered(row, i, label, shuffle=False):
    """Fixed edge, optional one-bit query. Permute test history within edge."""
    import random
    if i < 0:
        return 0
    fit, test = (int(x, 16) for x in row['edges'][i][2:])
    train, probe = (h[i] for h in row['history'])
    def value(m):
        return (m & label).bit_count() - (m & ~label).bit_count()

    best, output = value(fit), test
    for lag, direction in product((1, 2, 3), '012345'):
        for polarity in (True, False):
            def select(group):
                return sum(int(mask, 16) for key, mask in group.items()
                           if (key[-lag] == direction) == polarity)
            score_fit = value(select(train))
            if score_fit > best:
                best, output = score_fit, select(probe)
    if shuffle:
        bits = [1 << j for j in range(4*N) if test & (1 << j)]
        targets = bits.copy()
        random.Random(row['seed']*1000+i).shuffle(targets)
        output = sum(b for a, b in zip(bits, targets) if output & a)
    return output


def flagged(row, mode):
    ids = choose(row, 'specific')
    fit, test = ([int(row['edges'][i][k], 16) if i >= 0 else 0 for i in ids] for k in (2, 3))
    # No writer permits dropping duplicate readers at the same calibration budget.
    writers = [[None, ['0']*4, ['0']*4]]
    if mode != 'drop':
        writers.extend(row['writers'])
    best = -1
    for edge, train, probe in writers:
        flags = [int(x, 16) for x in train]
        options = [dict.fromkeys((m, 0, f, m ^ f)) for m, f in zip(fit, flags)]
        for masks in product(*options):
            hits = correct(masks)
            if hits > best:
                best = hits
                gates = [(m, 0, f, m ^ f).index(x) for m, f, x in zip(fit, flags, masks)]
                selected = edge, gates, probe
    edge, gates, probe = selected
    output = []
    for m, gate, flag in zip(test, gates, probe):
        f = int(flag, 16)
        if mode == 'invert':
            f ^= m
        output.append((m, 0, f, m ^ f)[gate])
    return output, edge, gates


def report(rows):
    _, answers = panel(2)
    result = {}
    for method in ('busy', 'specific', 'joint', 'trunk', 'swapped', 'turn', 'shuffle', 'drop', 'flag', 'invert'):
        total = Counter()
        per_seed = []
        for row in rows:
            strategy = 'joint' if method in ('joint', 'trunk', 'swapped') else method
            ids = choose(row, strategy, method == 'trunk')
            masks = [int(row['edges'][i][3], 16) if i >= 0 else 0 for i in ids]
            if method in ('turn', 'shuffle'):
                masks = [filtered(row, i, label, method == 'shuffle') for i, label in zip(ids, LABELS)]
            if method in ('drop', 'flag', 'invert'):
                masks, _, _ = flagged(row, method)
            if method == 'swapped':
                masks = [masks[i ^ 1] for i in SOURCES]
            counts = score(masks, answers)
            total.update(counts)
            per_seed.append(counts['right'])
        result[method] = dict(total=total, right_by_seed=per_seed)
    result['junctions'] = list(map(sum, zip(*(r['crossings'] for r in rows))))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--collect', type=Path, help='trusted sibling river checkout')
    args = parser.parse_args()
    if args.collect:
        collect(args.collect)
    rows = json.loads(DATA.read_bytes())
    for name, group in [('initial', rows[:12]), ('fresh', rows[12:])]:
        print(name, json.dumps(report(group)))
