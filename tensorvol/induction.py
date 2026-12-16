"""In-context recall (an induction head) as a volume: a travelling-wave context plus a strip-wide content-weighted mean (log 2026-12-13 13:24).

Task: a sequence of tokens; the current token appeared once before, at lag s; answer the token that followed it there. Tokens are arrows at
A evenly spaced angles (neighbours differ by 2 pi / A).

Volume: a strip of S ring slices, one slice per tick of lag. A token enters slice 0 through the field port (each point set to
cos(phi_j - psi)). Each tick, slice s+1 takes the density-averaged local mean of slice s (Gaussian kernel, width 0.3 rad, cut at 1.2 rad):
h_i <- sum_j K(phi_i - phi_j) h_j / sum_j K(phi_i - phi_j). Each slice is read by the port as the first-ripple arrow (2/n) sum h_j (cos, sin),
normalised to a direction. The transport is linear, so slice s reads M_s u for token arrow u (M_s a 2x2 matrix fixed by the draw).
Attention as a mean: weight_s = exp(beta q . k_s) for the key at slice s, value = the arrow at slice s-1 (the token that came next),
answer = sum w v / sum w, rounded to the nearest token. The match q . k is a product of two arrows: a twist (L98).
Transformer control: the same attention on the exact token arrows (M_s = identity), and the same with every token duplicated (must not change).

  python tensorvol/induction.py   -> tensorvol/results/induction.json
  WIDTH=0.6 TAG=_wide python tensorvol/induction.py   (control: a link kernel wider than the ½x point spacing)"""
import os, json, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
S, N0 = 32, 16
WIDTH = float(os.environ.get('WIDTH', '0.3')); CUT = 4 * WIDTH        # link kernel width (rad) and cut-off
BETA = float(os.environ.get('BETA', '60'))


def ring(n, how, rng, jit=0.08):
    ph = rng.uniform(0, 2 * np.pi)
    if how == 'even': return ph + 2 * np.pi * np.arange(n) / n
    if how == 'jit': return ph + 2 * np.pi * np.arange(n) / n + jit * rng.standard_normal(n)
    return rng.uniform(0, 2 * np.pi, n)


def strip_maps(m, how, rng):
    """M_s for s = 0..S-1: the 2x2 map from a token arrow written into slice 0 to the direction read at slice s"""
    n = max(2, int(round(N0 * m))); return maps_from_rings([ring(n, how, rng) for _ in range(S)])


def maps_from_rings(rings):
    n = len(rings[0]); Ms = []
    H = np.stack([np.cos(rings[0]), np.sin(rings[0])], 1)          # (n, 2): the port writes u as cos(phi - psi) = u . (cos phi, sin phi)
    for s in range(len(rings)):
        if s > 0:
            d = np.angle(np.exp(1j * (rings[s][:, None] - rings[s - 1][None])))
            K = np.exp(-0.5 * (d / WIDTH) ** 2) * (np.abs(d) <= CUT)
            den = K.sum(1, keepdims=True); den[den == 0] = 1.0
            H = (K / den) @ H
        R = np.stack([np.cos(rings[s]), np.sin(rings[s])], 1) * (2.0 / n)
        Ms.append(R.T @ H)                                          # read arrow = Ms @ u
    return np.array(Ms)


def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def trials(A, T, rng):
    """T sequences: tokens[t, 0] is the current token (slice 0), tokens[t, s] the token s ticks ago; the current token repeats once at lag L"""
    toks = rng.integers(A, size=(T, S)); lag = rng.integers(2, S, size=T)
    for t in range(T):
        x = toks[t, lag[t]]; toks[t, 0] = x
        for s in range(1, S):                                       # the current token occurs nowhere else in the context
            if s != lag[t] and toks[t, s] == x: toks[t, s] = (x + 1 + rng.integers(A - 1)) % A
    target = toks[np.arange(T), lag - 1]
    return toks, lag, target


def recall(Ms, toks, A, dup=1):
    U = np.stack([np.cos(2 * np.pi * toks / A), np.sin(2 * np.pi * toks / A)], -1)      # (T, S, 2)
    R = unit(np.einsum('sij,tsj->tsi', Ms, U))                     # what each slice reads
    q, k, v = R[:, 0], R[:, 1:], R[:, :-1]
    w = np.exp(BETA * (np.einsum('ti,tsi->ts', q, k) - 1))
    if dup > 1: w = np.repeat(w, dup, 1); v = np.repeat(v, dup, 1)  # every token copied dup times
    out = np.einsum('ts,tsi->ti', w, v) / w.sum(1, keepdims=True)
    ang = np.arctan2(out[:, 1], out[:, 0]); return np.round(ang / (2 * np.pi / A)).astype(int) % A


def main():
    T = int(os.environ.get('TRIALS', '500')); rows = []; t0 = time.time()
    for A in (4, 8, 16):
        rng = np.random.default_rng(100 + A); toks, lag, target = trials(A, T, rng)
        I = np.repeat(np.eye(2)[None], S, 0)
        for name, dup in (('transformer', 1), ('transformer_dup3', 3)):
            ok = recall(I, toks, A, dup) == target
            rows.append(dict(arm=name, A=A, m=None, how=None, draw=0, acc=float(ok.mean()), by_lag=byl(ok, lag)))
        for how in ('even', 'jit', 'random'):
            for m in (0.5, 1, 2, 3):
                for draw in range(3):
                    Ms = strip_maps(m, how, np.random.default_rng(1000 * draw + int(10 * m) + 7 * A))
                    ok = recall(Ms, toks, A) == target
                    turn = np.degrees(np.abs(np.arctan2(Ms[:, 1, 0] - Ms[:, 0, 1], Ms[:, 0, 0] + Ms[:, 1, 1])))   # mean turn of slice s vs slice 0's frame
                    rows.append(dict(arm='volume', A=A, m=m, how=how, draw=draw, acc=float(ok.mean()), by_lag=byl(ok, lag),
                                     turn_deg_at_lag={str(s): round(float(turn[s]), 2) for s in (1, 4, 8, 16, 31)}))
        for r in rows[-26:]: print(json.dumps({k: v for k, v in r.items() if k != 'by_lag'}), f'{time.time() - t0:.0f}s', flush=True)
    os.makedirs(f'{HERE}/results', exist_ok=True); out = f'{HERE}/results/induction{os.environ.get("TAG", "")}.json'
    json.dump(dict(S=S, n0=N0, width=WIDTH, cut=CUT, beta=BETA, trials=T, rows=rows), open(out, 'w'), indent=1); print('wrote', out)


def byl(ok, lag):
    edges = [(2, 8), (8, 16), (16, 24), (24, 32)]
    return {f'{a}-{b - 1}': round(float(ok[(lag >= a) & (lag < b)].mean()), 3) for a, b in edges}


if __name__ == '__main__':
    main()
