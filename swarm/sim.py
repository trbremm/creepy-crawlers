"""Zone-based flocking (after Couzin et al. 2002) in a periodic box.
Each agent moves at constant speed. If any neighbour is closer than R_REP it turns away from them;
otherwise it aims at the average of (headings of neighbours within R_ORI, incl. itself) and
(directions to neighbours between R_ORI and R_ATT). Turns are limited to MAX_TURN per step, plus noise."""
import numpy as np

R_REP, R_ORI, R_ATT = 1.0, 3.0, 6.0
SPEED, MAX_TURN, NOISE = 0.3, 0.35, 0.12


def wrap(d, L): return (d + L / 2) % L - L / 2


def ang(a): return (a + np.pi) % (2 * np.pi) - np.pi


def desired_turn(pos, th, L, noise=True, rng=None):
    n = len(pos)
    d = wrap(pos[None] - pos[:, None], L)  # d[i,j] = pos_j - pos_i
    r = np.hypot(d[..., 0], d[..., 1]); np.fill_diagonal(r, np.inf)
    u = d / np.maximum(r, 1e-9)[..., None]
    rep = r < R_REP; ori = (r < R_ORI); att = (r >= R_ORI) & (r < R_ATT)
    h = np.stack([np.cos(th), np.sin(th)], 1)
    v_rep = -(u * rep[..., None]).sum(1)
    v_ori = (h[None] * ori[..., None]).sum(1) + h
    v_att = (u * att[..., None]).sum(1)
    nv = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
    has_att = att.any(1)[:, None]
    v_soc = nv(v_ori) + np.where(has_att, nv(v_att), 0)
    want = np.where(rep.any(1)[:, None], v_rep, v_soc)
    turn = ang(np.arctan2(want[:, 1], want[:, 0]) - th)
    turn = np.clip(turn, -MAX_TURN, MAX_TURN)
    if noise: turn = turn + NOISE * rng.standard_normal(n)
    return turn


def step(pos, th, L, rng):
    t = desired_turn(pos, th, L, rng=rng)
    th = ang(th + t)
    pos = (pos + SPEED * np.stack([np.cos(th), np.sin(th)], 1)) % L
    return pos, th, t


def run(n, L, steps, rng, burn=0):
    pos = rng.random((n, 2)) * L; th = rng.uniform(-np.pi, np.pi, n)
    P, TH, TU = [], [], []
    for s in range(burn + steps):
        p0, t0 = pos, th
        pos, th, t = step(pos, th, L, rng)
        if s >= burn: P.append(p0); TH.append(t0); TU.append(t)
    return np.array(P), np.array(TH), np.array(TU)


def stats(P, TH, L):
    """Collective statistics over a run: polarisation, nearest-neighbour distance, largest group share."""
    pol = np.hypot(np.cos(TH).mean(1), np.sin(TH).mean(1))
    nnd, big = [], []
    for p in P[::10]:
        d = wrap(p[None] - p[:, None], L); r = np.hypot(d[..., 0], d[..., 1]); np.fill_diagonal(r, np.inf)
        nnd.append(r.min(1).mean())
        # groups: connected components with links shorter than R_ORI
        A = r < R_ORI; n = len(p); lab = -np.ones(n, int); c = 0
        for i in range(n):
            if lab[i] >= 0: continue
            st = [i]; lab[i] = c
            while st:
                k = st.pop()
                for j in np.where(A[k] & (lab < 0))[0]: lab[j] = c; st.append(j)
            c += 1
        big.append(np.bincount(lab).max() / n)
    return dict(pol=float(pol.mean()), nnd=float(np.mean(nnd)), big=float(np.mean(big)))


if __name__ == '__main__':
    rng = np.random.default_rng(0)
    for n, L in [(100, 20), (400, 40)]:
        P, TH, TU = run(n, L, 600, rng, burn=300)
        print(n, L, stats(P, TH, L))
