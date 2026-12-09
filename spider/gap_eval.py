"""Closed-loop test of GAP rings (spider/gap_school.py): the spider builds whole webs on fresh frames with the GAP ring in place of the two
hand rules web.Spider.pick_gap (where the next radius goes) and widest_gap < GAPMAX (when the radii are done).
At the hub the ring feels the radii in the body frame (column 0 = ahead), runs THINK ticks (added to the web's clock), state carried from
the last visit; the ring arrow's angle + heading is the direction of the light the shelf eye then walks to, and the arrow's length a stands
for the widest gap (a = 0.8 w / 120 deg, so "done" is a < 0.24, the same 36 deg as the hand rule). The first radius goes where the spider
faces (nothing to choose). The spiral is laid by KEEP (hand teacher, or a shelf KEEP part with KEEP=name) so only the radii change.
  PARTS=hand,gap_avg_s1 MS=0.5,1,2,3 FRAMES=500-509 python spider/gap_eval.py -> spider/results/gap_eval_<tag>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library'); sys.path.insert(0, HERE); sys.path.insert(0, LIB)
import web as W, lib, gap_school as G
torch.set_num_threads(1)
STOP = os.environ.get('STOP', 'ring')                                # 'hand': keep the hand stop (widest gap < 36 deg), test only where the ring points
THINK, NRING = int(os.environ.get('THINK', '40')), int(os.environ.get('NRING', '16'))


class GapRing:
    def __init__(self, p, N, m, rng):
        self.N = N; self.st = G.strip(p, N, m, rng, plain=(m == 1.0)); self.h = None if G.ARCH == "eye" else self.st.zeros(1); self.m_last = None; self.hub = torch.zeros(1, 1)

    @torch.no_grad()
    def eye_step(self, x):
        """one tick of the eye-style ring (vision/stack.Stack, one layer), state carried: x [1, N] -> column read-outs [N]"""
        S = self.st
        if not hasattr(self, 'he'): self.he = torch.zeros(1, S.n)
        drive = x[:, S.col] * S.gin[:, 0] + S.bias
        self.he = (1 - G.PT.ALPHA) * self.he + G.PT.ALPHA * torch.tanh(S.A * self.he + self.he @ S.W.T + drive); return S.readout(self.he)[0, 0]

    @torch.no_grad()
    def feel(self, dirs_body):
        x = torch.tensor(G.touch(dirs_body, self.N), dtype=torch.float32)[None]; acc = []; L = len(G.COL)
        if G.ARCH == 'eye':
            for t in range(THINK):
                o = self.eye_step(x)
                if t >= THINK - G.SCORE: acc.append(o)
            self.m_last = G.arrow(torch.stack(acc).mean(0)).numpy(); return self.m_last
        for t in range(THINK):
            f = torch.stack([x, self.hub.expand(1, self.N) if G.HUB else torch.zeros_like(x)], -1)
            self.h, ar = self.st.step(self.h, f); o = ar[:, G.OUT::L, 0]; self.hub = o.mean(1, keepdim=True)
            if t >= THINK - G.SCORE: acc.append(o[0])
        self.m_last = G.arrow(torch.stack(acc).mean(0)).numpy(); return self.m_last


class GapSpider(W.Spider):
    def __init__(self, ring, *a, **k):
        super().__init__(*a, **k); self.ring = ring; self.calls = []

    def _read(self):
        if getattr(self, '_tick', None) != self.t:                  # one reading per hub visit (pick_gap and widest_gap share it)
            m = self.ring.feel([d - self.th for d in self.dirs]); self.t += THINK; self._tick = self.t; self._m = m
            self.calls.append(dict(t=self.t, n=len(self.dirs), a=G.decode(m, self.ring.N)[1], g=float(math.atan2(m[1], m[0]) + self.th), true_w=float(np.rad2deg(super().widest_gap()))))
        return self._m

    def pick_gap(self):
        if not self.dirs: return super().pick_gap()
        m = self._read(); g = math.atan2(m[1], m[0]) + self.th; return 30.0 * np.array([math.cos(g), math.sin(g)])

    def widest_gap(self):
        if STOP == 'hand': self._read(); return super().widest_gap()
        m = self._read(); return G.decode(m, self.ring.N)[1] / G.AMAX * G.WSAT


def keep_factory():
    name = os.environ.get('KEEP', 'hand')
    if name == 'hand': return W.keep_hand
    import keep_eval as KE
    return lambda: KE.keeper(lib.load(name), 1.0, None, name)


def main():
    a, b = os.environ.get('FRAMES', '500-509').split('-'); frames = range(int(a), int(b) + 1); MS = [float(v) for v in os.environ.get('MS', '0.5,1,2,3').split(',')]
    parts = os.environ.get('PARTS', 'hand').split(','); rows = []; t0 = time.time(); kf = keep_factory()
    for fs in frames:
        for name in parts:
            for m in ([1.0] if name == 'hand' else MS):
                rng = np.random.default_rng(fs * 10 + int(10 * m))
                if name == 'hand': sp = W.Spider(W.frame(fs), W.seer_factory(), kf, np.random.default_rng(fs))
                else: sp = GapSpider(GapRing(lib.load(name), NRING, m, rng), W.frame(fs), W.seer_factory(), kf, np.random.default_rng(fs))
                sp.run(); r = dict(part=name, m=m, frame=fs, **W.measure(sp))
                if name != 'hand': r['calls'] = sp.calls
                rows.append(r); print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != 'calls'}), f'{time.time() - t0:.0f}s', flush=True)
    out = f"{HERE}/results/gap_eval_{os.environ.get('TAG', '_'.join(parts))}.json"; json.dump(rows, open(out, 'w'), indent=1); print('wrote', out)


if __name__ == '__main__':
    main()
