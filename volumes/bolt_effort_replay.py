"""Replay archived BOLT disagreement events through frozen effort fields.

This compares an existing exact counter to a leaky learned field on unchanged
sensor streams; it does not install a handwritten rule in a creature.
"""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'library'))
import fieldpart as fp
import port as pt

torch.set_num_threads(1)
ARCHIVE = 'volumes/results/bolt-compiled-senses-2026-12-11.json.gz'


def load_archive(revision):
    raw = subprocess.run(['git', 'show', f'{revision}:{ARCHIVE}'], cwd=ROOT, check=True, capture_output=True).stdout
    return json.loads(gzip.decompress(raw))


def sequences(archive):
    cases = [r for r in archive['full']['runs'] if r['name'] != 'boundaries']
    assert len(cases) == 30
    T = max(len(r['trace']) for r in cases)
    assert all(len(r['trace']) == T for r in cases)
    u = np.zeros((len(cases), T), np.float32)
    fresh = np.zeros((len(cases), T), bool)
    held = np.zeros((len(cases), T), bool)
    charge = np.zeros((len(cases), T), np.float32)
    for i, row in enumerate(cases):
        slots = {name: row['program']['inputs'][name][0] for name in ('fresh', 'encoder_x', 'encoder_y', 'inertial_x', 'inertial_y')}
        for t, (trace, timeline) in enumerate(zip(row['trace'], row['timeline'])):
            flags = dict(timeline)
            fresh[i, t] = bool(flags[slots['fresh']])
            gap = int(trace[0])
            dx = int(flags[slots['encoder_x']]) - int(flags[slots['inertial_x']])
            dy = int(flags[slots['encoder_y']]) - int(flags[slots['inertial_y']])
            assert gap == dx*dx + dy*dy, 'archived output and inputs disagree'
            u[i, t] = .5 if gap >= 10000 else 0.
            charge[i, t] = float(trace[1])
            held[i, t] = bool(trace[2])
        if row['name'].startswith('slick_'):
            assert first(held[i]) == 27, 'unexpected BOLT exact event timing'
        else:
            assert not held[i].any(), 'unexpected BOLT quiet-case event'
    return cases, torch.tensor(u), torch.tensor(fresh), held, charge


@torch.no_grad()
def simulate(part, u, fresh, density, placement):
    st = fp.CloudStrip([None, part, part], density, np.random.default_rng(placement), sigma=.05)
    h = st.zeros(len(u)); output = []
    for t in range(u.shape[1]):
        fields = torch.stack([u[:, t], torch.zeros_like(u[:, t])], -1)[:, None]
        candidate, _ = st.step(h, fields)
        h = torch.where(fresh[:, t, None], candidate, h)
        output.append(st.arrows(h)[:, 1, 0].clone())
    # Instantaneous frozen-input Jacobians at selected final states, not
    # fixed-point or closed-loop stability claims.
    nf = ~st.isf
    matrices = st.W[nf][:, nf] + torch.diag(st.A[nf])
    rho = []
    for i in range(len(u)):
        z = st.A * h[i] + st.W @ h[i] + st.base
        derivative = 1 - torch.tanh(z[nf]) ** 2
        J = (1-pt.ALPHA)*torch.eye(int(nf.sum())) + pt.ALPHA*derivative[:, None]*matrices
        rho.append(float(torch.linalg.eigvals(J.double()).abs().max()))
    return torch.stack(output, 1).numpy(), rho


def first(mask):
    at = np.flatnonzero(mask)
    return int(at[0]) if len(at) else None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--revision', default='origin/main')
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    # Resolve a moving ref once, so archived data provenance is reproducible.
    revision = subprocess.run(['git', 'rev-parse', args.revision], cwd=ROOT, check=True,
                              capture_output=True, text=True).stdout.strip()
    cases, u, fresh, held, charge = sequences(load_archive(revision))
    rows = []
    for seed in (1, 2, 3):
        part = fp.load(f'effort_lp94_s{seed}')
        for density in (.5, 1., 2., 3.):
            for placement in (11, 29, 47):
                result, rho = simulate(part, u, fresh, density, placement)
                for i, case in enumerate(cases):
                    tick = first(result[i] >= .08)
                    exact = first(held[i])
                    rows.append(dict(name=case['name'], seed=seed, density=density, placement=placement,
                                     threshold_tick=tick, exact_event_tick=exact, final_rho=rho[i],
                                     input=u[i].tolist(), fresh=fresh[i].tolist(),
                                     output=result[i].tolist(), exact_charge=charge[i].tolist(),
                                     exact_held=held[i].tolist()))
                print('seed', seed, 'density', density, 'placement', placement, flush=True)
    out = dict(revision=revision, archive=ARCHIVE, threshold=.08, input_high=.5,
               note='Fixed BOLT twin replay. Comparator/freshness are hand-written; no event latch in field.', rows=rows)
    with args.out.open('x', encoding='utf-8') as f: json.dump(out, f, separators=(',', ':'), allow_nan=False)
    for density in (.5, 1., 2., 3.):
        r = [x for x in rows if x['density']==density]
        slick = [x for x in r if x['name'].startswith('slick_')]
        quiet = [x for x in r if not x['name'].startswith('slick_')]
        delays = [x['threshold_tick']-x['exact_event_tick'] for x in slick if x['threshold_tick'] is not None and x['exact_event_tick'] is not None]
        print('density', density, 'slick', sum(x['threshold_tick'] is not None for x in slick), '/', len(slick),
              'quiet', sum(x['threshold_tick'] is not None for x in quiet), '/', len(quiet),
              'delay range ticks', (min(delays), max(delays)) if delays else None, flush=True)


if __name__ == '__main__':
    main()
