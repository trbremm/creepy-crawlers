"""Run a baseline-only disturbance screen or a frozen matched flight comparison."""

import argparse
import json
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory

from rejoin import HERE, isolated, save
from test_rejoin_bearing import safe


def world(kind, pose, side, speed):
    seed, yaw, offset, skew = pose
    return dict(kind=kind, seed=seed, side=side, gap=0.095, yaw=side * yaw,
                angle=side * (yaw + offset), skew=side * skew,
                impulse=dict(radial=speed, tangent=side * speed if kind == 'lateral' else 0))


def development_worlds():
    return [world('lateral', (2, 0.94, 1.03, 0.19), side, step / 4)
            for step in range(1, 11) for side in (-1, 1)]


def refinement_worlds():
    return [world('lateral', (2, 0.94, 1.03, 0.19), side, speed)
            for speed in (0.625, 0.750, 0.875) for side in (-1, 1)]


def held_out_worlds(low, high):
    poses = ((1, 0.37, 1.36, 0.22), (2, 1.87, 0.72, 0.14), (3, 2.71, 1.19, 0.29))
    for pose in poses:
        for side in (-1, 1):
            for fraction in (0.25, 0.50, 0.75):
                speed = low + (high - low) * fraction
                yield world('lateral', pose, side, speed)
                yield world('receding', pose, side, speed)
            yield world('stable', pose, side, 0)


def outward(row):
    first = row['metrics']['firstExit']
    return first is not None and first['direction'] == 'outward'


def qualified(row):
    m = row['metrics']
    return m['primed'] and outward(row) and m['bearingChange'] >= 8 and m['recovered'] and safe(row)


def select_range(rows):
    runs = []
    current = []
    for left, right in zip(rows[::2], rows[1::2], strict=True):
        if all(qualified(row) and row['pass'] for row in (left, right)):
            current.append(left['scene']['impulse']['radial'])
        elif current:
            runs.append(current)
            current = []
    if current:
        runs.append(current)
    best = max(runs, key=len, default=[])
    return [best[0], best[-1]] if len(best) >= 2 else None


def summarize_family(pairs):
    arms = tuple(zip(*pairs))
    metrics = [[row['metrics'] for row in arm] for arm in arms]
    present, lead = metrics
    timed = [(p['rejoinTime'], a['rejoinTime']) for p, a in zip(present, lead, strict=True)
             if p['firstExit'] and a['firstExit']
             and p['firstExit']['direction'] == a['firstExit']['direction'] == 'outward']
    return dict(
        scenes=len(pairs),
        primed=[sum(m['primed'] for m in arm) for arm in metrics],
        firstOutward=[sum(map(outward, arm)) for arm in arms],
        casesWithExit=[sum(m['firstExit'] is not None for m in arm) for arm in metrics],
        excursions=[{direction: sum(m['excursions'][direction] for m in arm)
                     for direction in ('inward', 'outward')} for arm in metrics],
        recovered=[sum(m['recovered'] for m in arm) for arm in metrics],
        timeouts=[sum(m['timeout'] for m in arm) for arm in metrics],
        medianTimeInBand=[median(m['timeInBand'] for m in arm) for arm in metrics],
        medianRejoin=[median(arm) for arm in zip(*timed)] if timed else None,
        timedPairs=len(timed),
        medianGain=median(p - a for p, a in timed) if timed else None,
        minBearingChange=[min(m['bearingChange'] for m in arm) for arm in metrics],
        maxBearingChange=[max(m['bearingChange'] for m in arm) for arm in metrics],
        arenaPasses=[sum(row['pass'] for row in arm) for arm in arms],
        safetyPasses=[sum(map(safe, arm)) for arm in arms],
        maxOvershoot=[max(m['overshoot'] for m in arm) for arm in metrics],
        minSeparation=[min(m['minimum'] for m in arm) for arm in metrics],
        worstOvershootIncrease=max(a['overshoot'] - p['overshoot'] for p, a in zip(present, lead)),
        worstSeparationLoss=max(p['minimum'] - a['minimum'] for p, a in zip(present, lead)),
        keptArenaPasses=all(not p['pass'] or a['pass'] for p, a in pairs),
        keptSafety=all(not safe(p) or safe(a) for p, a in pairs),
        noNewTimeouts=all(p['timeout'] or not a['timeout'] for p, a in zip(present, lead)),
    )


def summarize(rows):
    pairs = list(zip(rows['method'], rows['anticipated'], strict=True))
    if any(p['scene'] != a['scene'] for p, a in pairs):
        raise ValueError('Live arms ran unmatched worlds')
    by_family = {kind: [pair for pair in pairs if pair[0]['scene']['kind'] == kind]
                 for kind in ('lateral', 'receding', 'stable')}
    scores = {kind: summarize_family(group) for kind, group in by_family.items()}
    lat, rec, stable = (scores[kind] for kind in by_family)
    exercised = (
        lat['scenes'] == lat['timedPairs'] == 18
        and all(qualified(p) for p, _ in by_family['lateral'])
        and rec['scenes'] == rec['firstOutward'][0] == rec['recovered'][0] == 18
        and stable['scenes'] == 6 and stable['casesWithExit'] == [0, 0]
        and all(s['primed'] == [s['scenes']] * 2 for s in scores.values())
    )
    guardrails = all(s['keptArenaPasses'] and s['keptSafety'] and s['noNewTimeouts']
                     and s['worstOvershootIncrease'] <= 0.005
                     and s['worstSeparationLoss'] <= 0.005 for s in scores.values())
    return dict(families=scores, exercised=exercised, guardrails=guardrails,
                passed=exercised and guardrails and lat['medianGain'] >= 0.020)


def fly(worlds, phase):
    with TemporaryDirectory(prefix='fly-rejoin-disturbance-') as directory:
        runtime = Path(directory)
        subprocess.run([sys.executable, HERE / 'prepare.py', runtime], check=True)
        _, model = isolated()
        model_path, fixture, output = (runtime / name for name in ('models.json', 'worlds.json', 'runs.json'))
        save(model_path, model)
        save(fixture, worlds)
        env = dict(os.environ, FLY_REJOIN_ADDER=str(runtime / 'adder.js'), FLY_REJOIN_MODEL=str(model_path))
        parity = subprocess.check_output(['node', HERE / 'rejoin.cjs'], env=env, text=True)
        subprocess.run(['node', HERE / 'rejoin_disturbance.cjs', runtime, fixture, output, phase],
                       env=env, check=True)
        rows = json.loads(output.read_text(encoding='utf-8'))
    if any([row['scene'] for row in arm] != worlds for arm in rows.values()):
        raise ValueError('Runtime did not run the requested fixture')
    return rows, json.loads(parity)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('development', 'refinement', 'held-out'))
    parser.add_argument('fixtures', type=Path, help='Frozen held-out fixture output or input, respectively')
    parser.add_argument('results', type=Path)
    args = parser.parse_args()
    if args.results.exists() or (args.phase != 'held-out' and
            (args.fixtures.exists() or args.fixtures.resolve() == args.results.resolve())):
        parser.error('provide distinct new output paths')

    if args.phase != 'held-out':
        worlds = development_worlds() if args.phase == 'development' else refinement_worlds()
        rows, parity = fly(worlds, 'development')
        interval = select_range(rows['method'])
        summary = dict(selectedRange=interval)
        if interval:
            save(args.fixtures, dict(componentRange=interval, worlds=list(held_out_worlds(*interval))))
    else:
        fixtures = json.loads(args.fixtures.read_text(encoding='utf-8'))
        worlds = fixtures['worlds']
        if worlds != list(held_out_worlds(*fixtures['componentRange'])):
            raise ValueError('Fixture differs from the preregistered worlds')
        rows, parity = fly(worlds, args.phase)
        summary = summarize(rows)
    save(args.results, dict(summary=summary, parity=parity, runs=rows))
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
