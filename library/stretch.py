"""EVENT STRETCHER from shelf parts, no training (log 2026-12-13 01:30 and the entry after it; thread "Replace handwritten parts with trained
ones"). The event cell school failed 0/12 (small leaky cells learn feed-through filters), so the pulse stretcher is built by OPERATION:
a shelf relay LINE of L slices (default 6, relay_avg_s2) hears the event e on its join; the front half minus the back half of the line,
d = sum(x[:L/2]) - sum(x[L/2:]), is a high-pass (an event lights the front for ~L/2 ticks, then the back cancels it, and a slow drift
lights both halves alike). One copy of the trained compare part (library/compare_school.py) answers s(d, THETA): the stretched write.
  Stretcher(W, m, rng).step(e) -> u [W] in [0, 1] ((s + 1) / 2): ~1 for a few ticks after an unsigned event, ~0 otherwise
  python library/stretch.py   -> library/results/stretch_<relay>_<cmp>.json  (same lines and scores as event_school.test, unsigned)
Scores per density 0.5x-3x (2 fresh draws, 128 lines x 400 ticks): caught (>= 2 ticks >= .7 within HOLD + LAG ticks), quiet (<= .15 away
from events), split into big events (>= .5) and small (.3-.5)."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import density as DN, compare_school as CS, event_school as ES, lib
DN.KEEP_HEAR = False
L, THETA, WIN = int(os.environ.get('SL', '6')), float(os.environ.get('THETA', '0.2')), int(os.environ.get('WIN', '6'))


class Stretcher:
    def __init__(self, W, m=1.0, rng=None, relay='relay_avg_s2', cmp='compare_g4_avg_s2', n=L, theta=THETA):
        rng = rng if rng is not None else np.random.default_rng(0)
        self.line = DN.DenseStrip([None] + [lib.load(relay)] * n, m, True, rng); self.h = self.line.zeros(W); self.n = n
        self.c = CS.Comparator(lib.load(cmp), W, m, rng, lib.meta(cmp)['port']['gain']); self.th = np.full(W, theta, np.float32); self.z = np.zeros(W, np.float32)
    @torch.no_grad()
    def step(self, e):
        e = np.asarray(e, np.float32); self.h, ar = self.line.step(self.h, torch.tensor(np.stack([e, self.z], 1))[:, None])
        x = ar[:, 1:, 0].numpy(); k = self.n // 2; d = np.clip(x[:, :k].sum(1) - x[:, k:].sum(1), 0, 1)
        return (self.c.step(d, self.th) + 1) / 2


@torch.no_grad()
def test(relay, cmp):
    rows = {}
    for m in (0.5, 1.0, 2.0, 3.0):
        r = dict(big=[], small=[], quiet=[])
        for dr in range(2):
            rng = np.random.default_rng(800 + 31 * dr + int(10 * m)); e, y, on = ES.lines(128, 400, rng); e = np.abs(e); on = np.abs(on)
            S = Stretcher(128, m, rng, relay, cmp); u = np.stack([S.step(e[:, t]) for t in range(e.shape[1])], 1); B, T = u.shape
            quiet = np.ones((B, T), bool); quiet[:, :8] = False
            for b in range(B):
                for t in np.nonzero(on[b])[0]:
                    ok = (u[b, t:t + WIN + 2] >= 0.7).sum() >= 2; r['big' if e[b, t] >= 0.5 else 'small'].append(ok)
                    quiet[b, max(0, t - 1):t + WIN + 4] = False
            r['quiet'].append(float((u <= 0.15)[quiet].mean()))
        rows[f'm{m:g}'] = {k: round(float(np.mean(v)), 3) for k, v in r.items()}
    return rows


if __name__ == '__main__':
    out = {}
    for relay in os.environ.get('RELAYS', 'relay_avg_s2,relay_avg_s3').split(','):
        for cmp in ('compare_g4_avg_s1', 'compare_g4_avg_s2', 'compare_g4_avg_s3'):
            out[f'{relay}+{cmp}'] = test(relay, cmp); print(relay, cmp, json.dumps(out[f'{relay}+{cmp}']), flush=True)
    os.makedirs(f'{HERE}/results', exist_ok=True)
    json.dump(dict(L=L, theta=THETA, win=WIN, rows=out), open(f'{HERE}/results/stretch_L{L}_th{THETA:g}.json', 'w'), indent=1)
