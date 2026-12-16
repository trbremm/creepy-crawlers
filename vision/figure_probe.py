"""Rung 5 probe, figure from flow (vision/PLAN_flyvision.md; Director thread "Direct the vision ladder", overnight 12-13).
Can the frozen shelf motion eye (glam_s2 -> gmed_port_s1_c13, eye 12 columns, density 2) find a small thing that moves on its own against a
textured background, from its per-column motion read-outs alone?
World: background texture (motion.texture, mixed) sliding at v_bg; a figure (a bar of 1-1.5 columns, bright or dark, contrast 0.25-0.5) at its
own angle moving at v_fig. Conditions: STILL bg + moving figure; MOVING bg + figure moving relative to it; CAMOUFLAGE (figure moves WITH the
bg: nothing should pop out; control). Locators, each picks one column per tick (score = share of ticks within +-1 column of the figure, chance 3/12):
  raw     argmax_i |m_i - mean(m)|                      (local flow minus the shared flow)
  ratio   argmax_i |m_i - mean(m)| / L_i,  L_i = LP_20(|m_i|) + 0.05   (each column in its own loudness units: the BOLT ear / moire lesson)
  bright  argmax_i |b_i - mean(b)| (brightness contrast, no motion: the control that a static bar is also found by contrast)
  python -B vision/figure_probe.py   -> results/figure_probe.json"""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import drum as DR, eye as E, stack as SK, motion as MO
EYE = None   # hook: f(N, em, rng) -> (Stack, read-out layer)
LAST = {}   # the last world's speeds (vbg, vfig) for rung 5b's opposition probe
N = int(os.environ.get('FN', '12')); FW = float(os.environ.get('FW', '1'))   # eye columns; figure width scale (rung 5a follow-up)


def world(B, T, rng, cond, em=2.0, *, lamina='glam_s2', medulla='gmed_port_s1_c13'):
    if EYE is not None: S, RO = EYE(N, em, rng)   # rung 5e: another eye (e.g. a two-layer medulla), read-out layer RO
    else: S, RO = SK.Stack([E.load(lamina, 2), E.load(medulla, 1)], N, em, rng, [False, True], jitter=True), 1
    st = S.init(B)
    tex = [MO.texture(N, rng, 'mixed') for _ in range(B)]; g = rng.uniform(0.15, 0.4, B); fl = rng.uniform(0.3, 0.6, B)
    vbg = np.zeros(B) if cond == 'still' else rng.choice([-1, 1], B) * rng.uniform(0.1, 0.25, B)
    vrel = rng.choice([-1, 1], B) * rng.uniform(0.15, 0.3, B); vfig = vbg if cond == 'camo' else (vrel if cond == 'still' else (-np.sign(vbg) * np.abs(vrel) * 0.8 if cond == 'oppose' else vbg + vrel))   # oppose: rung 5b, figure 0.12-0.24 against the bg
    pos = rng.uniform(0, N, B); sh = np.zeros(B); amp = rng.choice([-1, 1], B) * rng.uniform(0.25, 0.5, B); wid = FW * rng.uniform(0.5, 0.75, B)
    x = np.arange(N); M, X, P = [], [], []; LAST.update(vbg=vbg, vfig=vfig)
    for t in range(T):
        sh += vbg; pos = np.remainder(pos + vfig, N)
        img = np.stack([fl[b] + g[b] * tex[b](sh[b]) for b in range(B)])
        dd = np.remainder(x[None] - pos[:, None] + N / 2, N) - N / 2; img = img + amp[:, None] * np.exp(-dd ** 2 / (2 * wid[:, None] ** 2))
        img = np.clip(img + 0.03 * rng.standard_normal((B, N)), 0, 1).astype(np.float32)
        o, st = S.step(torch.tensor(img)[..., None], st); M.append(o[:, RO].detach().numpy()); X.append(img); P.append(pos.copy())
    return np.stack(M, 1), np.stack(X, 1), np.stack(P, 1)


def score(pick, P):
    d = np.abs(np.remainder(pick - np.round(P) + N / 2, N) - N / 2); return float((d <= 1).mean())


def main():
    res = {}
    for em in (1.0, 2.0, 3.0):
        for cond in ('still', 'moving', 'camo'):
            rng = np.random.default_rng(77 + int(em)); M, X, P = world(96, 140, rng, cond, em); M, X, P = M[:, 20:], X[:, 20:], P[:, 20:]
            dev = np.abs(M - M.mean(-1, keepdims=True)); L = np.zeros_like(M); l = np.abs(M[:, 0])
            for t in range(M.shape[1]): l = l + (np.abs(M[:, t]) - l) / 20; L[:, t] = l
            r = dict(raw=score(dev.argmax(-1), P), ratio=score((dev / (L + 0.05)).argmax(-1), P),
                     bright=score(np.abs(X - X.mean(-1, keepdims=True)).argmax(-1), P))
            res[f'm{em:g}_{cond}'] = r; print(em, cond, {k: round(v, 3) for k, v in r.items()}, flush=True)
    json.dump(res, open(f'{HERE}/results/figure_probe' + os.environ.get('FSUF', '') + '.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
