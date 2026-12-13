"""The vernier world: two rings whose coincidences are the only links, and whose
events slip the rings.  Exact integers, exhaustive over every start.

Ring A has p points at i*q, ring B has q points at j*p + s on a circle of p*q fine
units (gcd(p, q) = 1).  s is the slip.  Two points are linked where they coincide.
Packets advance one point per tick on each ring.

World 1 (coincidence kick): an event is a tick where both linked points hold a
packet; each event slips the rings by k.
World 2 (distinction-gated exchange): if exactly one linked point holds a packet it
hops to the other ring and slips the rings by +k (A to B) or -k (B to A).

Tick order everywhere: packets advance, the contact is read from the slip, the
event (if any) happens and slips the rings.

    python -m vernier.world            # writes vernier/results/world*.json
"""
import json
import math
import pathlib
import sys

import numpy as np

OUT = pathlib.Path(__file__).parent / "results"


def contact_map(p, q, scramble=None):
    """Linked point of A and of B for every slip s (exactly one pair: CRT)."""
    n = p * q
    ia = np.empty(n, int)
    jb = np.empty(n, int)
    for s in range(n):
        hits = [(i, j) for i in range(p) for j in range(q) if (i * q - j * p - s) % n == 0]
        assert len(hits) == 1
        ia[s], jb[s] = hits[0]
    if scramble is not None:  # control: same pairs, slip-to-pair map shuffled
        perm = np.random.default_rng(scramble).permutation(n)
        ia, jb = ia[perm], jb[perm]
    return ia, jb


def recurrent(f):
    """States on cycles of the map f (index array)."""
    g = f.copy()
    steps = 1
    while steps < len(f):
        g = g[g]
        steps *= 2
    return np.unique(g)


# ---------------------------------------------------------------- World 1

def w1_step(p, q, k, cm, a, b, s, mode="closed"):
    """One packet per ring at points a, b.  Returns new state and event flag."""
    n = p * q
    a = (a + 1) % p
    b = (b + 1) % q
    ev = (cm[0][s] == a) & (cm[1][s] == b)
    if mode == "closed":
        s = (s + k * ev) % n
    elif mode == "open":
        s = (s + k) % n
    return a, b, s, ev


def w1_census(p, q, k, mode="closed", scramble=None):
    n = p * q
    cm = contact_map(p, q, scramble)
    a, b, s = [x.ravel() for x in np.meshgrid(np.arange(p), np.arange(q), np.arange(n), indexing="ij")]
    idx = lambda a, b, s: (a * q + b) * n + s
    a1, b1, s1, _ = w1_step(p, q, k, cm, a, b, s, mode)
    f = idx(a1, b1, s1)
    rec = recurrent(f)
    # event trains from every start: 3n ticks, look at the last 2n
    T = 3 * n + 2
    ev = np.zeros((T, len(a)), bool)
    for t in range(T):
        a, b, s, ev[t] = w1_step(p, q, k, cm, a, b, s, mode)
    tail = ev[n:]
    fires = tail.any(0)
    periods = np.zeros(len(fires), int)  # 0 = silent, -1 = irregular
    for c in np.flatnonzero(fires):
        gaps = np.diff(np.flatnonzero(tail[:, c]))
        periods[c] = gaps[0] if len(gaps) and (gaps == gaps[0]).all() else -1
    first = np.where(ev.any(0), ev.argmax(0), -1)
    return dict(states=len(f), recurrent=len(rec), fires=int(fires.sum()),
                periods=sorted(set(periods.tolist())), longest_wait=int(first.max()),
                train=ev)


def counter_train(n, d, first, T):
    """Rival: a mod-n counter that fires at zero and is reset to d."""
    c = first
    out = []
    for _ in range(T):
        out.append(c == 0)
        c = (d - 1) % n if c == 0 else c - 1
    return np.array(out)


def w1_all(maxq=13):
    rows = []
    for q in range(3, maxq + 1):
        for p in range(2, q):
            if math.gcd(p, q) != 1:
                continue
            n = p * q
            inv = pow(q - p, -1, n)
            law = lock = basin = counter = 0
            bits = []
            open_fire = []
            open_right = 0
            scr_regular = 0
            for k in range(n):
                d = (k * inv) % n or n
                c = w1_census(p, q, k)
                ok = c["periods"] == [d] and c["fires"] == c["states"]
                law += ok
                basin += c["fires"] == c["states"]
                if k == (q - p) % n:
                    lock = c["periods"] == [1]
                bits.append((k, d, c["recurrent"]))
                # rival counter, tick for tick, every start
                tr = c["train"]
                first = tr.argmax(0)
                same = all((counter_train(n, d, int(first[j]), tr.shape[0]) == tr[:, j]).all()
                           for j in range(0, tr.shape[1], max(1, tr.shape[1] // 97)))
                counter += same
                o = w1_census(p, q, k, "open")
                open_fire.append(o["fires"] / o["states"])
                open_right += o["periods"] == [d]
                sc = w1_census(p, q, k, scramble=k + 1)
                scr_regular += (len(sc["periods"]) == 1 and sc["periods"][0] > 0
                                and sc["fires"] == sc["states"])
            rec_ok = all(r == d * n for _, d, r in bits)
            rows.append(dict(p=p, q=q, kicks=n, law_holds=law, lock_at_q_minus_p=bool(lock),
                             full_basin=basin, counter_identical=counter,
                             recurrent_is_d_times_pq=rec_ok,
                             open_mean_firing_starts=round(float(np.mean(open_fire)), 4),
                             open_right_period=open_right, scrambled_single_rhythm=scr_regular))
            print(rows[-1], flush=True)
    return rows


# ---------------------------------------------------------------- World 2

def w2_map(p, q, k, scramble=None):
    """Exhaustive map over (A pattern, B pattern, slip)."""
    n = p * q
    cm = contact_map(p, q, scramble)
    A, B, S = [x.ravel() for x in np.meshgrid(np.arange(1 << p), np.arange(1 << q), np.arange(n), indexing="ij")]
    A1 = ((A << 1) | (A >> (p - 1))) & ((1 << p) - 1)
    B1 = ((B << 1) | (B >> (q - 1))) & ((1 << q) - 1)
    i, j = cm[0][S], cm[1][S]
    a = (A1 >> i) & 1
    b = (B1 >> j) & 1
    ex = a != b
    A2 = np.where(ex, A1 ^ (1 << i), A1)
    B2 = np.where(ex, B1 ^ (1 << j), B1)
    S2 = (S + k * (a - b)) % n
    f = (A2 * (1 << q) + B2) * n + S2
    return f, ex, (A, B, S)


def cycles(f, rec):
    """Cycle lengths and exchange counts over the recurrent set."""
    seen = np.zeros(len(f), bool)
    out = []
    for x in rec:
        if seen[x]:
            continue
        y, L = x, 0
        members = []
        while not seen[y]:
            seen[y] = True
            members.append(y)
            y = f[y]
            L += 1
        out.append(members)
    return out


def popcount(x):
    return np.array([bin(v).count("1") for v in x])


def w2_census(p, q, k, scramble=None):
    n = p * q
    f, ex, (A, B, S) = w2_map(p, q, k, scramble)
    rec = recurrent(f)
    cyc = cycles(f, rec)
    nb = popcount(B)
    na = popcount(A)
    inv = (S - k * nb) % n
    conserved = bool((inv[f] == inv).all() and ((na + nb)[f] == na + nb).all())
    frozen = [c for c in cyc if not ex[c].any()]
    frozen_nontrivial = sum(1 for c in frozen for x in c
                            if not ((A[x] == 0 and B[x] == 0) or (A[x] == (1 << p) - 1 and B[x] == (1 << q) - 1)))
    # a lone packet: its exchange rhythm on the attractor
    lone = {}
    for c in cyc:
        x = c[0]
        if na[x] + nb[x] == 1:
            e = ex[c]
            gaps = np.diff(np.flatnonzero(np.concatenate([e, e]))) if e.any() else []
            lone[tuple(sorted(set(np.asarray(gaps).tolist())))] = lone.get(tuple(sorted(set(np.asarray(gaps).tolist()))), 0) + 1
    lens = np.array([len(c) for c in cyc])
    rate = float(np.mean([ex[c].mean() for c in cyc for _ in c])) if len(cyc) else 0
    return dict(p=p, q=q, k=k, states=len(f), recurrent=len(rec),
                bits_lost=round(math.log2(len(f) / len(rec)), 3),
                eden=int(len(f) - len(np.unique(f))), cycles=len(cyc),
                longest_cycle=int(lens.max()), cycle_lengths=sorted(set(lens.tolist()))[:12],
                conserved=conserved, frozen_nontrivial=frozen_nontrivial,
                exchange_rate=round(rate, 4),
                lone_packet_gaps={str(list(g)): v for g, v in lone.items()})


def w2_all(pairs=((2, 3), (3, 4), (3, 5), (4, 5), (5, 6), (4, 7), (5, 7))):
    rows = []
    for p, q in pairs:
        n = p * q
        for k in range(n):
            r = w2_census(p, q, k)
            rows.append(r)
            tag = " <- ride" if r["lone_packet_gaps"].keys() == {"[1]"} else ""
            print(p, q, k, "rec", r["recurrent"], "/", r["states"], "lost", r["bits_lost"],
                  "cyc", r["cycles"], "max", r["longest_cycle"], "rate", r["exchange_rate"],
                  "lone", r["lone_packet_gaps"], "cons", r["conserved"],
                  "frozen+", r["frozen_nontrivial"], tag, flush=True)
    return rows


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("1", "both"):
        rows = w1_all()
        (OUT / "world1.json").write_text(json.dumps(rows, indent=1))
    if which in ("2", "both"):
        rows = w2_all()
        (OUT / "world2.json").write_text(json.dumps(rows, indent=1))
