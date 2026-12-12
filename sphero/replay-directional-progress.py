"""Score timestamp-aligned recent roll progress in the archived BOLT replay."""

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median
import subprocess


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = '033aa24e:volumes/results/bolt-effort-velocity-2026-12-12.json.gz'
DT = .02
PAIR_PERIOD = 2
WINDOW_TICKS = 6
COMMAND_DELAY = 4
FIXED_REFERENCE = 40 / 155  # mm/s per raw motor unit


def components(vector, axis):
    x, y = vector
    u, v = axis
    return x * u + y * v, -x * v + y * u


def project(frames, axis, omit=None):
    """Use only delivered displacement and issued commands, in the intended frame."""
    samples = {}
    last_sample = -1
    missing = False
    trace = []
    for now, frame in enumerate(frames):
        sample = frame['alignedTick']
        ready = None
        reacquired = False
        if sample is not None and sample > last_sample and now >= sample:
            missing |= last_sample >= 0 and sample - last_sample != PAIR_PERIOD
            last_sample = sample
            start = sample - WINDOW_TICKS
            if sample != omit:
                samples[sample] = (frame['encoderMm'], frame['inertialMm'])
                # Sample t is the state before command t takes effect.
                issued = [frames[t - COMMAND_DELAY]['issued'] for t in range(start, sample)
                          if t >= COMMAND_DELAY]
                straight = (len(issued) == WINDOW_TICKS and issued[0][0] > 0
                            and all(pair == [issued[0][0]] * 2 for pair in issued))
                contiguous = all(t in samples for t in range(start, sample + 1, PAIR_PERIOD))
                if straight and contiguous:
                    speeds = [tuple((a - b) / (DT * WINDOW_TICKS) for a, b in zip(new, old))
                              for new, old in zip(samples[sample], samples[start])]
                    ready = dict(sample=sample, drive=sum(left for left, _ in issued) / WINDOW_TICKS,
                                 encoder=components(speeds[0], axis), imu=components(speeds[1], axis))
                    reacquired, missing = missing, False
            else:
                missing = True
            for old in [old for old in samples if old < start]:
                del samples[old]
        trace.append(dict(sample=ready, reacquired=reacquired))
    return trace


def evidence_trace(trace, source, reference):
    result = []
    evidence = 0.
    for row in trace:
        sample = row['sample']
        if sample:
            encoder, imu = sample['encoder'], sample['imu']
            speed = {'encoder': encoder[0], 'imu': imu[0], 'paired': min(encoder[0], imu[0]),
                     'magnitude': min(math.hypot(*encoder), math.hypot(*imu))}[source]
            evidence = min(1., max(0., 1 - speed / (reference * sample['drive'])))
        result.append(dict(evidence=evidence, fresh=sample is not None, reacquired=row['reacquired']))
    return result


def archived_controls(frames):
    controls = {'absolute_gap': [], 'absolute_count': []}
    count = 0
    latest = -1
    for frame in frames:
        sample = frame['alignedTick']
        fresh = sample is not None and sample > latest
        assert fresh == frame['fresh']
        gap = sample is not None and sum((a - b) ** 2 for a, b in
            zip(frame['encoderMm'], frame['inertialMm'])) >= 10000
        if fresh:
            latest = sample
            count = min(count + 1, 3) if gap else 0
        for name, high in [('absolute_gap', gap), ('absolute_count', count == 3)]:
            controls[name].append(dict(evidence=float(high), fresh=fresh, reacquired=False))
    return controls


def summary(trace, onset, release):
    high = [row['evidence'] >= .5 for row in trace]
    fresh_high = [flag and row['fresh'] for flag, row in zip(high, trace)]
    approach = list(range(onset + 8, onset + 21)) + list(range(onset + 24, onset + 41))
    first = next((t - onset for t in range(onset, len(trace)) if fresh_high[t]), None)
    quiet = next((t - release for t in range(release, len(trace))
                  if trace[t]['fresh'] and not high[t]), None)
    return dict(first_high_tick=first, first_quiet_after_release_tick=quiet,
                early_high=sum(high[onset:onset + 8]),
                approach_high=sum(high[t] for t in approach) / len(approach),
                late_high=sum(high[onset + 24:onset + 41]) / 17,
                recovery_high=sum(high[release + 12:release + 25]) / 13)


def assessment(variants, onset, release):
    scores = {name: summary(trace, onset, release) for name, trace in variants.items()}
    sustained, brief, free, recovery = (scores[v] for v in ['sustained', 'brief', 'free', 'recovery'])
    first = sustained['first_high_tick']
    guards = dict(on_time=first is not None and first <= 12, late_high=sustained['late_high'] >= .8,
                  free_quiet=free['approach_high'] <= .1, brief_quiet=brief['approach_high'] <= .1,
                  release_quiet=recovery['recovery_high'] <= .1,
                  no_early_false_crossing=free['early_high'] == brief['early_high'] == 0)
    return dict(passed=all(guards.values()), guards=guards, scores=scores)


def check_projection_and_freshness(run, axis, original, onset):
    # Reflect both the observed world and intended drive. Forward is invariant;
    # signed lateral travel reverses. A second seam restores both components.
    def reflect(frames):
        return [dict(row, **{key: [row[key][0], -row[key][1]]
                            for key in ('encoderMm', 'inertialMm') if key in row}) for row in frames]

    frames = run['frames']
    reflected = reflect(frames)
    joined = project(reflected, (axis[0], -axis[1]))
    assert project(reflect(reflected), axis) == original
    for straight, mirror in zip(original, joined):
        if straight['sample']:
            for name in ('encoder', 'imu'):
                along, lateral = straight['sample'][name]
                assert mirror['sample'][name] == (along, -lateral)

    nominal = evidence_trace(original, 'paired', FIXED_REFERENCE)
    assert nominal == evidence_trace(joined, 'paired', FIXED_REFERENCE)
    for previous, row in zip(nominal, nominal[1:]):
        if not row['fresh']:
            assert row['evidence'] == previous['evidence']

    assert onset % PAIR_PERIOD == 0
    dropped = evidence_trace(project(frames, axis, omit=onset), 'paired', FIXED_REFERENCE)
    delivery = next(t for t, row in enumerate(original)
                    if row['sample'] and row['sample']['sample'] == onset)
    resume = delivery + WINDOW_TICKS + PAIR_PERIOD
    assert all(not row['fresh'] and row['evidence'] == dropped[delivery - 1]['evidence']
               for row in dropped[delivery:resume])
    assert dropped[resume]['fresh'] and dropped[resume]['reacquired']
    assert sum(row['reacquired'] for row in dropped) == 1
    return dict(dropped_sample=onset, delivery_tick=delivery, reacquired_tick=resume)


def diagnose(variants, onset):
    brief, sustained = variants['brief'], variants['sustained']
    first_distinct = next((t - onset for t in range(onset, len(sustained)) if brief[t] != sustained[t]), None)
    candidates = [t for t in range(onset, onset + 13) if sustained[t]['fresh']]
    paired_margin = max(sustained[t]['evidence'] - brief[t]['evidence'] for t in candidates)
    # Even a per-world threshold cannot give an on-time hit while excluding
    # all brief crossings in this prefix when this margin is nonpositive.
    same_deadline_margin = max(sustained[t]['evidence'] for t in candidates) - max(
        brief[t]['evidence'] for t in range(onset, onset + 13))
    return dict(first_distinct_tick=first_distinct, best_paired_margin=paired_margin,
                any_threshold_margin=same_deadline_margin)


def score_plant_motion(frames, observations, axis):
    """Evaluator-only oracle on the same cadence and recent acquisition interval."""
    scored = []
    for row in observations:
        sample = row['sample']
        if sample:
            end = sample['sample']
            start = end - WINDOW_TICKS
            displacement = [1000 * (x - y) / (DT * WINDOW_TICKS) for x, y in
                            zip(frames[end]['position'], frames[start]['position'])]
            axial = components(displacement, axis)
            sample = dict(sample, imu=axial, encoder=axial)
        scored.append(dict(row, sample=sample))
    return scored


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new gzip JSON result')
    args = parser.parse_args()
    raw = subprocess.check_output(['git', 'show', ARCHIVE], cwd=ROOT)
    archive = json.loads(gzip.decompress(raw))
    onset, release = archive['onset'], archive['release']
    assert archive['dt'] == DT
    worlds = {}
    for run in archive['runs']:
        key = (run['floor'], run['seed'])
        # ShortRollComparison initializes its world axes from the starting
        # aim. The fixture's issued roll is straight, along that local +x.
        aim = (1., 0.)
        arena_axis = (math.cos(run['heading']), math.sin(run['heading']))
        frames = run['frames']
        assert all(frame['tick'] == t for t, frame in enumerate(frames))
        assert all(frame['applied'] == (frames[t - COMMAND_DELAY]['issued'] if t >= COMMAND_DELAY else [0, 0])
                   for t, frame in enumerate(frames))
        trace = project(frames, aim)
        timing = check_projection_and_freshness(run, aim, trace, onset)
        worlds.setdefault(key, {})[run['variant']] = dict(
            inputs=trace, controls=archived_controls(frames), drop_check=timing,
            oracle=score_plant_motion(frames, trace, arena_axis),
            lateral_forecast_mm=[None if row['forecast'] is None
                                 else 1000 * components(row['forecast'], arena_axis)[1] for row in frames])
    assert len(worlds) == 6 and all(len(variants) == 4 for variants in worlds.values())

    def clear_reference(variants):
        samples = [row['sample'] for row in variants['free']['inputs'][onset - 10:onset] if row['sample']]
        return median(row['imu'][0] / row['drive'] for row in samples)

    references = {key: clear_reference(variants) for key, variants in worlds.items()}
    results = []
    for (floor, seed), variants in worlds.items():
        sources = {name: [key for key in references if key[1] != seed and (key[0] == floor) == same]
                   for name, same in [('same_floor', True), ('opposite_floor', False)]}
        refs = {name: median(references[key] for key in keys) / 4 for name, keys in sources.items()}
        assert all(ref > 0 for ref in refs.values())
        arms = {name: {variant: row['controls'][name] for variant, row in variants.items()}
                for name in ('absolute_gap', 'absolute_count')}
        for channel in ('encoder', 'imu', 'paired', 'magnitude'):
            for name, ref in dict(fixed=FIXED_REFERENCE, **refs).items():
                arms[f'{channel}_{name}'] = {variant: evidence_trace(row['inputs'], channel, ref)
                                            for variant, row in variants.items()}
        arms['evaluator_only_oracle'] = {variant: evidence_trace(row['oracle'], 'imu', FIXED_REFERENCE)
                                         for variant, row in variants.items()}
        scores = {name: assessment(traces, onset, release) for name, traces in arms.items()}
        diagnostics = {name: diagnose(traces, onset) for name, traces in arms.items()}
        results.append(dict(floor=floor, seed=seed, reference_sources=sources, reference=refs,
                            scores=scores, diagnostics=diagnostics, traces=arms, observations=variants))

    out = dict(archive=ARCHIVE, archive_sha256=hashlib.sha256(raw).hexdigest(), dt=DT,
               onset=onset, release=release, window_ticks=WINDOW_TICKS, results=results)
    payload = json.dumps(out, separators=(',', ':'), allow_nan=False).encode()
    with args.output.open('xb') as file:
        file.write(gzip.compress(payload, mtime=0))
    for name in results[0]['scores']:
        failures = ['/'.join(key for key, ok in row['scores'][name]['guards'].items() if not ok)
                    or 'pass' for row in results]
        print(f'{name:24s} {failures.count("pass")}/6  {", ".join(failures)}')


if __name__ == '__main__':
    main()
