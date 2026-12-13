"""Rung 5f: FIXATION with a hand two-point detector scaffold (owner's choice 12-13 10:33 on the Director card; thread "Direct the vision ladder").
Rungs 5a-5e (LOG 2026-12-13): no learned medulla reads a one-column figure's direction (21 schools <= 0.63); the band-pass lamina glam_bp carries
it; the compare-by-product is what the slice part does not learn (LESSONS L14). So the product is supplied by a named scaffold and the
rest of the loop is tested in a live body.
World (column units, 12 columns = one turn): a textured background slides at v_bg (wind), a small bar (1-1.5 columns, bright or dark) moves
at v_fig against it; the bug's body turns w (drum.py's body: w += (G_TURN u - w)/TAU) and sees everything at (world angle - heading).
Eye: frozen band-pass lamina glam_bp_s<L> at density m with jitter (learned, the 5c lead).
SCAFFOLDS (handwritten, named, each with its port and what would retire it):
  S1 two-point detector  emd_i = d_i h_(i+1) - h_i d_(i+1) + d_(i-1) h_i - h_(i-1) d_i on the lamina read-outs (h = L - LP5 L, d = h one tick back):
                         the product the slice part does not learn. Port: per-column motion. Retire: a part whose direction-under-figure >= this.
  S2 opposition map      e_i = LP6( -sgn(LP10 mean emd) * emd_i ); target = argmax_i e_i (a small leaky evidence map).
  S3 turn gain           u = clip(K * bearing / 6), bearing of the target column in (-6, 6]. Retire: shelf steer_s* (navigation/steer).
Arms (same worlds): 'twopoint' (S1-S3 on glam_bp), 'twopoint_old' (S1-S3 on shelf glam_s2), 'bright' (S3 on argmax |b - mean b|, brightness
contrast), 'shelf' (S3 on the shelf medulla's argmax |m - mean m|, glam_s2 + gmed_port_s1_c13), 'none' (u = 0).
Score: share of ticks with the figure within +-1 column of straight ahead (chance 3/12) after a 40-tick start; also mean |bearing|.
Conditions: 'oppose' (figure against the bg), 'camo' (figure moves with the bg: fixating it is a false alarm, should stay ~chance).
  LSEED=1 python -B vision/fixate.py -> results/fixate_l<L>.json  (EXPORT=1 writes docs/flyvision/fixate.json for the toy)"""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DERIV'] = '0'
import eye as E, stack as SK, motion as MO
torch.set_num_threads(1)
N, G_TURN, TAU = 12, 0.4, 3.0
LSEED, K = int(os.environ.get('LSEED', '1')), float(os.environ.get('K', '5'))
BOTH = float(os.environ.get('BOTH', '2'))
REL, TRACK = int(os.environ.get('REL', '1')), int(os.environ.get('TRACK', '0')); EV = float(os.environ.get('EV', '6'))   # evidence map leak (ticks)
B, T, START = int(os.environ.get('B', '64')), int(os.environ.get('T', '300')), 40


def wrap(a): return np.remainder(a + N / 2, N) - N / 2


class TwoPoint:
    """S1 + S2 scaffolds on any lamina read-out"""
    def __init__(self, B):
        self.lp5 = None; self.h = np.zeros((B, N)); self.w10 = np.zeros(B); self.e = np.zeros((B, N))
    def shift(self, w):
        """S4 (TRACK=1): the evidence map keeps its place in the world while the bug turns by w columns (eye frame moves by -w):
        linear-interpolated roll. Uses the body's true turn (a scaffold for the efference copy, forward cell F of rung 3)."""
        if not TRACK: return
        k = np.floor(w).astype(int); f = (w - k)[:, None]; e = self.e
        a = np.stack([np.roll(e[b], -k[b]) for b in range(len(w))]); c = np.stack([np.roll(e[b], -k[b] - 1) for b in range(len(w))])
        self.e = (1 - f) * a + f * c

    def __call__(self, L):
        if self.lp5 is None: self.lp5 = L.copy()
        self.lp5 += (L - self.lp5) / 5; h = L - self.lp5; d = self.h; self.h = h
        emd = d * np.roll(h, -1, 1) - h * np.roll(d, -1, 1) + np.roll(d, 1, 1) * h - np.roll(h, 1, 1) * d
        self.w10 += (emd.mean(1) - self.w10) / 10
        r = emd - emd.mean(1, keepdims=True) if REL else emd   # REL=1: motion RELATIVE to the shared flow (a fixated figure is still on the eye while the world slips)
        self.e += (-np.sign(self.w10)[:, None] * r - self.e) / EV
        return self.e.argmax(1)

    def evidence(self): return self.e


def run(arm, cond, m, rng, record=False):
    tex = [MO.texture(N, rng, 'mixed') for _ in range(B)]; g = rng.uniform(0.15, 0.4, B); fl = rng.uniform(0.3, 0.6, B)
    vbg = rng.choice([-1, 1], B) * rng.uniform(0.1, 0.25, B)
    vfig = vbg.copy() if cond == 'camo' else -np.sign(vbg) * rng.uniform(0.12, 0.24, B)
    amp = rng.choice([-1, 1], B) * rng.uniform(0.25, 0.5, B); wid = rng.uniform(0.5, 0.75, B)
    fig = rng.uniform(0, N, B); sh = np.zeros(B); psi = np.zeros(B); w = np.zeros(B); x = np.arange(N)
    lam = {'twopoint': f'glam_bp_s{LSEED}', 'both': f'glam_bp_s{LSEED}', 'twopoint_old': 'glam_s2', 'shelf': 'glam_s2'}.get(arm)
    S = None
    if lam: S = SK.Stack([E.load(lam, 2)] + ([E.load('gmed_port_s1_c13', 1)] if arm == 'shelf' else []), N, m, rng, [False, True][:1 + (arm == 'shelf')], jitter=True); st = S.init(B)
    tp = TwoPoint(B); bears, rec = [], []
    for t in range(T):
        sh += vbg; fig = np.remainder(fig + vfig, N)
        eye_bg = sh - psi; eye_fig = wrap(fig - psi)   # what the eye sees: the world rotated by the heading
        img = np.stack([fl[b] + g[b] * tex[b](eye_bg[b]) for b in range(B)])
        dd = wrap(x[None] - eye_fig[:, None]); img = np.clip(img + amp[:, None] * np.exp(-dd ** 2 / (2 * wid[:, None] ** 2)) + 0.03 * rng.standard_normal((B, N)), 0, 1)
        if S is not None:
            with torch.no_grad(): o, st = S.step(torch.tensor(img, dtype=torch.float32)[..., None], st)
            o = o.numpy()
        if arm in ('twopoint', 'twopoint_old'): tgt = tp(o[:, 0])
        elif arm == 'shelf': tgt = np.abs(o[:, 1] - o[:, 1].mean(1, keepdims=True)).argmax(1)
        elif arm == 'oracle': tgt = np.round(np.remainder(eye_fig, N)).astype(int) % N   # control: the true figure column (tests the loop, not the eye)
        elif arm == 'both':   # S5: brightness contrast picks candidates, the two-point opposition evidence (S1-S2) weighs them
            tp(o[:, 0]); cb = np.abs(img - img.mean(1, keepdims=True)); ev = tp.evidence(); ev = ev / (np.abs(ev).max(1, keepdims=True) + 1e-6)
            tgt = (cb * np.clip(1 + BOTH * ev, 0, None)).argmax(1)
        elif arm == 'bright': tgt = np.abs(img - img.mean(1, keepdims=True)).argmax(1)
        u = np.zeros(B) if arm == 'none' else np.clip(K * wrap(tgt.astype(float)) / 6, -1, 1)
        w = w + (G_TURN * u - w) / TAU; psi = psi + w; tp.shift(w)
        bears.append(wrap(fig - psi))
        if record: rec.append(dict(img=np.round(img[:4], 3).tolist(), fig=np.round(wrap(fig - psi)[:4], 3).tolist(), tgt=(tgt[:4].tolist() if arm != 'none' else None), u=np.round(u[:4], 3).tolist()))
    bb = np.abs(np.array(bears)[START:])
    out = dict(front=round(float((bb <= 1.0).mean()), 3), mean_abs_bearing=round(float(bb.mean()), 3))
    return (out, rec) if record else out


if __name__ == '__main__':
    res = dict(lseed=LSEED, K=K, B=B, T=T)
    for m in (1.0, 2.0, 3.0):
        for cond in ('oppose', 'camo'):
            for arm in ('twopoint', 'twopoint_old', 'bright', 'shelf', 'oracle', 'none'):
                r = run(arm, cond, m, np.random.default_rng(9000 + 10 * LSEED + int(m)))   # same worlds for every arm
                res[f'm{m:g}_{cond}_{arm}'] = r; print(m, cond, arm, r, flush=True)
    json.dump(res, open(f'{HERE}/results/fixate_l{LSEED}' + os.environ.get('FSUF', '') + '.json', 'w'), indent=1)
