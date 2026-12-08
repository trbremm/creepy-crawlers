"""Leg + multiplier (LOG 2026-12-08 13:20, prediction M3): a leg part's swing passes through a multiplier part whose other input is the stroke
gain g = 1 - 1.5 max(0, side s) (the reflex teacher's amplitude rule; computed by hand here). Turn test as school.leg_walk: 4 segments, wave
period 16, steer -0.5 / 0 / +0.5, 500 ticks; turn ratio = heading change / the teacher's.
  python library/legmult.py     -> library/results/legmult.json
Arms per leg seed: leg alone; leg x hand product (exact, no lag); twist join with the exact angle; leg x each multiplier part on the shelf;
twist join driven by each angle part (steer -> unit arrow at angle arccos g)."""
import os, sys, json, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, lib, school as S
import milli as M
from handcheck import teacher
TEACH = {-0.5: -5.42, 0.0: None, 0.5: 5.33}; STRAIGHT = 19.83


@torch.no_grad()
def walk(legp, multp, s, ns=4, P=16.0, steps=500, seed=0):
    rng = np.random.default_rng(seed); e = M.Millipede(ns); e.reset(int(rng.integers(1 << 30))); side, sg = e.side, e.sg
    lay, outs = S.LAYOUT['leg']; st = PT.Strip([None if c == 'F' else legp for c in lay]); h = st.zeros(e.n)
    tw = isinstance(multp, str) and multp.startswith('twist:'); ap = multp[6:] if tw else None
    if tw and ap != 'hand': ast = PT.Strip([None if c == 'F' else lib.load(ap) for c in lib.meta(ap)['port']['slots']]); ah = ast.zeros(e.n)
    if multp not in (None, 'hand') and not tw: ml, mo = lib.meta(multp)['port']['slots'], lib.meta(multp)['port']['out_slices']; mp = lib.load(multp); ms = PT.Strip([None if c == 'F' else mp for c in ml]); mh = ms.zeros(e.n)
    for t in range(steps):
        y = np.array([(-1) ** i * np.sin(2 * np.pi * (t - (i + 1)) / P) for i in range(ns)]) + 0.05 * rng.standard_normal(ns); sv = np.full(ns, s)
        f = S.leg_fields(y[sg], sv[sg], e.a, e.h, side); h, ar = st.step(h, torch.tensor(f, dtype=torch.float32)); act = ar[:, outs, 0].numpy().copy()
        g = 1 - 1.5 * np.maximum(0, side * sv[sg])
        if tw:                                                           # twist join: the swing's field slice turned by the control arrow's angle
            if ap == 'hand': ph = np.arccos(np.clip(g, -1, 1)); u = torch.tensor(np.stack([np.cos(ph), np.sin(ph)], 1), dtype=torch.float32)
            else: ah, aar = ast.step(ah, torch.tensor(np.stack([side * sv[sg], np.zeros(e.n)], 1)[:, None], dtype=torch.float32)); u = aar[:, 1]
            m = torch.tensor(np.stack([act[:, 0], np.zeros(e.n)], 1), dtype=torch.float32); act[:, 0] = PT.turn(m, u)[:, 0].numpy()
        elif multp == 'hand': act[:, 0] = act[:, 0] * g
        elif multp is not None:
            z = np.zeros_like(g); mf = torch.tensor(np.stack([np.stack([act[:, 0], z], 1), np.stack([g, z], 1)], 1), dtype=torch.float32)
            mh, mar = ms.step(mh, mf); act[:, 0] = mar[:, mo[0], 0].numpy()
        *_, info = e.step(act)
    return float(np.hypot(info['x'], info['y'])), float(info['heading'])


def main():
    res = []; mults = [None, 'hand', 'twist:hand'] + lib.shelf('cell', 'mult', ready=False) + ['twist:' + n for n in lib.shelf('cell', 'angle', ready=False)]
    for leg in ('leg_s2', 'leg_s3'):
        lp = lib.load(leg)
        for m in mults:
            r = {s: walk(lp, m, s) for s in (-0.5, 0.0, 0.5)}
            turn = min(abs(r[0.5][1]) / 5.33, abs(r[-0.5][1]) / 5.42); straight = r[0.0][0] / STRAIGHT
            res.append(dict(leg=leg, mult=m, turn_ratio=turn, straight_ratio=straight, raw={str(k): v for k, v in r.items()}))
            print(f'{leg} x {m}: turn {turn:.2f} straight {straight:.2f}', flush=True)
    json.dump(res, open(f'{HERE}/results/legmult.json', 'w'), indent=1)


if __name__ == '__main__':
    main()


@torch.no_grad()
def walk_gen(legp, nangle, s, ns=4, P=16.0, steps=500, seed=0):
    """leg swing x its gain number g through a twist join controlled by a general number-to-angle part (LOG 2026-12-08 14:29)"""
    rng = np.random.default_rng(seed); e = M.Millipede(ns); e.reset(int(rng.integers(1 << 30))); side, sg = e.side, e.sg
    lay, outs = S.LAYOUT['leg']; st = PT.Strip([None if c == 'F' else legp for c in lay]); h = st.zeros(e.n)
    ast = PT.Strip([None if c == 'F' else lib.load(nangle) for c in lib.meta(nangle)['port']['slots']]); ah = ast.zeros(e.n)
    for t in range(steps):
        y = np.array([(-1) ** i * np.sin(2 * np.pi * (t - (i + 1)) / P) for i in range(ns)]) + 0.05 * rng.standard_normal(ns); sv = np.full(ns, s)
        f = S.leg_fields(y[sg], sv[sg], e.a, e.h, side); h, ar = st.step(h, torch.tensor(f, dtype=torch.float32)); act = ar[:, outs, 0].numpy().copy()
        g = 1 - 1.5 * np.maximum(0, side * sv[sg])
        ah, aar = ast.step(ah, torch.tensor(np.stack([g, np.zeros(e.n)], 1)[:, None], dtype=torch.float32))
        act[:, 0] = PT.turn(torch.tensor(np.stack([act[:, 0], np.zeros(e.n)], 1), dtype=torch.float32), aar[:, 1])[:, 0].numpy()
        *_, info = e.step(act)
    return float(np.hypot(info['x'], info['y'])), float(info['heading'])
