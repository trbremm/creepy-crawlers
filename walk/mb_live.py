"""Live learning exam for the mushroom-body schools (owner, 2026-12-05: "I think they will be good for live learning"). No retraining: the
models trained in episodes (mbschool.py, mb2.py) are run on one long stream where nothing resets.
  python mb_live.py   -> results/mb_live.json
Stream (500 streams x 600 encounters): a pool of 8 odours; at each encounter a random pool odour is met (noise sd 0.15 as in training). Each
encounter: with prob. 0.02 the met odour first FLIPS its meaning (unannounced); with prob. 0.005 it is retired and replaced by a fresh odour; then
the model answers, and with prob. 0.3 the encounter is 'tasted' (dopamine = current meaning, after the answer, as in training).
Scores: 'right' on encounters whose current meaning has been tasted since its last flip / birth; 'stale' on encounters after a flip but before
any new taste (an associative learner should be wrong there); recovery: right on the 1st / 2nd / 3rd encounter after the first new taste."""
import json, glob, os
import numpy as np, torch
from mbschool import HERE, DEV, DIN, NOISE, kc_layer, Rule, GRU
from mb_eigen import load


def stream(B=500, T=600, P=8, pflip=0.02, pnew=0.005, ptaste=0.3, seed=55, ptrue=1.0, full=False):
    """ptrue < 1: each taste tells the truth only with probability ptrue (else the opposite); extra random draws only then, so ptrue = 1
    reproduces earlier streams exactly (mb3.py, LOG 2026-12-05 21:xx)."""
    g = np.random.default_rng(seed); od = g.standard_normal((B, P, DIN)); val = np.where(g.random((B, P)) < 0.5, -1.0, 1.0)
    known = np.zeros((B, P), bool); since = np.full((B, P), -1)                                      # since = encounters since the first new taste
    X = np.zeros((B, T, DIN)); D = np.zeros((B, T)); Y = np.zeros((B, T)); S = np.zeros((B, T), int); R = np.full((B, T), -1)
    I = np.zeros((B, T), int); N = np.zeros((B, T), bool)                                           # which pool odour was met; was it new (full=True only)
    for t in range(T):
        i = g.integers(0, P, B); b = np.arange(B)
        I[:, t] = i
        new = g.random(B) < pnew; N[:, t] = new; od[b[new], i[new]] = g.standard_normal((new.sum(), DIN)); val[b[new], i[new]] = np.where(g.random(new.sum()) < 0.5, -1.0, 1.0)
        known[b[new], i[new]] = False; since[b[new], i[new]] = -1
        fl = (g.random(B) < pflip) & ~new; val[b[fl], i[fl]] *= -1; since[b[fl], i[fl]] = np.where(known[b[fl], i[fl]], -2, -1); known[b[fl], i[fl]] = False   # -2: flipped, not yet re-tasted
        X[:, t] = od[b, i] + NOISE * g.standard_normal((B, DIN)); Y[:, t] = val[b, i]
        S[:, t] = np.where(known[b, i], 1, np.where(since[b, i] == -2, 2, 0)); R[:, t] = np.where(known[b, i], since[b, i], -1)
        tasted = g.random(B) < ptaste; D[:, t] = np.where(tasted, val[b, i], 0.0)
        if ptrue < 1: lie = g.random(B) >= ptrue; D[:, t] = np.where(lie, -D[:, t], D[:, t])
        since[b, i] = np.where(known[b, i], since[b, i] + 1, since[b, i]); first = tasted & ~known[b, i]
        known[b[first], i[first]] = True; since[b[first], i[first]] = 0
    if full: return D, Y, S, R, I, N                                                               # numpy, for mb_ideal.py
    f = lambda a, dt=torch.float32: torch.tensor(a, dtype=dt, device=DEV); return f(X), f(D), f(Y), f(S, torch.long), f(R, torch.long)


@torch.no_grad()
def score(out, Y, S, R):
    right = (torch.sign(out) == Y).float() + 0.5 * (out == 0).float(); r = dict(right=float(right[S == 1].mean()), stale_right=float(right[S == 2].mean()))
    for k in (1, 2, 3): r[f'recovery_{k}'] = float(right[(S == 1) & (R == k - 1)].mean())   # k-th encounter after the first new taste
    late = torch.zeros_like(S, dtype=torch.bool); late[:, 400:] = True; r['right_last_200'] = float(right[(S == 1) & late].mean())
    return r


if __name__ == '__main__':
    torch.set_grad_enabled(False)                                                                 # mb_eigen switches gradients on at import
    X, D, Y, S, R = stream(); J = kc_layer(200); out = {}
    print(f"scored encounters {int((S == 1).sum())}, stale {int((S == 2).sum())}", flush=True)
    m = Rule().to(DEV)
    for mode in ('hand', 'none'): out[mode] = score(m(X, D, J, mode), Y, S, R)
    for f in sorted(glob.glob(f'{HERE}/runs/mb_*_[0-9].pt')):
        name = os.path.basename(f)[:-3]
        if 'gru' in name: m = GRU().to(DEV); m.load_state_dict(torch.load(f, map_location=DEV)['state']); o = m(X, D)
        else: m = load(f).to(DEV); o = m(X, D, J)
        out[name] = score(o, Y, S, R)
    for k, v in out.items(): print(f"{k:16s} right {v['right']:.0%} (last 200: {v['right_last_200']:.0%})  stale {v['stale_right']:.0%}  recovery 1/2/3: {v['recovery_1']:.0%} {v['recovery_2']:.0%} {v['recovery_3']:.0%}", flush=True)
    json.dump(out, open(f'{HERE}/results/mb_live.json', 'w'), indent=1)
