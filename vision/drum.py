"""Drum world for the fly-vision ladder (vision/PLAN_flyvision.md, rung 3 onward).

A bug sits in the middle of a textured drum and sees it through the shelf motion eye: an eye ring of N columns, lamina (glam_s2) ->
medulla (gmed_port_s<k>_c13), frozen, density-averaged (vision/stack.py). The eye's wide-field number is the mean medulla read-out,
f ~ (slide of the scene, ommatidia per tick) / 0.5.

Two things turn the scene round the eye:
  self:  the bug's own turn. Command u in [-1, 1] (+ = turn left); the body follows with a lag, w(t+1) = w + (G_TURN u - w) / TAU.
         Turning left slides the scene to the right, so self-caused slide = -w.
  world: the drum turns by itself at d(t) (exafference: wind, a rotating drum, being carried).
Scene slide per tick v = d - w (|v| <= ~0.5 ommatidia per tick, the eye's trained range). Brightness as vision/motion.py scenes
(texture * gain + floor + noise); a new texture every 60-120 ticks.

Everything here is the world and the frozen eye; nothing is trained in this file.
  python vision/drum.py probe      -> step responses of the eye to self turns (lag and gain), results/drum_probe.json"""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'bug'))
os.environ['DERIV'] = '0'
import eye as E, stack as SK, motion as MO, cord
G_TURN, TAU, VMAX = 0.4, 3.0, 0.5
EYES = dict(s1='gmed_port_s1_c13', s5='gmed_port_s5_c13', s7='gmed_port_s7_c13', s6='gmed_port_s6_c13')
LAM = ('glam_s2', 2)


def eye_parts(k):
    pl = E.load(*LAM); seed = int(k[1:]); pm = E.load(EYES[k], seed); return pl, pm


class Drum:
    """B drums, each with its own texture, seen by one frozen eye at density m. step(u, d) -> eye number f [B] (and the true slides)."""
    def __init__(self, B, N=12, m=2.0, eye='s1', rng=None, kind='mixed', noise=0.03):
        self.rng = rng or np.random.default_rng(0); self.B, self.N, self.kind, self.noise = B, N, kind, noise
        pl, pm = eye_parts(eye); self.S = SK.Stack([pl, pm], N, m, self.rng, [False, True], jitter=True)
        self.state = self.S.init(B); self.w = np.zeros(B); self.sh = np.zeros(B); self.left = np.zeros(B, int); self.tex = [None] * B
        self.g = np.zeros(B); self.fl = np.zeros(B); self.front = None
        if os.environ.get('VEYE'):          # another eye, e.g. VEYE=med=gmed_still_s1,front=gphoto_s1 (front: a photoreceptor ring or 'hand')
            kv = dict(a.split('=') for a in os.environ['VEYE'].split(','))
            if 'med' in kv:
                self.S = SK.Stack([E.load(*LAM), E.load(kv['med'], 1)], N, m, self.rng, [False, True], jitter=True); self.state = self.S.init(B)
            if 'front' in kv:
                import photo as PH
                self.front = PH.Hand() if kv['front'] == 'hand' else PH.Learned(E.load(kv['front'], 1), m, self.rng, B)

    def _new(self, b):
        self.tex[b] = MO.texture(self.N, self.rng, self.kind); self.g[b] = self.rng.uniform(0.15, 0.4); self.fl[b] = self.rng.uniform(0.3, 0.6)
        self.left[b] = int(self.rng.integers(60, 121))

    @torch.no_grad()
    def step(self, u, d):
        """u [B] command, d [B] drum turn (ommatidia per tick) -> f [B] eye number, v [B] true slide this tick, w [B] own turn rate"""
        self.w = self.w + (G_TURN * np.clip(u, -1, 1) - self.w) / TAU; v = d - self.w; self.sh = self.sh + v
        x = np.zeros((self.B, self.N), np.float32)
        for b in range(self.B):
            if self.left[b] <= 0: self._new(b)
            self.left[b] -= 1
            x[b] = np.clip(self.fl[b] + self.g[b] * self.tex[b](self.sh[b]) + self.noise * self.rng.standard_normal(self.N), 0, 1)
        xt = torch.tensor(x)[..., None]
        if self.front is not None: xt = self.front(xt) if hasattr(self.front, 'S') else self.front(xt[..., 0])[..., None]   # learned ring takes [B, N, 1]
        o, self.state = self.S.step(xt, self.state)
        return o[:, 1].mean(-1).numpy(), v, self.w.copy()


def babble(B, T, rng, hold=(4, 30), amp=1.0):
    """motor babbling: piecewise-constant commands with ramps, as cord.line but faster changes"""
    u = np.zeros((B, T), np.float32)
    for b in range(B):
        t = 0
        while t < T:
            h = int(rng.integers(*hold)); u[b, t:t + h] = rng.uniform(-amp, amp) if rng.random() < 0.85 else 0.0; t += h
    return u


def drift(B, T, rng, vmax=0.3, p_on=0.6):
    """world turning: slow steps and ramps (cord.line), off in a share 1 - p_on of the drums"""
    d = vmax * cord.line(B, T, rng).numpy(); on = rng.random(B) < p_on; return d * on[:, None]


def record(B, T, rng, eye='s1', m=2.0, N=12, u=None, d=None, kind='mixed'):
    """run B drums for T ticks under commands u and drum turns d -> dict of [B, T] arrays (f eye, v slide, w own turn, u, d)"""
    u = np.zeros((B, T), np.float32) if u is None else u; d = np.zeros((B, T), np.float32) if d is None else d
    D = Drum(B, N, m, eye, rng, kind); F, V, W = [], [], []
    for t in range(T):
        f, v, w = D.step(u[:, t], d[:, t]); F.append(f); V.append(v); W.append(w)
    return dict(f=np.stack(F, 1), v=np.stack(V, 1), w=np.stack(W, 1), u=u, d=d)


def probe():
    """step responses: u = +-0.6 from tick 20, still drum; mean eye number per tick, and its lag behind the true slide"""
    rng = np.random.default_rng(5); res = {}
    for eye in EYES:
        for m in (1.0, 2.0, 3.0):
            B, T = 32, 80; u = np.zeros((B, T), np.float32); u[:16, 20:] = 0.6; u[16:, 20:] = -0.6
            r = record(B, T, rng, eye, m, u=u); f = r['f'][:16].mean(0) - r['f'][16:].mean(0); v = r['v'][:16].mean(0) - r['v'][16:].mean(0)
            lags = {L: float(np.corrcoef(f[20 + L:70], v[20:70 - L])[0, 1]) for L in range(0, 6)}
            gain = float(f[50:80].mean() / (v[50:80].mean() / VMAX))
            res[f'{eye}_m{m:g}'] = dict(gain=gain, best_lag=max(lags, key=lags.get), f=[round(float(a), 3) for a in f], v=[round(float(a), 3) for a in v])
            print(eye, m, 'gain', round(gain, 3), 'lag', max(lags, key=lags.get), flush=True)
    json.dump(res, open(f'{HERE}/results/drum_probe.json', 'w'), indent=1)


if __name__ == '__main__':
    probe() if sys.argv[1:] == ['probe'] else print(__doc__)
