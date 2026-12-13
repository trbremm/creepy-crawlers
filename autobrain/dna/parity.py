"""The checkerboard costs a clock one bit (log 2026-12-13 2202).

    python autobrain/dna/parity.py   -> autobrain/out/parity.json

E1  every genome of the genome-fold grammar (volumes/genome.py) that closes a ring: are its flash gaps ever odd?
E2  random silence-keeping circuits on a square grid with unit links: odd gaps? Controls: one lag link (delay 2),
    one pacemaker cell (silence -> 1), packets on both colours, one self-link (a latch).
E3  the lag gene: genome.fold + one delay-2 link closes odd periods 5..15 (engine, exact artifact); vernier coverage
    of coprime pairs with and without lags, from contact parity.
"""
import itertools
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from volumes import genome as G, engine, artifacts as api   # noqa: E402

OUT = ROOT / "autobrain" / "out" / "parity.json"


def gaps(times):
    return [b - a for a, b in zip(times, times[1:])]


# ---------- E1: the grammar ----------
def e1():
    """fold depends only on cell count, turn set and hinges (bud, target, budget only pick among them)"""
    rows = odd = 0
    periods, seen = set(), set()
    for n in range(4, 17):
        body = tuple((i, 0) for i in range(n))
        for turns in ([1], [-1], [1, -1]):
            for hinges in range(0, 4):
                g = dict(turns=turns, hinges=hinges)
                res = G.fold(body, g)
                if res is None:
                    continue
                shape, _ = res
                for sign in (1, -1):
                    if (shape, sign) in seen:
                        continue
                    seen.add((shape, sign))
                    for toggle in ((False, True) if sign > 0 else (False,)):
                        d = G.descriptor(shape, sign, toggle=toggle)
                        prog = engine.Compiler(d).build({}, prune_dead=True)
                        r = engine.Runner.from_program(prog)
                        slot = prog["inputs"]["open"][0]
                        tr = [r.step([(slot, False)])[0] for _ in range(70)]
                        hits = [t for t, x in enumerate(tr) if x != "0"]
                        gs = gaps(hits)
                        rows += 1
                        odd += any(x % 2 for x in gs)
                        if gs:
                            periods.add(gs[-1])
    return dict(distinct_grown_circuits=rows, with_odd_gap=odd, periods=sorted(periods))


# ---------- E2: the law beyond the grammar ----------
W = 6
SITES = [(x, y) for x in range(W) for y in range(W)]


def nbrs(s):
    x, y = s
    return [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < W and 0 <= y + dy < W]


def circuit(rng, control):
    """per site: op and input links (source site, delay); silence-keeping ops only"""
    C = {}
    for s in SITES:
        nb = nbrs(s)
        op = rng.choice(["add", "mul", "half", "clip", "select", "sum3"])
        ins = [(rng.choice(nb), 1) for _ in range(3)]
        C[s] = [op, ins]
    lag_site = self_site = pace_site = None
    if control == "lag":
        lag_site = rng.choice(SITES); C[lag_site][1][0] = (C[lag_site][1][0][0], 2)
    if control == "self":
        self_site = rng.choice(SITES); C[self_site][1][1] = (self_site, 1)
    if control == "pacemaker":
        pace_site = rng.choice(SITES); C[pace_site][0] = "not"
    seeds_on = [s for s in SITES if (s[0] + s[1]) % 2 == 0]
    if control == "colours":
        seeds_on = SITES
    init = {s: rng.choice([1, -1]) for s in rng.sample(seeds_on, 4)}
    return C, init


def apply(op, a, b, c):
    if op == "add": return a + b
    if op == "mul": return a * b
    if op == "half": return -a
    if op == "clip": return max(-1, min(1, a))
    if op == "select": return b if a != 0 else c
    if op == "sum3": return max(-2, min(2, a + b + c))
    if op == "not": return 1 if (a == 0 and b == 0 and c == 0) else 0   # a pacemaker: silence -> 1
    raise ValueError(op)


def simulate(C, init, ticks=64):
    hist = [{s: init.get(s, 0) for s in SITES}]
    for t in range(1, ticks):
        cur = {}
        for s, (op, ins) in C.items():
            vals = [hist[t - d][src] if t - d >= 0 else 0 for src, d in ins]
            cur[s] = max(-2, min(2, apply(op, *vals)))      # bounded values; clamping keeps silence silent
        hist.append(cur)
    return hist


def odd_gap(hist):
    for s in SITES:
        times = [t for t, h in enumerate(hist) if h[s] != 0]
        if any(g % 2 for g in gaps(times)):
            return True
    return False


def e2():
    res = {}
    for control in ("none", "lag", "pacemaker", "colours", "self"):
        row = []
        for seed in (0, 1, 2):
            rng = random.Random(1000 * seed + 7)
            odd = alive = 0
            for _ in range(2000):
                C, init = circuit(rng, control)
                h = simulate(C, init)
                alive += any(v != 0 for v in h[-1].values())
                odd += odd_gap(h)
            row.append(dict(seed=seed, circuits=2000, still_active_at_end=alive, with_odd_gap=odd))
        res[control] = row
        print("E2", control, [(r["with_odd_gap"], r["still_active_at_end"]) for r in row], flush=True)
    return res


# ---------- E3: the lag gene ----------
def lag_descriptor(shape):
    """genome.descriptor's plain ring, but the link head -> cell 1 is a lag of 2 ticks"""
    n = len(shape)
    engine.require(G.adjacent(shape[0], shape[-1]), "ring must close")
    zero = {"value": 0}
    nodes = {"c0": G.node("add", G.link(f"c{n-1}", 1), zero)}
    for i in range(1, n):
        prev = G.link(f"c{i-1}", delay=2 if i == 1 else 1)          # the lag: head -> cell 1 takes two ticks
        nodes[f"c{i}"] = (G.node("select", "@open", zero, prev) if i == n - 1 else G.node("add", prev, zero))
    return G.spec(nodes, "c0.out")


def polygon_with_chord(n, k):
    """a self-avoiding lattice ring of n cells whose head (cell 0) also touches cell k: one exists?"""
    def adj(a, b): return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
    path = [(0, 0)]
    used = {(0, 0)}

    def dfs():
        if len(path) == n:
            return adj(path[-1], path[0]) and adj(path[0], path[k])
        x, y = path[-1]
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            c = (x + dx, y + dy)
            if c in used:
                continue
            if abs(c[0]) + abs(c[1]) > n - len(path):      # must still get home
                continue
            path.append(c); used.add(c)
            if dfs():
                return True
            path.pop(); used.discard(c)
        return False
    return dfs()


def e3():
    odd = []
    for period in range(5, 16, 2):
        n = period - 1
        g = dict(version=1, target=period, bud=[1, 0], turns=[1, -1], hinges=2, signs=[1], budget=16)
        body = tuple((i, 0) for i in range(n))
        res = G.fold(body, g)
        shape, moves = res
        d = lag_descriptor(shape)
        m = G.measure(d, period)
        art = G.certify(d, period)
        odd.append(dict(period=period, cells=n, moves=moves, passed=m["passed"], steps=m["steps"],
                        artifact=str(api.verify(art))))
        print("E3 odd ring", odd[-1], flush=True)
    # vernier coverage from contact parity. Ring of n cells, plus lag L (0/1) on the ring -> period P = n + L.
    # A head contact to cell k (k odd on the checkerboard) with contact delay c (1, or 2 with a lag) re-enters
    # (n - k) + c ticks before the next head visit... entry e = P - ((n - k) + c) mod P counted as in vernier.grow:
    # the packet next reaches the head after (n - k) + c ticks, so beats d need d mod P == (n - k) + c (mod P).
    cover = {}
    pairs = [(p, q) for q in range(3, 13) for p in range(2, q) if math.gcd(p, q) == 1]
    for design in ("unit", "ring_lag", "ring_and_contact_lag"):
        total = got = pairs_ok = 0
        for p, q in pairs:
            ok_pair = True
            sets = []
            for P in (p, q):
                opts = []
                for L in ((0,) if design == "unit" else (0, 1)):
                    n = P - L
                    if n < 4 or n % 2:          # a closed unit ring on the grid has an even number of cells
                        continue
                    ks = [k for k in range(1, n) if k % 2 == 1]   # head colour 0, neighbours odd
                    cs = (1,) if design != "ring_and_contact_lag" else (1, 2)
                    # the ring's lag (if any) sits after cell j; a packet entering at k crosses it iff k <= j.
                    # The gene may place it anywhere (j = 0..n-2); each placement is one grown circuit.
                    for j in (range(n - 1) if L else (None,)):
                        opts.append({((n - k) + (L if j is not None and k <= j else 0) + c) % P
                                     for k in ks for c in cs} | {0})   # 0: no contact, a full lap
                if not opts:
                    ok_pair = False
                    sets.append(set())
                else:
                    sets.append(set().union(*opts))
            beats = [d for d in range(1, p * q + 1) if (d % p) in sets[0] and (d % q) in sets[1]] if ok_pair else []
            total += p * q
            got += len(beats)
            pairs_ok += ok_pair and len(beats) == p * q
        cover[design] = dict(pairs=len(pairs), pairs_with_every_beat=pairs_ok, beats=got, of=total)
        print("E3 vernier", design, cover[design], flush=True)
    chords = {n: [k for k in range(1, n) if k % 2 == 1 and not polygon_with_chord(n, k)] for n in range(4, 15, 2)}
    print("E3 head contacts with no lattice ring (n: missing odd k):", chords, flush=True)
    even_k = {n: [k for k in range(2, n - 1, 2) if polygon_with_chord(n, k)] for n in range(4, 13, 2)}
    print("E3 even-k contacts that exist (should be none):", even_k, flush=True)
    return dict(odd_rings=odd, vernier=cover, missing_odd_contacts=chords, even_contacts_found=even_k)


if __name__ == "__main__":
    out = {}
    out["e1"] = e1(); print("E1", out["e1"], flush=True)
    out["e3"] = e3()
    out["e2"] = e2()
    OUT.write_text(json.dumps(out, indent=1) + "\n")
