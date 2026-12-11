"""Probe whether the existing fly eye carries range at the rejoin port."""
import argparse
import itertools
import json
import math
from pathlib import Path

import numpy as np
import torch

import fly as F
import loomcell as loom

GAPS = (0.049, 0.065, 0.095, 0.13, 0.164, 0.207)
BEARINGS = (-0.66, -0.29, -0.035, 0.035, 0.29, 0.66)
CONTRASTS = (0.6, 0.3)
BASELINES = (0.005, 0.010, 0.020)
SEEDS = (1, 2, 3)
HOLD = 64


def target(gap, bearing):
    return gap * np.array([math.cos(bearing), math.sin(bearing)])


def image(relative, radius=F.FR, contrast=0.6):
    gap = np.linalg.norm(relative)
    direction = np.r_[relative / gap, 0.0]
    return np.stack([F.ring_brightness(direction, gap, plane, radius=radius, contrast=contrast)
                     for plane in ('h', 'v')])


def unit(vector):
    norm = np.linalg.norm(vector)
    return vector / norm if norm > 1e-8 else None


def estimate(origins, rays):
    if any(ray is None for ray in rays):
        return None
    matrix = np.column_stack((rays[0], -rays[1]))
    if abs(np.linalg.det(matrix)) < 1e-8:
        return None
    first, second = np.linalg.solve(matrix, origins[1] - origins[0])
    if min(first, second) <= 0:
        return None
    point = origins[0] + first * rays[0]
    return float(np.linalg.norm(point - origins.mean(axis=0)))


def read_eye(eye, frames):
    # Each endpoint gets a full hold, including the second view after a late change.
    eye.h.zero_()
    rays = []
    for frame in frames:
        for _ in range(HOLD):
            output = eye.step(frame)
        rays.append(unit(output) if float(np.max(frame)) > 0.05 + 1e-6 else None)
    return rays


def parallax(eyes):
    rows = []
    for gap, bearing, baseline, contrast in itertools.product(GAPS, BEARINGS, BASELINES, CONTRASTS):
        origins = np.array([[0, -baseline / 2], [0, baseline / 2]])
        relative = target(gap, bearing) - origins
        frames = [image(direction, contrast=contrast)[0] for direction in relative]
        exact = estimate(origins, [unit(vector) for vector in relative])
        errors = [abs(exact - gap)]
        for eye in eyes:
            recovered = estimate(origins, read_eye(eye, frames))
            errors.append(abs(recovered - gap) if recovered is not None else None)
        rows.append(dict(gap=gap, bearing=bearing, baseline=baseline, contrast=contrast,
                         error=dict(zip(('exact', '1', '2', '3'), errors))))
    return rows


def parallax_controls(eyes):
    origins = np.array([[0, -0.01], [0, 0.01]])
    relative = target(0.13, 0.29) - origins
    rays = np.stack([unit(vector) for vector in relative])
    reflection = np.array([1, -1])
    straight = estimate(origins, rays)
    one = estimate(origins * reflection, rays * reflection)
    two = estimate(origins * reflection * reflection, rays * reflection * reflection)
    swapped = estimate(origins[::-1], rays[::-1])
    assert np.allclose([straight, one, two, swapped], 0.13, atol=1e-12, rtol=0)
    frames = [image(relative[0])[0], image(relative[1], contrast=0)[0]]
    occluded = [estimate(origins, read_eye(eye, frames)) for eye in eyes]
    assert all(value is None for value in occluded)
    return dict(straight=straight, one_seam=one, two_seams=two, swapped=swapped,
                occluded=occluded)


def alias():
    # A translated observer sees a stationary small target and a moving larger
    # target on the same ray. Scale both radius and relative displacement by two.
    observer = np.column_stack([np.zeros(65), np.linspace(-0.01, 0.01, 65)])
    stationary_world = target(0.095, 0.29)
    moving_world = 2 * stationary_world - observer
    small = np.stack([image(delta, radius=0.006) for delta in stationary_world - observer])
    large = np.stack([image(delta, radius=0.012) for delta in moving_world - observer])
    still_small = image(stationary_world, radius=0.006)
    still_large = image(2 * stationary_world, radius=0.012)
    return dict(static_port_cue=[0., 0.475], static_ring_delta=float(np.max(abs(still_small - still_large))),
                moving_ring_delta=float(np.max(abs(small - large))),
                observer_span=0.02, samples=len(observer))


@torch.no_grad()
def looming():
    conditions = list(itertools.product(GAPS, BEARINGS, [F.FR], CONTRASTS))
    conditions.extend(itertools.product([0.13], BEARINGS, [F.FR / 2, F.FR * 1.5], [0.6]))
    conditions.extend(itertools.product([0.13], BEARINGS, [F.FR], [0.0]))
    fields = np.stack([F.loom_input(*image(target(gap, bearing), radius, contrast))
                       for gap, bearing, radius, contrast in conditions])
    signals = torch.from_numpy(fields.astype(np.float32))[:, None, :].repeat(1, HOLD, 1)
    responses = []
    for seed in SEEDS:
        part = F.lib.load(f'loom_avg_s{seed}')
        result = loom.run(part, signals, rng=np.random.default_rng(2000 + seed))
        responses.append(result[:, -1].tolist())
    return [dict(gap=gap, bearing=bearing, radius=radius, contrast=contrast,
                 field=field.tolist(), cruise=list(cruise))
            for (gap, bearing, radius, contrast), field, cruise in zip(conditions, fields, zip(*responses))]


def summarize(rows, loom_rows):
    summaries = []
    for baseline, contrast, arm in itertools.product(BASELINES, CONTRASTS, ('exact', '1', '2', '3')):
        pool = [row for row in rows if row['baseline'] == baseline and row['contrast'] == contrast]
        for subset, cases in [('all', pool), ('centred', [r for r in pool if abs(r['bearing']) < 0.06])]:
            errors = [r['error'][arm] for r in cases if r['error'][arm] is not None]
            median, p90 = np.quantile(errors, [0.5, 0.9]).tolist() if errors else (None, None)
            summaries.append(dict(baseline=baseline, contrast=contrast, arm=arm, subset=subset,
                                  valid=len(errors), total=len(cases), median=median, p90=p90,
                                  passed=len(errors) == len(cases) and median <= 0.01 and p90 <= 0.02))
    spans = {}
    for contrast in CONTRASTS:
        far = [row['cruise'] for row in loom_rows
               if row['gap'] >= 0.095 and row['radius'] == F.FR and row['contrast'] == contrast]
        spans[str(contrast)] = dict(min=np.min(far, axis=0).tolist(), max=np.max(far, axis=0).tolist(),
                                   span=np.ptp(far, axis=0).tolist())
    return dict(parallax=summaries, loom_far=spans)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('provide a new output path')
    eyes = [F.Eye(seed) for seed in SEEDS]
    rows = parallax(eyes)
    loom_rows = looming()
    summary = summarize(rows, loom_rows)
    with args.output.open('x', encoding='utf-8') as file:
        json.dump(dict(summary=summary, alias=alias(), controls=parallax_controls(eyes),
                       parallax=rows, loom=loom_rows), file, indent=1, allow_nan=False)
    print(json.dumps(summary['loom_far']))
    for row in summary['parallax']:
        if row['subset'] == 'all':
            print(json.dumps(row))


if __name__ == '__main__':
    main()
