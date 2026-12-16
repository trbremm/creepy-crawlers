"""One-sample input-port perturbation in archived BOLT effort-field replays."""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np
import torch
from bolt_effort_replay import ROOT, fp, sequences, load_archive


@torch.no_grad()
def response(part, u, fresh, density, placement):
    st = fp.CloudStrip([None, part, part], density, np.random.default_rng(placement), sigma=.05)
    x = st.zeros(len(u)); twin = None
    count = torch.zeros(len(u), dtype=torch.int64); started = torch.zeros(len(u), dtype=torch.bool)
    values = {n: [None] * len(u) for n in (1, 2, 5, 10)}
    mask = ~st.isf
    for tick in range(u.shape[1]):
        if tick == 40: twin = x.clone()
        ordinary = torch.stack([u[:, tick], torch.zeros_like(u[:, tick])], -1)[:, None]
        out, _ = st.step(x, ordinary)
        x = torch.where(fresh[:, tick, None], out, x)
        if twin is not None:
            trigger = fresh[:, tick] & ~started
            altered = ordinary.clone(); altered[trigger, 0, 0] += .05
            out2, _ = st.step(twin, altered)
            twin = torch.where(fresh[:, tick, None], out2, twin)
            started |= trigger
            count += (fresh[:, tick] & started).to(torch.int64)
            norm = torch.linalg.vector_norm((twin-x)[:, mask], dim=1)
            arrows = st.arrows(twin)[:, 1, 0] - st.arrows(x)[:, 1, 0]
            for n in (1, 2, 5, 10):
                for i in torch.nonzero((count == n) & fresh[:, tick]).flatten().tolist():
                    values[n][i] = dict(state_l2=float(norm[i]), output_delta=float(arrows[i]))
    return values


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
                result = response(part, u, fresh, density, placement)
                for i, case in enumerate(cases):
                    rows.append(dict(name=case['name'], seed=seed, density=density, placement=placement,
                                     at1=result[1][i], at2=result[2][i], at5=result[5][i], at10=result[10][i]))
        print('completed seed', seed, flush=True)
    with args.out.open('x', encoding='utf-8') as f:
        json.dump(dict(revision=rev, injection_tick=40, input_pulse=.05, rows=rows), f, separators=(',', ':'), allow_nan=False)
    for density in (.5, 1., 2., 3.):
        for slick in (False, True):
            rr = [r for r in rows if r['density']==density and r['name'].startswith('slick_')==slick and r['at10'] is not None]
            print('density', density, 'slick', slick, 'n', len(rr),
                  'mean abs out at 2/10', *[round(np.mean([abs(r[f'at{t}']['output_delta']) for r in rr]), 6) for t in (2, 10)], flush=True)


if __name__ == '__main__': main()
