"""Preplanned baselines and mirrored-body checks for gravity expectation."""
import json
from pathlib import Path
import numpy as np
from gravity_expectation_school import World, poses, RNG_TRAIN, RNG_TEST

w = World()
train = [(p, q, w.sample(p, q)) for p, q in poses(RNG_TRAIN, 512)]
test = [(p, q, w.sample(p, q)) for p, q in poses(RNG_TEST, 128)]
def rows(items):
    x, y = [], []
    for pitch, angles, row in items:
        for i in range(2):
            x.append([np.sin(angles[i]), np.cos(angles[i]), 1.])
            y.append(row['bias'][i])
    return np.array(x), np.array(y)
xt, yt = rows(train); xv, yv = rows(test)
coef = np.linalg.lstsq(xt, yt, rcond=None)[0]
result = dict(zero_rmse_nm=float(np.sqrt(np.mean(yv**2))),
              no_orientation_rmse_nm=float(np.sqrt(np.mean((xv@coef-yv)**2))),
              no_orientation_coefficients=coef.tolist())
mirrored = []
swapped = []
for pitch, angles, row in test:
    mirror = w.sample(-pitch, [-angles[1], -angles[0]])
    mirrored.append(np.array(mirror['bias']) + np.array(row['bias'][::-1]))
    swap = w.sample(pitch, [angles[1], angles[0]])
    swapped.append(np.array(swap['bias']) - np.array(row['bias'][::-1]))
result['physical_swap_bias_max_nm'] = float(np.max(np.abs(mirrored)))
result['physical_swap_bias_rmse_nm'] = float(np.sqrt(np.mean(np.square(mirrored))))
result['left_right_swap_max_nm'] = float(np.max(np.abs(swapped)))
base = json.loads((Path(__file__).parent / 'results/gravity_expectation_contact_20261211.json').read_text())
for i, weights in enumerate(base['weights']):
    weight = np.array(weights)
    errors = []
    for _, _, row in test:
        f = np.array(row['features'])
        # Reflection reverses gx and q. Signed projected components reverse,
        # scalar/invariant components are unchanged.
        once = f * [-1, -1, 1, 1, 1]
        twice = once * [-1, -1, 1, 1, 1]
        assert np.allclose(twice, f)
        errors.extend(((once @ weight + f @ weight) * 10).tolist())
    result[f'seed{i+1}_one_seam_antisymmetry_max_nm'] = float(np.max(np.abs(errors)))
path = Path(__file__).parent / 'results/gravity_expectation_controls_swap_20261211.json'
with path.open('x', encoding='utf-8') as f: json.dump(result, f, indent=1)
print(json.dumps(result, indent=2))
