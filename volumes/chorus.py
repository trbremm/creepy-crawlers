"""Run a chorus volume: tanh points on their neighbour links, gains shaped by harmonics.

x' = tanh(g(t) * (W x) + bias + A(t) b_t v + noise), with W averaged over 12 neighbours
and scaled to spectral radius 1. The input bit b_t arrives at a loudness A(t)
that switches between quiet and loud. A twin trajectory measures how a tiny
difference grows (Lyapunov exponent per tick, 0 = edge). Everything measured
here comes from the running volume; no reader or controller feeds back.
"""
import numpy as np

QUIET, LOUD, SWITCH = .15, 1.5, 1500


def loudness(t):
    return LOUD if (t // SWITCH) % 2 else QUIET


def _bits(rng, ticks, lag=8):
    return rng.choice(np.array([-1.0, 1.0]), ticks + lag)


def modulation(board, arm, t, bits_hist):
    """Log-gain offset per point at tick t, unit variance before `spread`."""
    c = board["card"]
    m = len(c["periods"])
    norm = np.sqrt(m / 2)
    xyz = board["xyz"]
    if arm == "time":
        om = 2 * np.pi * t / np.array(c["periods"])
        return np.full(len(xyz), np.cos(om + board["phases"]).sum() / norm)
    if arm == "space":
        return np.cos(xyz @ board["waves"].T + board["phases"]).sum(1) / norm
    if arm in ("moving", "moving_comm", "shuffled"):
        per = c["comm_periods"] if arm == "moving_comm" else c["periods"]
        r = xyz[board["shuffle"]] if arm == "shuffled" else xyz
        return np.cos(r @ board["waves"].T - 2 * np.pi * t / np.array(per) + board["phases"]).sum(1) / norm
    if arm == "ladder":
        lad = board["ladder"]
        space = np.cos(xyz @ lad["waves"].T + lad["space_phases"]).sum(1)
        time = np.cos(2 * np.pi * t / lad["periods"] + lad["time_phases"]).sum()
        info = sum(np.prod(bits_hist[-L:]) for L in lad["blocks"])
        # each domain weighs the same, whatever its number of levels
        return (space / np.sqrt(len(lad["waves"]) / 2) + time / np.sqrt(len(lad["periods"]) / 2)
                + info / np.sqrt(len(lad["blocks"]))) / np.sqrt(3)
    if arm == "eigen":
        om = 2 * np.pi * t / np.array(c["periods"])
        return board["modes"] @ np.cos(om + board["phases"]) / norm
    if arm == "incoherent":
        return np.cos(2 * np.pi * t / np.array(c["periods"]) + board["unit_phases"]).sum(1) / norm
    if arm in ("walsh", "walsh_indep"):
        chi = np.array([np.prod([bits_hist[-j] for j in s]) for s in c["parities"]])
        return np.cos(xyz @ board["waves"].T + board["walsh_space"]) @ chi / norm
    raise ValueError(arm)


def run(board, arm, stream, ticks, gain=None, twin=True, snapshots=()):
    c = board["card"]
    idx, w = board["idx"], board["w"]
    n = len(idx)
    rng = np.random.default_rng([c["seed"], stream])
    bits = _bits(rng, ticks)
    other = _bits(np.random.default_rng([c["seed"], stream, 7]), ticks)
    noise_rng = np.random.default_rng([c["seed"], stream, 11])
    mod_rng = np.random.default_rng([c["seed"], stream, 13])
    lag = 8
    base = np.log(gain if gain is not None else c["gain"])
    logg = np.full(n, base)
    rate = c["homeo_rates"].get(arm)
    x = np.zeros(n)
    d0 = 1e-7 * np.sqrt(n)
    y = x + d0 / np.sqrt(n) * noise_rng.choice([-1.0, 1.0], n)
    ro = board["readout"]
    states = np.empty((ticks, len(ro)), dtype=np.float32)
    gains = np.empty((ticks, len(ro)), dtype=np.float32)
    lyap = np.zeros(ticks)
    edge = np.zeros(ticks)
    churn = np.zeros(ticks)
    meang = np.zeros(ticks)
    shots = {}
    inband = np.zeros(n, dtype=bool)
    for t in range(ticks):
        b = bits[t + lag]
        if arm in ("fixed", "homeo_slow", "homeo_fast"):
            g = np.exp(logg)
        elif arm == "noise":
            g = np.exp(base + c["spread"] * mod_rng.standard_normal(n))
        else:
            hist = (other if arm == "walsh_indep" else bits)[t:t + lag]
            g = np.exp(base + c["spread"] * modulation(board, arm, t, hist))
        drive = board["bias"] + loudness(t) * b * board["inp"] + c["noise"] * noise_rng.standard_normal(n)
        x = np.tanh(g * (w * x[idx]).sum(1) + drive)
        if twin:
            y = np.tanh(g * (w * y[idx]).sum(1) + drive)
            d = np.linalg.norm(y - x)
            if d == 0:
                y = x + d0 / np.sqrt(n)
                d = d0
            lyap[t] = np.log(d / d0)
            y = x + (y - x) * (d0 / d)
        eff = g * (1 - x * x)
        if rate:                 # each point pulls its own effective gain toward 1 (edge-seeking)
            logg = np.minimum(logg + rate * (1 - eff), np.log(4))
        band = np.abs(eff - 1) < .1
        edge[t] = band.mean()
        churn[t] = (band != inband).mean()
        inband = band
        meang[t] = np.log(g).mean()
        states[t] = x[ro]
        gains[t] = np.log(g[ro])
        if t in snapshots:
            shots[t] = dict(x=x.copy(), g=g.copy())
    return dict(states=states, gains=gains, bits=bits[lag:], lyap=lyap, edge=edge, churn=churn,
                meang=meang, shots=shots)


def windows(ticks):
    """Label each tick: (regime, phase) with phase 'early' (first 300 after a switch) or 'late' (last 600)."""
    t = np.arange(ticks)
    period, pos = t // SWITCH, t % SWITCH
    regime = np.where(period % 2, "loud", "quiet")
    phase = np.where(pos < 300, "early", np.where(pos >= SWITCH - 600, "late", "mid"))
    keep = period >= 1          # first period is warm-up
    return regime, phase, keep


def features(run, aware):
    x = run["states"].astype(float)
    if not aware:
        return x
    lg = run["gains"].astype(float)
    return np.hstack([x, x * (lg - lg.mean())])


def capacities(train, test, ticks, delays=30, pdelays=10, ridge=1e-4, aware=False):
    """Linear reader fitted on one stream, scored on a fresh one, per window class.

    aware=True lets the reader also see each read point's state times its current log gain offset,
    so a reader that knows the gain can undo it: does the moving gain destroy information or only move it?"""
    def targets(bits):
        mem = np.stack([np.roll(bits, d) for d in range(1, delays + 1)], 1)
        par = np.stack([np.roll(bits, d) * np.roll(bits, d + 1) for d in range(1, pdelays + 1)], 1)
        return np.hstack([mem, par])
    regime, phase, keep = windows(ticks)
    keep = keep & (np.arange(ticks) > delays + 2)
    X = np.hstack([features(train, aware)[keep], np.ones((keep.sum(), 1))])
    Y = targets(train["bits"])[keep]
    A = X.T @ X
    A += ridge * np.trace(A) / len(A) * np.eye(len(A))
    beta = np.linalg.solve(A, X.T @ Y)
    Xt = np.hstack([features(test, aware), np.ones((ticks, 1))])
    P, Yt = Xt @ beta, targets(test["bits"])
    out = {}
    for reg in ("quiet", "loud"):
        for ph in ("early", "late"):
            sel = keep & (regime == reg) & (phase == ph)
            p, y = P[sel], Yt[sel]
            pc, yc = p - p.mean(0), y - y.mean(0)
            r2 = (pc * yc).sum(0) ** 2 / ((pc * pc).sum(0) * (yc * yc).sum(0) + 1e-12)
            out[reg + "_" + ph] = dict(memory=float(r2[:delays].sum()), parity=float(r2[delays:].sum()),
                                       lyap=float(test["lyap"][sel].mean()),
                                       edge=float(test["edge"][sel].mean()),
                                       churn=float(test["churn"][sel].mean()),
                                       loggain=float(test["meang"][sel].mean()))
    return out


def memory_curve(train, test, ticks, delays=30, ridge=1e-4):
    """r^2 per delay over all settled windows: how fast the volume's memory of older bits fades."""
    regime, phase, keep = windows(ticks)
    keep = keep & (np.arange(ticks) > delays + 2)
    Y = lambda bits: np.stack([np.roll(bits, d) for d in range(1, delays + 1)], 1)
    X = np.hstack([train["states"][keep].astype(float), np.ones((keep.sum(), 1))])
    A = X.T @ X
    A += ridge * np.trace(A) / len(A) * np.eye(len(A))
    beta = np.linalg.solve(A, X.T @ Y(train["bits"])[keep])
    sel = keep & (phase == "late")
    P = np.hstack([test["states"].astype(float), np.ones((ticks, 1))])[sel] @ beta
    y = Y(test["bits"])[sel]
    pc, yc = P - P.mean(0), y - y.mean(0)
    return ((pc * yc).sum(0) ** 2 / ((pc * pc).sum(0) * (yc * yc).sum(0) + 1e-12)).tolist()


def jacobian_view(board, shot):
    """Eigenvalues and dynamical zeta at 1 of the step's Jacobian at one moment."""
    n = len(board["idx"])
    J = np.zeros((n, n))
    rows = np.repeat(np.arange(n), board["idx"].shape[1])
    np.add.at(J, (rows, board["idx"].ravel()), board["w"].ravel())
    J *= (shot["g"] * (1 - shot["x"] ** 2))[:, None]
    ev = np.linalg.eigvals(J)
    sign, logdet = np.linalg.slogdet(np.eye(n) - J)
    mags = np.abs(ev)
    return dict(radius=float(mags.max()), near_edge=float((mags > .9).mean()),
                logzeta1=float(-logdet), top=[[float(e.real), float(e.imag)] for e in ev[np.argsort(-mags)[:12]]])
