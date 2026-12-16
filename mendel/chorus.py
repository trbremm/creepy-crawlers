"""Chorus: a neighbour-linked volume whose gain is shaped by overlapping harmonics.

The card is the genome. It names the cloud (points, neighbours, seed) and the
harmonics as pitches: temporal periods in ticks, spatial wavelengths in cloud
widths, and the parities (Walsh characters) of recent input bits. `grow` turns
it into a board that `volumes/chorus.py` runs. Nothing here decides behaviour;
it only lays out the material.
"""
import numpy as np

FORMAT = "chorus-v1"
ARMS = ["fixed", "homeo_slow", "homeo_fast", "time", "space", "moving", "moving_comm",
        "eigen", "shuffled", "incoherent", "noise", "walsh", "walsh_indep", "ladder"]


def write(points=1000, seed=1, spread=.25, arms=None, fixed_gains=(.9, 1.0, 1.1, 1.25), ratio=None):
    card = dict(format=FORMAT, points=points, neighbours=12, seed=seed,
                gain=1.0, spread=spread,
                periods=[233, 377, 610, 987],           # ticks, Fibonacci: no common period
                comm_periods=[200, 400, 600, 800],      # ticks, period 2400: the commensurate control
                wavelengths=[.62, .45, .38, .29],       # cloud widths
                parities=[[1, 2], [1, 3, 5], [2, 4], [1, 2, 3, 6]],  # Walsh characters of the last six bits
                homeo_rates={"homeo_slow": 1e-3, "homeo_fast": 3e-2}, bias=.3,
                noise=.02, fixed_gains=list(fixed_gains),
                arms=list(arms or ARMS))
    if ratio is not None:
        # A ladder of harmonics from the world's own frame (the switch period, the body's width)
        # down to the grain (two ticks, two neighbour spacings), each level `ratio` finer.
        card["ladder"] = dict(ratio=float(ratio), top_period=1500, top_wavelength=1.0, grain=2.0)
    return card


def _check(card):
    if type(card) is not dict or card.get("format") != FORMAT:
        raise ValueError("Not a chorus card")
    if any(type(card[k]) is not int or card[k] < 1 for k in ("points", "neighbours", "seed")):
        raise ValueError("Invalid cloud")
    if len({len(card["periods"]), len(card["comm_periods"]), len(card["wavelengths"]), len(card["parities"])}) != 1:
        raise ValueError("Every harmonic needs a period, a wavelength and a parity")
    if not set(card["arms"]) <= set(ARMS):
        raise ValueError("Unknown arm")


def _neighbours(xyz, k):
    n = len(xyz)
    idx = np.empty((n, k), dtype=np.int64)
    sq = (xyz * xyz).sum(1)
    for a in range(0, n, 2048):
        d = sq[a:a + 2048, None] + sq[None] - 2 * xyz[a:a + 2048] @ xyz.T
        d[np.arange(d.shape[0]), np.arange(a, a + d.shape[0])] = np.inf
        part = np.argpartition(d, k, axis=1)[:, :k]
        idx[a:a + 2048] = np.take_along_axis(part, np.argsort(np.take_along_axis(d, part, 1), 1), 1)
    return idx


def _radius(idx, w, rng, steps=300):
    x = rng.standard_normal(len(idx))
    log = 0.0
    for s in range(steps):
        x = (w * x[idx]).sum(1)
        norm = np.linalg.norm(x)
        if s >= steps // 3:
            log += np.log(norm)
        x /= norm
    return float(np.exp(log / (steps - steps // 3)))


def _laplacian_modes(idx, count):
    n = len(idx)
    a = np.zeros((n, n))
    a[np.repeat(np.arange(n), idx.shape[1]), idx.ravel()] = 1
    a = np.maximum(a, a.T)
    lap = np.diag(a.sum(1)) - a
    _, vec = np.linalg.eigh(lap)
    modes = vec[:, 1:count + 1]
    return modes / modes.std(0)


def grow(card):
    _check(card)
    rng = np.random.default_rng(card["seed"])
    n, k = card["points"], card["neighbours"]
    xyz = rng.random((n, 3))
    idx = _neighbours(xyz, k)
    w = rng.standard_normal((n, k)) / k          # mean over neighbours, signed
    w /= _radius(idx, w, rng)                    # link matrix spectral radius 1
    m = len(card["periods"])
    dirs = rng.standard_normal((m, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    waves = 2 * np.pi * dirs / np.array(card["wavelengths"])[:, None]
    board = dict(card=card, xyz=xyz, idx=idx, w=w,
                 inp=rng.standard_normal(n), bias=card["bias"] * rng.standard_normal(n),
                 waves=waves, phases=rng.random(m) * 2 * np.pi,
                 unit_phases=rng.random((n, m)) * 2 * np.pi,
                 shuffle=rng.permutation(n),
                 walsh_space=rng.random(m) * 2 * np.pi,
                 readout=np.sort(rng.choice(n, min(300, n), replace=False)))
    if "ladder" in card:
        # Three ladders, each from its domain's top down to its grain, every level `ratio` finer:
        # space (static waves, body width -> two neighbour spacings), time (whole-volume beats,
        # switch period -> two ticks) and information (parity of the last round(ratio^m) bits, 1 -> 8 bits).
        lad, r = card["ladder"], card["ladder"]["ratio"]
        spacing = n ** (-1 / 3)
        def count(top, low):
            return int(np.floor(np.log(top / low) / np.log(r) + 1e-9)) + 1
        ns, nt = count(lad["top_wavelength"], lad["grain"] * spacing), count(lad["top_period"], lad["grain"])
        blocks = sorted({int(round(r ** m)) for m in range(count(8, 1))})
        lrng = np.random.default_rng([card["seed"], 99])
        d = lrng.standard_normal((ns, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        board["ladder"] = dict(waves=2 * np.pi * d * (r ** np.arange(ns))[:, None] / lad["top_wavelength"],
                               space_phases=lrng.random(ns) * 2 * np.pi,
                               periods=lad["top_period"] / r ** np.arange(nt), time_phases=lrng.random(nt) * 2 * np.pi,
                               blocks=blocks)
    if "eigen" in card["arms"]:
        board["modes"] = _laplacian_modes(idx, m) if n <= 4000 else None
    return board
