"""Isolated geometry check: mirrored prediction and recurrent criticality.

Analytical test network only. No trained predictor or animal controller.
"""
import json
from pathlib import Path
import numpy as np


def episode(n, gain, scenario, initial=0., seed=11):
    rng = np.random.default_rng(seed)
    phase = rng.uniform(-np.pi, np.pi, n)
    activity = np.full(n, initial, dtype=float)
    trace = []
    for t in range(160):
        sensed = .2 * np.sin(.09*t + phase)
        predicted = sensed.copy()
        on = 20 <= t < (28 if scenario == 'brief' else 100)
        if scenario in ('brief', 'persistent') and on:
            predicted[:n//4] -= .08
        mismatch = sensed - predicted
        neighborhood = .6 * activity + .2 * np.roll(activity, 1) + .2 * np.roll(activity, -1)
        activity = np.tanh(gain * neighborhood + mismatch)
        trace.append(dict(t=t, mean=float(np.mean(activity)), rms=float(np.sqrt(np.mean(activity**2))),
                          peak=float(np.max(np.abs(activity))), residual=float(np.mean(np.abs(mismatch)))))
    return dict(n=n, gain=gain, scenario=scenario, initial=initial, seed=seed, trace=trace)


def main():
    rows = [episode(n, gain, scenario, initial, seed)
            for n in (16, 64, 256) for gain in (.85, 1., 1.15)
            for scenario in ('matched', 'brief', 'persistent') for initial in (0., .0001, -.0001)
            for seed in (11, 29, 47)]
    # The motor context is deliberately absent. Identical port histories
    # necessarily yield identical activity for blocked and unexpected-help labels.
    left = episode(64, 1.15, 'persistent', seed=11)
    right = episode(64, 1.15, 'persistent', seed=11)
    assert left['trace'] == right['trace']
    v = np.array([-.8, -.2, .5, .9])
    once, twice = -v, -(-v)
    assert np.array_equal(twice, v) and np.array_equal(once, -v)
    out = dict(model='local tanh ring; previous-sense mirror is prescribed, not learned',
               linearized_radius={'0.85':.85, '1.0':1., '1.15':1.15},
               seam_check=dict(straight=v.tolist(), one=once.tolist(), two=twice.tolist()),
               label_collision=True, rows=rows)
    path = Path(__file__).parent / 'results/critical_prediction_probe_20261211.json'
    path.parent.mkdir(exist_ok=True)
    with path.open('x', encoding='utf-8') as f: json.dump(out, f, separators=(',', ':'))
    for gain in (.85, 1., 1.15):
        for scenario in ('matched', 'brief', 'persistent'):
            row = next(r for r in rows if r['n']==64 and r['gain']==gain and r['scenario']==scenario and r['initial']==.0001 and r['seed']==11)
            print('gain', gain, scenario, 'rms at 19/99/159',
                  *[round(row['trace'][t]['rms'], 6) for t in (19, 99, 159)], flush=True)


if __name__ == '__main__':
    main()
