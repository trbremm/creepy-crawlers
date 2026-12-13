"""Settling: a resampled part adjusts itself to the points it got (owner 2026-12-13 14:57: "Do the settling"; logs 2026-12-13 1057, 1126, 1203).

Below 1x a part behaves like its particular sample (L57); it usually still computes its answer but reads it wrongly from fewer points (L59).
Settling is offline, task-free and uses no teacher: the sample replays inputs its strip met during a remembered day, and fits multiplicative
gains so that its slice arrows match its own self at 1x (the same slots in a jitter-free 1x cloud) on those inputs. Rungs (L58):
  readout  one gain per point on how its slice's arrow is read (links untouched)
  point    one gain per point on all its incoming links
  link     one factor per link
Use: rec = Recorder(); wrap strips of a 1x day with rec.wrap(st) (fields are logged per strip in build order); then for the resampled
strips, settle(st, ref_1x, rec.inputs(i), mode). Opt-in: nothing in the shelf runtime calls this unless asked (bug_density.py SETTLE=)."""
import os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fieldpart as FP
STEPS = int(os.environ.get('SETTLE_STEPS', '150')); TREC = int(os.environ.get('SETTLE_TREC', '600'))


class Recorder:
    """logs the field inputs each wrapped strip receives, in wrap order (one list of [B, nf, 2] per strip)"""
    def __init__(self): self.log = []

    def wrap(self, st):
        rec = []; self.log.append(rec); orig = st.step
        def step(h, fields=None, noise=0.0):
            if len(rec) < TREC: rec.append(None if fields is None else fields.detach().clone())
            return orig(h, fields, noise)
        st.step = step; return st

    def inputs(self, i):
        r = self.log[i]
        if not r or r[0] is None: return None, len(r)
        return torch.stack(r, 1), len(r)                        # [B, T, nf, 2]


def _run(st, h, X, t0, T):
    out = []
    for t in range(T):
        h, ar = st.step(h, None if X is None else X[:, t0 + t]); out.append(ar)
    return torch.stack(out, 1)


@torch.enable_grad()
def settle(st, ref, X, mode='readout', steps=STEPS, crop=60, B=8, seed=0, T=None):
    """fit st's gains so that its arrows follow ref's on recorded inputs X [Bx, T, nf, 2] (or a free run of T ticks if X is None)"""
    rng = np.random.default_rng(seed); W0, rd0 = st.W.clone(), st.rd.clone()
    Tn = X.shape[1] if X is not None else (T or 200); crop = min(crop, Tn - 1)
    if crop < 8: return None
    with torch.no_grad():
        Bx = X.shape[0] if X is not None else 1; Y = _run(ref, ref.zeros(Bx), X, 0, Tn)
    shape = (st.N, 1) if mode in ('readout', 'point') else (st.N, st.N)
    e = torch.zeros(shape, requires_grad=True); opt = torch.optim.Adam([e], lr=0.05); last = None
    for it in range(steps):
        w0 = int(rng.integers(0, Tn - crop + 1)); idx = torch.tensor(rng.integers(0, Bx, min(B, Bx)))
        if mode == 'readout': st.rd = rd0 * (1 + torch.tanh(e))
        else: st.W = W0 * (1 + torch.tanh(e))
        # warm the state on the true prefix without gradient, then fit the crop
        with torch.no_grad():
            h = st.zeros(len(idx)); Xi = None if X is None else X[idx]
            for t in range(w0): h, _ = st.step(h, None if Xi is None else Xi[:, t])
        h = h.detach(); out = _run(st, h, Xi, w0, crop)
        loss = ((out - Y[idx, w0:w0 + crop]) ** 2)[:, 5:].mean(); opt.zero_grad(); loss.backward(); opt.step(); last = float(loss)
    if mode == 'readout': st.rd = (rd0 * (1 + torch.tanh(e))).detach()
    else: st.W = (W0 * (1 + torch.tanh(e))).detach()
    return last


def ref_of(slots, loop=False):
    """the part's own self at 1x: the same slots in a jitter-free 1x cloud"""
    return FP.CloudStrip(slots, 1.0, np.random.default_rng(0), sigma=0.0, loop=loop)
