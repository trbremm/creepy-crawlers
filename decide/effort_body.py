"""Effort in the meadow's body (log 2026-12-09 effort into fatigue; owner "do it" to: effort feeds the decision volume's fatigue).

The hilly meadow (meadow.py, HILLS=1): a height field of a few round hills per world; the bug feels the grade g along its heading
(+ = uphill). Without effort the motor pushes as told and the ground speed drops uphill and rises downhill: v = drive (1 - KG g).
The effort layer sits between the brain's speed command and the motor (a body layer, as in the biped): the shelf EFFORT CELL
(effort_lp94_s<seed>, biped/effort_cell.py: a trained field low-pass, read through its calibration probe) low-passes
u = clip(CS g + CE (command - ground speed), +-.5), and the motor drive becomes command x D, D = clip(1 + KD E, 0.4, 1.8).
Fatigue (the body's) is paid for the DRIVE, not the ground speed: + TIRE drive^2 per s. On a flat meadow with no effort drive = speed,
so HILLS=0 EFFORT=none is the old meadow exactly.
Senses added: 'grade' (felt slope) and 'drive' (the motor's own copy of how hard it pushes: an efference copy). The fatigue counter
(integrator.Drives) counts UP spikes from the speed sense (FEED=speed, old) or from the drive copy (FEED=drive): effort into fatigue."""
import os, sys, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (os.path.join(ROOT, 'library'), os.path.join(ROOT, 'biped')):
    if p not in sys.path: sys.path.insert(0, p)
KG, CS, CE, KD = (float(os.environ.get(k, d)) for k, d in (('KG', '1.0'), ('ECS', '1.2'), ('ECE', '0.5'), ('EKD', '1.6')))
NHILL, HA, HS = 4, 1.4, 2.2                                       # hills per world, height, width (grades up to about .4)


def hills(rng, R):
    a = rng.uniform(0, 2 * np.pi, NHILL); d = R * 0.85 * np.sqrt(rng.uniform(0, 1, NHILL))
    return np.stack([d * np.cos(a), d * np.sin(a), rng.uniform(0.5, 1.0, NHILL) * HA * rng.choice([-1, 1], NHILL, p=[0.3, 0.7])], -1)   # x, y, height (30% hollows)


def grad(H, p):
    """H [W, K, 3], p [W, 2] -> height gradient [W, 2]"""
    d = p[:, None] - H[..., :2]; e = H[..., 2] * np.exp(-(d ** 2).sum(-1) / (2 * HS ** 2))
    return (-(d / HS ** 2) * e[..., None]).sum(1)


def height(H, x, y):
    d2 = (x[..., None] - H[..., 0]) ** 2 + (y[..., None] - H[..., 1]) ** 2
    return (H[..., 2] * np.exp(-d2 / (2 * HS ** 2))).sum(-1)


class Effort:
    """W effort cells (one per world) at density m: the shelf field cell, batched; kind 'hand' = the exact low-pass; 'none' = E = 0"""
    def __init__(self, W, kind='part', m=1.0, seed=1, rng=None):
        self.kind, self.W = kind, W; self.y = np.zeros(W); self.E = np.zeros(W); self.scale = 1.0
        if kind == 'part':
            import fieldpart as FP, port as PT
            p = FP.load(os.environ.get('EPART', 'effort_lp94_s{s}').format(s=min(seed, 3))); FP.use(m, rng or np.random.default_rng(0))
            self.st = PT.Strip([None, p, p]); FP.plain(); self.h = self.st.zeros(W)
            with torch.no_grad():                                         # calibration probe (no training): hold +-.5 on this cloud
                top = []
                for u in (0.5, -0.5):
                    h = self.st.zeros(1)
                    for _ in range(150): h, ar = self.st.step(h, torch.tensor([[[u, 0.0]]], dtype=torch.float32))
                    top.append(abs(float(ar[0, 1, 0])))
            self.scale = 0.5 / max(0.2, float(np.mean(top)))

    def step(self, u):
        if self.kind == 'none': return self.E
        if self.kind == 'hand': self.y = np.clip(0.94 * self.y + 0.06 * u, -.5, .5); self.E = self.y; return self.E
        with torch.no_grad():
            f = torch.tensor(np.stack([u, np.zeros_like(u)], -1)[:, None], dtype=torch.float32); self.h, ar = self.st.step(self.h, f)
        self.E = self.scale * ar[:, 1, 0].numpy().astype(float); return self.E
