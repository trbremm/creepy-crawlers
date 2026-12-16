"""Noisy taps: can each vernier ring vote on its own residue?

PR 338's learner copies one heard interval T into the vernier contacts
(T mod p, T mod q). A jittery tapper hears T + e. This compares five ways
to place the contacts after n taps (log 2026-12-13 1701 has the prediction):

  last      contact = residues of the last interval (PR 338)
  full      mode of a pq-cell histogram of intervals (pq counters, upper bound)
  vote      one counter per ring cell, each ring reads its own mode (p+q counters)
  step k    ring of p*k sub-cells; contact moves one sub-cell toward the heard
            residue per tap; read rounded (learning rate 1/k, from resolution)
  mean      rounded running mean of the intervals (a number register; control)

Run: python autobrain/dna/noisy_beat.py  -> autobrain/out/noisy_beat.json
"""
import json
import os
import random

from math import gcd

OUT = os.path.join(os.path.dirname(__file__), "..", "out", "noisy_beat.json")


_CRT = {}


def crt(r1, p, r2, q):
    if (p, q) not in _CRT:
        _CRT[(p, q)] = {(t % p, t % q): t for t in range(1, p * q + 1)}
    return _CRT[(p, q)][(r1, r2)]


def circ_mode(counts):
    best = max(counts)
    return counts.index(best)  # ties: lowest index (counted as a risk, not hidden)


class Last:
    def __init__(s, p, q): s.p, s.q, s.v = p, q, None
    def hear(s, x): s.v = x
    def read(s): return None if s.v is None else crt(s.v % s.p, s.p, s.v % s.q, s.q)


class Full:
    def __init__(s, p, q): s.p, s.q, s.c = p, q, [0] * (p * q)
    def hear(s, x): s.c[(x - 1) % (s.p * s.q)] += 1
    def read(s): return circ_mode(s.c) + 1 if any(s.c) else None


class Vote:
    def __init__(s, p, q): s.p, s.q, s.a, s.b = p, q, [0] * p, [0] * q
    def hear(s, x): s.a[x % s.p] += 1; s.b[x % s.q] += 1
    def read(s):
        if not any(s.a): return None
        return crt(circ_mode(s.a), s.p, circ_mode(s.b), s.q)


class Step:
    """Contact on a ring of n*k sub-cells walks one sub-cell toward the heard cell."""
    def __init__(s, p, q, k): s.p, s.q, s.k, s.ca, s.cb = p, q, k, None, None

    def _walk(s, c, h, n):
        m = n * s.k
        target = h * s.k
        d = (target - c) % m
        if d == 0: return c
        return (c + 1) % m if d < m / 2 else (c - 1) % m if d > m / 2 else c

    def hear(s, x):
        ha, hb = x % s.p, x % s.q
        if s.ca is None:  # first tap copies, like PR 338
            s.ca, s.cb = ha * s.k, hb * s.k
            return
        s.ca = s._walk(s.ca, ha, s.p)
        s.cb = s._walk(s.cb, hb, s.q)

    def read(s):
        if s.ca is None: return None
        ra = int(round(s.ca / s.k)) % s.p
        rb = int(round(s.cb / s.k)) % s.q
        return crt(ra, s.p, rb, s.q)


class Mean:
    def __init__(s, p, q): s.n, s.t = 0, 0
    def hear(s, x): s.n += 1; s.t += x
    def read(s): return None if s.n == 0 else int(round(s.t / s.n))


def learners(p, q):
    return {"last": Last(p, q), "full": Full(p, q), "vote": Vote(p, q),
            "step1": Step(p, q, 1), "step2": Step(p, q, 2), "step4": Step(p, q, 4),
            "step8": Step(p, q, 8), "mean": Mean(p, q)}


NOISE = "flat"  # flat: e uniform in -w..w; spike: e = 0 half the time, else flat


def tap(rng, T, w, wild, pq):
    if rng.random() < wild:
        return rng.randint(1, pq)
    if NOISE == "spike" and rng.random() < 0.5:
        return T
    return max(1, T + rng.randint(-w, w))


def accuracy(p, q, w, wild, ntaps, trials, seed):
    rng = random.Random(seed)
    pq = p * q
    names = list(learners(p, q))
    right = {n: [0] * ntaps for n in names}
    for _ in range(trials):
        T = rng.randint(1 + w, pq - w)
        L = learners(p, q)
        for i in range(ntaps):
            x = tap(rng, T, w, wild, pq)
            for n, l in L.items():
                l.hear(x)
                right[n][i] += l.read() == T
    return {n: [round(c / trials, 3) for c in right[n]] for n in names}


def relearn(p, q, w, wild, before, after, trials, seed):
    """Taps at T1 for `before` taps, then T2. Taps after the switch until right
    and staying right for the rest of `after` (None = never)."""
    rng = random.Random(seed)
    pq = p * q
    names = list(learners(p, q))
    took = {n: [] for n in names}
    for _ in range(trials):
        T1 = rng.randint(1 + w, pq - w)
        T2 = rng.randint(1 + w, pq - w)
        while T2 == T1: T2 = rng.randint(1 + w, pq - w)
        L = learners(p, q)
        for _ in range(before):
            x = tap(rng, T1, w, wild, pq)
            for l in L.values(): l.hear(x)
        ok = {n: [] for n in names}
        for _ in range(after):
            x = tap(rng, T2, w, wild, pq)
            for n, l in L.items():
                l.hear(x)
                ok[n].append(l.read() == T2)
        for n in names:
            seq = ok[n]
            j = None
            for i in range(after):
                if all(seq[i:]):
                    j = i + 1
                    break
            took[n].append(j)
    res = {}
    for n in names:
        got = [t for t in took[n] if t is not None]
        res[n] = {"settled": round(len(got) / trials, 3),
                  "median_taps": sorted(got)[len(got) // 2] if got else None}
    return res


def main():
    global NOISE
    out = {"accuracy": [], "relearn": []}
    for NOISE, p, q, w, wild in [(nz, p, q, w, wild) for nz in ("flat", "spike")
                                 for p, q in [(7, 8), (9, 11)] for w in [0, 1, 2, 3, 5]
                                 for wild in [0.0, 0.1] if not (nz == "spike" and w == 0)]:
        assert gcd(p, q) == 1
        if True:
            if True:
                for seed in [0, 1, 2]:
                    acc = accuracy(p, q, w, wild, ntaps=40, trials=1000, seed=seed)
                    out["accuracy"].append({"noise": NOISE, "p": p, "q": q, "w": w, "wild": wild, "seed": seed,
                                            "at": {n: {str(t): a[t - 1] for t in (1, 5, 10, 20, 40)}
                                                   for n, a in acc.items()}})
                rl = relearn(p, q, w, wild, before=30, after=60, trials=500, seed=7)
                out["relearn"].append({"noise": NOISE, "p": p, "q": q, "w": w, "wild": wild, "res": rl})
                a = out["accuracy"][-3:]
                line = " ".join(f"{n}={sum(r['at'][n]['20'] for r in a)/3:.2f}/{sum(r['at'][n]['40'] for r in a)/3:.2f}"
                                for n in ["last", "full", "vote", "step1", "step4", "step8", "mean"])
                print(f"{NOISE} {p}x{q} w={w} wild={wild}  @20/@40 taps: {line}")
                print("     relearn (settled, median taps): " +
                      " ".join(f"{n}={v['settled']}/{v['median_taps']}" for n, v in rl.items()))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
