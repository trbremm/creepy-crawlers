"""One-step singular-vector perturbations of BOLT effort-field replays."""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np
import torch
from bolt_effort_replay import ROOT, fp, pt, sequences, load_archive


@torch.no_grad()
def probe(part, u, fresh, density, placement):
    strip = fp.CloudStrip([None, part, part], density, np.random.default_rng(placement), sigma=.05)
    x = strip.zeros(len(u)); twin = None
    mask = ~strip.isf; count = torch.zeros(len(u), dtype=torch.int64)
    ratios = {n: [None] * len(u) for n in (1, 10)}
    recurrent = strip.W[mask][:, mask] + torch.diag(strip.A[mask])
    for tick in range(u.shape[1]):
        if tick == 40:
            z = x * strip.A[None, :] + x @ strip.W.T + strip.base[None, :]
            deriv = 1 - torch.tanh(z[:, mask])**2
            J = ((1-pt.ALPHA)*torch.eye(int(mask.sum()))[None, :, :] +
                 pt.ALPHA*deriv[:, :, None]*recurrent[None, :, :])
            _, singular, vh = torch.linalg.svd(J)
            direction = torch.zeros_like(x); direction[:, mask] = vh[:, 0, :]
            twin = x + 1e-4 * direction
            initial = torch.linalg.vector_norm((twin-x)[:, mask], dim=1)
            radius = torch.linalg.eigvals(J.double()).abs().amax(dim=1)
        f = torch.stack([u[:, tick], torch.zeros_like(u[:, tick])], -1)[:, None]
        x1, _ = strip.step(x, f)
        x = torch.where(fresh[:, tick, None], x1, x)
        if twin is not None:
            t1, _ = strip.step(twin, f)
            twin = torch.where(fresh[:, tick, None], t1, twin)
            count += fresh[:, tick].to(torch.int64)
            measured = torch.linalg.vector_norm((twin-x)[:, mask], dim=1) / initial
            for n in (1, 10):
                for i in torch.nonzero((count == n) & fresh[:, tick]).flatten().tolist():
                    ratios[n][i] = float(measured[i])
    return ratios, singular[:, 0].tolist(), radius.tolist()


def main():
    p = argparse.ArgumentParser(); p.add_argument('--revision', default='origin/main')
    p.add_argument('--out', type=Path, required=True); args = p.parse_args()
    rev = subprocess.run(['git', 'rev-parse', args.revision], cwd=ROOT, check=True,
                         capture_output=True, text=True).stdout.strip()
    cases, u, fresh, _, _ = sequences(load_archive(rev)); rows = []
    for seed in (1, 2, 3):
        part = fp.load(f'effort_lp94_s{seed}')
        for density in (.5, 1., 2., 3.):
            for placement in (11, 29, 47):
                ratios, singular, radius = probe(part, u, fresh, density, placement)
                for i, case in enumerate(cases):
                    rows.append(dict(name=case['name'], seed=seed, density=density, placement=placement,
                                     radius=radius[i], singular=singular[i], ratio1=ratios[1][i], ratio10=ratios[10][i]))
        print('completed seed', seed, flush=True)
    with args.out.open('x', encoding='utf-8') as f:
        json.dump(dict(revision=rev, injection_tick=40, epsilon=1e-4, rows=rows), f, separators=(',', ':'), allow_nan=False)
    for density in (.5, 1., 2., 3.):
        rr = [r for r in rows if r['density']==density and r['ratio10'] is not None]
        print('density', density, 'singular>1', sum(r['singular']>1 for r in rr),
              'first grows', sum(r['ratio1']>1 for r in rr), 'ten grows', sum(r['ratio10']>1 for r in rr),
              'max one-step error', max(abs(r['singular']-r['ratio1']) for r in rr), flush=True)


if __name__ == '__main__': main()
