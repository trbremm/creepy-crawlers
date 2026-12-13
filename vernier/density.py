"""What the moire does when points are jittered or the rings get more points.

Positions are turns (floats).  Ring A: mp points, ring B: nq points, slip s in fine
units of 1/(p*q) turn.  A link is a pair closer than r fine units.  World 1 with
the lock kick (one packet per ring): the share of ticks with an event after a
warm-up, over every start and 5 placement draws.

    python -m vernier.density     # writes vernier/results/density.json
"""
import json
import math
import pathlib

import numpy as np

OUT = pathlib.Path(__file__).parent / "results"


def links(pa, pb, s, r):
    d = (pa[:, None] - pb[None, :] - s + 0.5) % 1.0 - 0.5
    return np.abs(d) < r


def probe(p, q, na, nb, kick, sigma, r, draws=5, slips=None):
    fine = 1.0 / (p * q)
    n = slips or p * q
    one, zero, many, rate = [], [], [], []
    for seed in range(draws):
        rng = np.random.default_rng(seed)
        pa = np.arange(na) / na + sigma * fine * rng.standard_normal(na)
        pb = np.arange(nb) / nb + sigma * fine * rng.standard_normal(nb)
        counts = np.array([links(pa, pb, s * fine, r * fine).sum() for s in range(n)])
        one.append((counts == 1).mean()); zero.append((counts == 0).mean()); many.append((counts > 1).mean())
        # World 1, lock kick, every start (a, b, slip)
        ev_share = []
        for s0 in range(n):
            for a0 in range(na):
                b0 = (a0 * 7 + s0) % nb  # one start per (a, slip): enough to cover the basin
                a, b, s = a0, b0, s0 * fine
                hits = 0
                T = 3 * na * nb // math.gcd(na, nb)
                T = min(T, 400)
                for t in range(T):
                    a = (a + 1) % na; b = (b + 1) % nb
                    L = links(pa, pb, s, r * fine)
                    if L[a, b]:
                        s += kick * fine
                        hits += t >= T // 2
                ev_share.append(hits / (T - T // 2))
        rate.append(float(np.mean(ev_share)))
    return dict(one_contact=round(float(np.mean(one)), 3), no_contact=round(float(np.mean(zero)), 3),
                several=round(float(np.mean(many)), 3),
                lock_event_share=[round(x, 3) for x in rate])


if __name__ == "__main__":
    p, q = 5, 6
    rows = []
    def add(label, **kw):
        row = dict(label=label, **{k: v for k, v in kw.items()}, **probe(p, q, **kw))
        rows.append(row); print(row, flush=True)
    for sigma in (0, 0.1, 0.2, 0.3, 0.5):
        add("1x jitter", na=5, nb=6, kick=1, sigma=sigma, r=0.5)
    for sigma in (0.2, 0.5):
        add("1x jitter, wide links", na=5, nb=6, kick=1, sigma=sigma, r=1.5)
    add("2x both rings, same kick", na=10, nb=12, kick=1, sigma=0, r=0.5)
    add("2x both rings, kick = new pitch difference", na=10, nb=12, kick=0.5, sigma=0, r=0.5)
    add("3x both rings, kick = new pitch difference", na=15, nb=18, kick=1 / 3, sigma=0, r=0.5)
    # keep the beat (one more point on B), not the ratio: kick = new pitch difference
    add("2x keeping one beat (10, 11)", na=10, nb=11, kick=30 * (1 / 10 - 1 / 11), sigma=0, r=30 * 0.5 / 110)
    add("3x keeping one beat (15, 16)", na=15, nb=16, kick=30 * (1 / 15 - 1 / 16), sigma=0, r=30 * 0.5 / 240)
    add("half keeping one beat (2, 3)", na=2, nb=3, kick=30 * (1 / 2 - 1 / 3), sigma=0, r=30 * 0.5 / 6)
    OUT.mkdir(exist_ok=True)
    (OUT / "density.json").write_text(json.dumps(rows, indent=1))
