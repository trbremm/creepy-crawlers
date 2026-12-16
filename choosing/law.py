"""Choosing under a noisy judge: the selection law and its checks.

A judge sees d = t + noise, where t is the score a candidate will earn on
the exam. Among a set whose exam scores spread by tau, a judge with noise
sigma keeps rho = tau / sqrt(tau^2 + sigma^2) of what the set offers (the
breeder's equation R = h^2 S, read on the exam scale). numpy only.
"""
import math
import numpy as np

HOME = __import__("pathlib").Path(__file__).resolve().parents[1]
BANK = HOME / "frankenbolt-horizon/neighbour-responses.npz"


def phi(x):
    return 0.5 * (1 + np.vectorize(math.erf)(np.asarray(x) / math.sqrt(2)))


def score(table):
    """mm/s^2: mean of the two error columns, times 30 (tables are in units of 0.03 m/s^2)."""
    return table[..., :2].mean(-1).reshape(len(table), -1) * 30


def pairs(d, t, top=None):
    """(exam gap, judge preferred the worse one) for every ordered pair among the exam's top."""
    order = np.argsort(t)[:top] if top else np.arange(len(t))
    out = [(t[c] - t[a], float(d[a] > d[c])) for a in order for c in order if t[a] < t[c]]
    return np.array(out)


def fit_sigma(p, grid=np.linspace(.05, 6, 240)):
    """Thurstone fit: P(wrong) = Phi(-gap / (sigma sqrt 2)). Maximum likelihood on a grid."""
    best = None
    for s in grid:
        q = np.clip(phi(-p[:, 0] / (math.sqrt(2) * s)), 1e-9, 1 - 1e-9)
        ll = float(np.sum(p[:, 1] * np.log(q) + (1 - p[:, 1]) * np.log(1 - q)))
        if best is None or ll > best[0]:
            best = (ll, float(s))
    return best[1]


def expected_pick(t, sigma, rng, draws=2000):
    """Monte Carlo of the law: mean exam score of argmin(t + sigma z)."""
    t = np.asarray(t, float)
    z = rng.standard_normal((draws, len(t)))
    return float(t[np.argmin(t + sigma * z, axis=1)].mean())


def closed_form(tau, sigma, n):
    """Gaussian set of n: found = tau e_n, chosen = rho found, regret = (1 - rho) found."""
    rng = np.random.default_rng(0)
    e_n = float(rng.standard_normal((200000, n)).max(1).mean())
    rho = tau / math.sqrt(tau ** 2 + sigma ** 2)
    return dict(e_n=e_n, rho=rho, found=tau * e_n, chosen=rho * tau * e_n, regret=(1 - rho) * tau * e_n)
