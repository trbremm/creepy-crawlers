"""Finite-time neural perturbations on fixed archived BOLT sensor histories."""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np
import torch
from bolt_effort_replay import ROOT, fp, sequences, load_archive


@torch.no_grad()
def twin(part, u, fresh, density, placement):
    st = fp.CloudStrip([None, part, part], density, np.random.default_rng(placement), sigma=.05)
    normal = st.zeros(len(u)); other = None
    count = torch.zeros(len(u), dtype=torch.int64)
    measures = {k: [None] * len(u) for k in (1, 5, 10)}
    mask = ~st.isf
    rng = np.random.default_rng(20000 + placement)
    direction = torch.zeros(st.N)
    random = torch.tensor(rng.normal(size=int(mask.sum())), dtype=normal.dtype)
    direction[mask] = random / torch.linalg.vector_norm(random)
    for tick in range(u.shape[1]):
        if tick == 40:
            other = normal.clone() + 1e-4 * direction[None, :]
            initial = torch.linalg.vector_norm((other-normal)[:, mask], dim=1)
        f = torch.stack([u[:, tick], torch.zeros_like(u[:, tick])], -1)[:, None]
        updated, _ = st.step(normal, f)
        normal = torch.where(fresh[:, tick, None], updated, normal)
        if other is not None:
            updated_other, _ = st.step(other, f)
            other = torch.where(fresh[:, tick, None], updated_other, other)
            count += fresh[:, tick].to(torch.int64)
            ratio = torch.linalg.vector_norm((other-normal)[:, mask], dim=1) / initial
            for horizon in (1, 5, 10):
                for i in torch.nonzero((count == horizon) & fresh[:, tick]).flatten().tolist():
                    measures[horizon][i] = float(ratio[i])
    return measures


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--revision', default='origin/main')
    ap.add_argument('--out', type=Path, required=True); args = ap.parse_args()
    rev = subprocess.run(['git', 'rev-parse', args.revision], cwd=ROOT, check=True,
                         capture_output=True, text=True).stdout.strip()
    cases, u, fresh, _, _ = sequences(load_archive(rev))
    rows = []
    for seed in (1, 2, 3):
        part = fp.load(f'effort_lp94_s{seed}')
        for density in (.5, 1., 2., 3.):
            for placement in (11, 29, 47):
                result = twin(part, u, fresh, density, placement)
                for i, case in enumerate(cases):
                    rows.append(dict(name=case['name'], seed=seed, density=density, placement=placement,
                                     ratio1=result[1][i], ratio5=result[5][i], ratio10=result[10][i]))
        print('completed seed', seed, flush=True)
    with args.out.open('x', encoding='utf-8') as f:
        json.dump(dict(revision=rev, injection_tick=40, epsilon=1e-4, rows=rows), f, separators=(',', ':'), allow_nan=False)
    for density in (.5, 1., 2., 3.):
        found = [r['ratio10'] for r in rows if r['density']==density and r['ratio10'] is not None]
        print('density', density, 'complete', len(found), 'contract', sum(x<1 for x in found),
              'range', (round(min(found), 4), round(max(found), 4)) if found else None)


if __name__ == '__main__': main()
