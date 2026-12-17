"""Broadcast a question through frozen event readers. Offline assay only."""
import argparse
from cmath import exp, pi
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

from . import clockless as c

FRESH = Path(__file__).with_suffix('.json')
QUESTIONS = {'AB': (1, 1, -1, -1), 'AD': (1, -1, -1, 1), 'AC': (1, -1, 1, -1)}


def contrast(question, common=0, slip=0, single=False):
    """16/17 local beat as in transformer_shelf.fringe.key, before summation."""
    weights = []
    for i in c.SOURCES:
        x = 2*pi*(i+.5)/4
        a = exp(1j*(16*x+common))
        b = exp(1j*(17*x+common+slip))
        z = b if single else b*a.conjugate()
        weights.append({'AB': z.imag, 'AD': z.real, 'AC': (z*z).imag}[question])
    return tuple(round(w, 10) for w in weights)


def project(mask, weights):
    margin = sum((mask & label).bit_count()*w for label, w in zip(c.LABELS, weights))
    return int(margin > 1e-7) - int(margin < -1e-7)


def readers(row):
    """Combine subscriptions at the same physical edge, keeping suppression."""
    ids = c.choose(row, 'specific')
    _, writer, gates = c.flagged(row, 'flag')
    flags = next((w[1:] for w in row['writers'] if w[0] == writer), [['0']*4]*2)
    for i in sorted(set(ids) - {-1}):
        active = {g for j, g in zip(ids, gates) if j == i and g != 1}
        if not active:
            continue
        masks = tuple(int(v, 16) for v in row['edges'][i][2:])
        if active == {0}:
            yield i, None, masks
            continue
        if 0 in active:
            raise ValueError('Overlapping subscriptions')
        # Gate 0 passes both states, 1 drops both, 2 requires set, 3 clear.
        parts = []
        for k, m in enumerate(masks):
            f = int(flags[k][ids.index(i)], 16)
            parts.append((m ^ f, f))
        yield i, (3 in active, 2 in active), parts


def decide(enabled, fit, weights, mode):
    """Return one reply per flag state. Zero means no event."""
    pooled = project(fit[0] | fit[1], weights)
    if mode == 'pooled':
        return pooled, pooled
    answers = tuple(project(m, weights) for m in fit)
    if mode == 'ignore_silence' and answers[0] == answers[1]:
        return answers
    return tuple(v if on else 0 for on, v in zip(enabled, answers))


def replay(sites, question, weights, mode='local', plan=None, calibrate=False):
    yes = sum(m for m, sign in zip(c.LABELS, QUESTIONS[question]) if sign > 0)
    events = []
    totals = Counter(reads=0, sites=0)
    for index, (_, enabled, (fit, test)) in enumerate(sites):
        action = plan[index] if plan else mode
        if action == 'mute':
            continue
        if calibrate:
            test = fit
        if enabled is None:
            v = project(fit, weights)
            if v:
                events.append((v, test))
            continue
        replies = decide(enabled, fit, weights, action)
        if action == 'detail' or replies[0] != replies[1]:
            totals['reads'] += (test[0] | test[1]).bit_count()
            totals['sites'] += 1
        for reply, mask in zip(replies, test):
            if reply:
                events.append((reply, mask))
    singles, misses, multiple = c.outcomes([m for _, m in events])
    right = sum((single & (yes if sign > 0 else c.ALL ^ yes)).bit_count()
                for single, (sign, _) in zip(singles, events))
    totals.update(right=right, missed=misses, multiple=multiple, wrong=4*c.N-right-misses-multiple)
    return totals


def design(sites, questions, whole=True):
    """Compile on labelled calibration pulses only. Every question has equal weight."""
    options = [('local', 'pooled', 'mute') if enabled is not None
               else (('local', 'mute') if whole else ('local',))
               for _, enabled, _ in sites]

    def objective(plan):
        totals = [replay(sites, q, contrast(q), plan=plan, calibrate=True) for q in questions]
        return sum(t['right'] for t in totals), -sum(t['reads'] for t in totals)
    return max(product(*options), key=objective)


def intervention(row, question):
    """Keep the plan from one question while changing the question itself."""
    sites = list(readers(row))
    chosen = design(sites, [question])
    plans = {name: tuple(a if a == name else 'local' for a in chosen)
             for name in ('local', 'pooled', 'mute')}
    plans['combined'] = chosen
    return dict(seed=row['seed'], question=question,
                wiring={i: a for (i, _, _), a in zip(sites, chosen)},
                edits={name: replay(sites, question, contrast(question), plan=p)
                       for name, p in plans.items()},
                switch={q: dict(held=replay(sites, q, contrast(q), plan=chosen),
                                retuned=replay(sites, q, contrast(q), plan=design(sites, [q])))
                        for q in QUESTIONS})


def report(rows):
    results = {}
    for row in rows:
        sites = list(readers(row))
        fixed = design(sites, QUESTIONS)
        for q, signs in QUESTIONS.items():
            for strategy, plan in [('fixed', fixed), ('junction', design(sites, [q], False)),
                                   ('whole', design(sites, [q]))]:
                counts = replay(sites, q, contrast(q), plan=plan)
                results.setdefault(strategy, Counter()).update(counts)
            arms = {'local': contrast(q), 'direct': signs, 'detail': signs,
                    'pooled': signs, 'ignore_silence': signs,
                    'drift': contrast(q, pi/2), 'slip': contrast(q, slip=pi/2),
                    'single_drift': contrast(q, pi/2, single=True)}
            for mode, weights in arms.items():
                counts = replay(sites, q, weights, mode)
                results.setdefault(mode, Counter()).update(counts)
    return results


TRANSFER = Path(__file__).with_name('question_transfer.json')


def collect(root):
    sys.path.insert(0, str(root.resolve()))
    from pandora.river import train
    from volumes.river import pulse, DIRECTIONS
    for start, path in [(165, FRESH), (189, TRANSFER)]:
        rows = [c.sample(seed, train, pulse, DIRECTIONS) for seed in range(start, start+24)]
        path.write_text('[\n'+',\n'.join(map(json.dumps, rows))+'\n]\n', encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--collect', type=Path, help='trusted sibling river checkout')
    parser.add_argument('--seed', type=int, choices=range(141, 213), metavar='141..212')
    parser.add_argument('--question', choices=QUESTIONS, default='AB')
    args = parser.parse_args()
    if args.collect:
        collect(args.collect)
    for label, path in [('previous', c.DATA), ('fresh', FRESH), ('transfer', TRANSFER)]:
        rows = json.loads(path.read_bytes())
        if args.seed is None:
            print(label, json.dumps(report(rows)))
        else:
            for row in rows:
                if row['seed'] == args.seed:
                    print(json.dumps(intervention(row, args.question), indent=2))
