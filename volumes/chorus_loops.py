"""Zeta as a factorization: which loops of a chorus volume cross a boundary.

For a volume whose step linearizes to J, the dynamical zeta function is
1/zeta(z) = det(I - zJ) = exp(-sum_n tr(J^n) z^n / n), an Euler product over the
volume's prime loops. If the volume split into two parts that share no loop, that
determinant would be the product of the two parts' determinants. It does not, and
the gap is exactly what the crossing loops contribute:

    defect = log|det(I - J)| - log|det(I - J_A)| - log|det(I - J_B)|

and per length, the crossing closed walks are tr(J^n) - tr(J_A^n) - tr(J_B^n).

Nothing here is a reader or a controller: these are properties of the wiring and
the volume's own saturation at a settled moment.
"""
import numpy as np

from . import chorus as vol


def dense(board, shot=None):
    """The step's Jacobian as a dense matrix; with a snapshot, including gain and saturation."""
    n = len(board["idx"])
    J = np.zeros((n, n))
    rows = np.repeat(np.arange(n), board["idx"].shape[1])
    np.add.at(J, (rows, board["idx"].ravel()), board["w"].ravel())
    if shot is not None:
        J *= (shot["g"] * (1 - shot["x"] ** 2))[:, None]
    return J


def halves(board):
    """Split the cloud by the plane x = 0.5."""
    return board["xyz"][:, 0] < .5


def factorization(J, side, lengths=24):
    """How much of the volume's zeta is NOT the product of its two halves' zetas."""
    def logdet(M):
        sign, value = np.linalg.slogdet(np.eye(len(M)) - M)
        return float(value)

    A, B = J[np.ix_(side, side)], J[np.ix_(~side, ~side)]
    whole, parts = logdet(J), logdet(A) + logdet(B)
    walks, crossing = [], []
    P, PA, PB = J.copy(), A.copy(), B.copy()
    for _ in range(lengths):
        t, ta, tb = np.trace(P), np.trace(PA), np.trace(PB)
        walks.append(float(t))
        crossing.append(float(t - ta - tb))
        P, PA, PB = P @ J, PA @ A, PB @ B
    return dict(logzeta_whole=-whole, logzeta_parts=-parts, defect=float(whole - parts),
                walks=walks, crossing=crossing)


def cut(board, mode, fraction, seed):
    """Return a copy of the board with some links removed.

    mode "across": only links whose two ends are on different sides of the plane.
    mode "oneway": only crossing links that carry B into A, so nothing can come back
      and no loop can cross, while every A-to-B path stays.
    mode "random": the same number of links, chosen anywhere (the control).
    A cut link is set to zero weight; the geometry and every point stay.
    """
    side = halves(board)
    w = board["w"].copy()
    crossing = side[np.arange(len(side))[:, None]] != side[board["idx"]]
    rng = np.random.default_rng([board["card"]["seed"], seed, 5])
    if mode == "across":
        pick = crossing & (rng.random(w.shape) < fraction)
    elif mode == "oneway":
        pick = crossing & side[:, None] & (rng.random(w.shape) < fraction)
    else:
        count = int(round(fraction * crossing.sum()))
        flat = rng.permutation(w.size)[:count]
        pick = np.zeros(w.size, dtype=bool)
        pick[flat] = True
        pick = pick.reshape(w.shape)
    w[pick] = 0.0
    out = dict(board)
    out["w"] = w
    return out, int(pick.sum()), int(crossing.sum())


def two_streams(board, stream, ticks, gain, spread=0.0, arm="fixed"):
    """Each half hears its own independent bit stream, at the same loudness."""
    c = board["card"]
    idx, w = board["idx"], board["w"]
    n = len(idx)
    side = halves(board)
    rng = np.random.default_rng([c["seed"], stream, 21])
    bits_a = rng.choice(np.array([-1.0, 1.0]), ticks)
    bits_b = np.random.default_rng([c["seed"], stream, 22]).choice(np.array([-1.0, 1.0]), ticks)
    noise_rng = np.random.default_rng([c["seed"], stream, 23])
    va, vb = board["inp"] * side, board["inp"] * ~side
    x = np.zeros(n)
    ro = board["readout"]
    states = np.empty((ticks, len(ro)), dtype=np.float32)
    for t in range(ticks):
        drive = board["bias"] + .6 * (bits_a[t] * va + bits_b[t] * vb) + c["noise"] * noise_rng.standard_normal(n)
        x = np.tanh(gain * (w * x[idx]).sum(1) + drive)
        states[t] = x[ro]
    return dict(states=states, a=bits_a, b=bits_b, side=side[ro])


def crosstalk(train, test, delays=12, ridge=1e-4):
    """What each half's own points know about the other half's bits, and about their own."""
    out = {}
    for name, mine in (("A", train["side"]), ("B", ~train["side"])):
        X = np.hstack([train["states"][:, mine].astype(float), np.ones((len(train["states"]), 1))])
        Xt = np.hstack([test["states"][:, mine].astype(float), np.ones((len(test["states"]), 1))])
        A = X.T @ X
        A += ridge * np.trace(A) / len(A) * np.eye(len(A))
        for key in ("own", "other"):
            src = ("a" if name == "A" else "b") if key == "own" else ("b" if name == "A" else "a")
            Y = np.stack([np.roll(train[src], d) for d in range(1, delays + 1)], 1)
            beta = np.linalg.solve(A, X.T @ Y)
            P = Xt @ beta
            yt = np.stack([np.roll(test[src], d) for d in range(1, delays + 1)], 1)[delays + 2:]
            p = P[delays + 2:]
            pc, yc = p - p.mean(0), yt - yt.mean(0)
            r2 = (pc * yc).sum(0) ** 2 / ((pc * pc).sum(0) * (yc * yc).sum(0) + 1e-12)
            out[name + "_" + key] = float(r2.sum())
    return out


def reach(J, side):
    """One-way path sums: the resolvent's off-diagonal blocks.

    (I - J)^-1 sums every path with its weight, so its (B, A) block is everything that
    reaches B from A, loops included. Unlike the zeta defect it is not symmetric, so it
    tells "A cannot reach B" apart from "they cannot reach each other". It needs the whole
    matrix, so it is an instrument for us, never something a creature could compute.
    """
    M = np.linalg.inv(np.eye(len(J)) - J)
    return dict(a_to_b=float(np.linalg.norm(M[np.ix_(~side, side)])),
                b_to_a=float(np.linalg.norm(M[np.ix_(side, ~side)])))


def own_echo(J, lengths=16):
    """Each point's own loops: the diagonal of J^n, which is the weight of its closed
    walks of length n. A point sits on no loop of that length when it is zero."""
    P = J.copy()
    out = []
    for _ in range(lengths):
        out.append(np.diag(P).copy())
        P = P @ J
    return np.array(out)
