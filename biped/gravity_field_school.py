"""Train a field volume from raw pose/gravity channels, without feature products.

Fixed-pose MuJoCo measurements provide training labels; this is not yet a
complete embodied nervous system or a trained strain sensor.
"""
import argparse
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch
from gravity_expectation_school import World, poses, RNG_TRAIN, RNG_TEST

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'library'))
import fieldpart as fp

torch.set_num_threads(1)


def data(seed, count):
    world = World(); x, y = [], []
    for pitch, angles in poses(seed, count):
        result = world.sample(pitch, angles)
        # Ideal body-frame gravity sensor values; no engineered products of
        # gravity and joint pose are presented to the cell.
        local_g = world.d.xmat[world.pelvis].reshape(3, 3).T @ world.m.opt.gravity / 9.81
        for i in range(2):
            x.append([angles[i], local_g[0], local_g[2]])
            y.append(result['bias'][i] / 50.)
    return torch.tensor(x, dtype=torch.float32), torch.tensor(y, dtype=torch.float32)


def run(part, x, density, rng, ticks=16):
    strip = fp.CloudStrip([None, part, part, None], density, rng, sigma=.05)
    state = strip.zeros(len(x)); output = []
    fields = torch.stack((torch.stack((x[:, 0], x[:, 1]), -1),
                          torch.stack((x[:, 2], torch.zeros_like(x[:, 2])), -1)), 1)
    for _ in range(ticks):
        state, arrow = strip.step(state, fields)
        output.append(arrow[:, 1, 0])
    return torch.stack(output, 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, required=True)
    ap.add_argument('--steps', type=int, default=800); ap.add_argument('--tag', default='screen'); args = ap.parse_args()
    xtrain, ytrain = data(RNG_TRAIN, 512); xtest, ytest = data(RNG_TEST, 128)
    torch.manual_seed(args.seed); rng = np.random.default_rng(4300 + args.seed)
    net = fp.FieldPart(args.seed); opt = torch.optim.Adam(net.parameters(), lr=.01)
    start = time.time()
    for step in range(args.steps):
        batch = torch.tensor(rng.integers(0, len(xtrain), 32))
        density = 1. if step < 100 else float(rng.choice([.5, 1., 2., 3.]))
        y = run(net, xtrain[batch], density, rng)
        loss = ((y[:, 8:] - ytrain[batch, None]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.)
        opt.step()
        if (step + 1) % 200 == 0:
            print(f'seed {args.seed} step {step+1} loss {loss.item():.5f} seconds {time.time()-start:.1f}', flush=True)
    scores = {}
    with torch.no_grad():
        for m in (.5, 1., 2., 3.):
            out = run(net, xtest, m, np.random.default_rng(1900 + int(m * 10)))[:, -1]
            err = (out - ytest) * 50.
            scores[str(m)] = dict(rmse_nm=float(torch.sqrt((err**2).mean())), max_nm=float(err.abs().max()))
    ready = all(scores[k]['rmse_nm'] <= 1 and scores[k]['max_nm'] <= 3 for k in ('1.0', '2.0', '3.0'))
    path = ROOT / f'biped/results/gravity_field_{args.tag}_s{args.seed}_20261211'
    if path.with_suffix('.pt').exists() or path.with_suffix('.json').exists(): raise FileExistsError(path)
    torch.save(dict(state=net.state_dict(), sheets=net.L, H=net.H), path.with_suffix('.pt'))
    path.with_suffix('.json').write_text(json.dumps(dict(seed=args.seed, steps=args.steps, scores=scores, ready=ready,
        input='raw hip angle and ideal body-frame gravity', output='expected joint torque / 50 Nm',
        limit='fixed-pose simulator labels, not an embodied sensor'), indent=2)+'\n')
    print(json.dumps(dict(seed=args.seed, ready=ready, scores=scores)), flush=True)


if __name__ == '__main__':
    main()
