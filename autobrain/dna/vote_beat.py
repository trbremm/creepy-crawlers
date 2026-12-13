"""The beat clock with a vote on each ring, as a circuit (log 2026-12-13 1851).

    python autobrain/dna/vote_beat.py   -> autobrain/out/vote_beat.json

learn_beat.py's board (timer pair reset by taps, vernier clock pair, entry latches written at a tap through the
MIRROR) with one change: each clock cell also has a counter. At every tap after the first, the counter of the cell
that mirrors the timer's spark gets +1, and the entry latch takes the WINNER of the counts: cell i wins if its count
is strictly above every earlier cell and at least every later cell, so exactly one cell wins (ties to the lowest
cell). Comparisons are thresholds of count differences, multiplied: p(p-1) + q(q-1) of them, a ring-wide chooser
(L72). Built with volumes.engine ops only; the latches are still written only at a tap, as in L141."""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from volumes import engine   # noqa: E402

ONE, ZERO, HALF = {"value": 1}, {"value": 0}, {"value": "1/2"}


def link(name, initial=0):
    return {"from": name + ".out", "delay": 1, "initial": initial}


def node(op, *args):
    return dict(op=op, inputs=list(args))


def descriptor(p, q):
    N = {}
    for r, n in (("a", p), ("b", q)):
        for i in range(n):
            N[f"t{r}{i}"] = node("add", link(f"nt{r}{i}", int(i == 0)), ZERO)
            N[f"c{r}{i}"] = node("add", link(f"nc{r}{i}", int(i == 0)), ZERO)
            N[f"e{r}{i}"] = node("add", link(f"ne{r}{i}", int(i == 0)), ZERO)
            N[f"v{r}{i}"] = node("add", link(f"nv{r}{i}"), ZERO)                       # vote counter
    N["fs"] = node("select", "@tap", ONE, "meet.out")
    N["meet"] = node("mul", "ca0.out", "cb0.out")
    N["fire"] = node("nonzero", "fs.out")
    N["seen"] = node("add", link("nseen"), ZERO)                                       # a tap was heard before
    N["nseen"] = node("select", "@tap", ONE, "seen.out")
    N["vt"] = node("select", "@tap", "seen.out", ZERO)
    N["vote"] = node("nonzero", "vt.out")                                              # a tap that ends a gap
    for r, n in (("a", p), ("b", q)):
        for i in range(n):
            m = (-i) % n                                                               # the mirror cell
            N[f"inc{r}{i}"] = node("select", "vote.out", f"t{r}{m}.out", ZERO)
            N[f"nv{r}{i}"] = node("add", f"v{r}{i}.out", f"inc{r}{i}.out")
            N[f"neg{r}{i}"] = node("half", f"nv{r}{i}.out")
        for i in range(n):
            prod = ONE
            for j in range(n):
                if j == i:
                    continue
                k = f"{r}{i}_{j}"
                N[f"d{k}"] = node("add", f"nv{r}{i}.out", f"neg{r}{j}.out")
                N[f"s{k}"] = node("add", f"d{k}.out", HALF if j > i else {"value": "-1/2"})   # >= later, > earlier
                N[f"h{k}"] = node("threshold", f"s{k}.out", HALF, ONE)                  # +1 / -1
                N[f"g{k}"] = node("add", f"h{k}.out", ONE)                              # 2 / 0
                N[f"w{k}"] = node("mul", prod, f"g{k}.out") if prod is not ONE else node("mul", f"g{k}.out", HALF)
                prod = f"w{k}.out"
            if prod is ONE:
                N[f"win{r}{i}"] = node("add", ONE, ZERO)
            else:
                # the first factor was halved, the rest are 2 or 0: rescale by 2^-(n-2)
                N[f"win{r}{i}"] = node("mul", prod, {"value": f"1/{2 ** (n - 2)}"})
            N[f"pick{r}{i}"] = node("select", "vote.out", f"win{r}{i}.out", f"t{r}{(-i) % n}.out")
            N[f"ne{r}{i}"] = node("select", "@tap", f"pick{r}{i}.out", f"e{r}{i}.out")
            N[f"nt{r}{i}"] = node("select", "@tap", ONE if i == 1 % n else ZERO, f"t{r}{(i-1) % n}.out")
            N[f"nc{r}{i}"] = node("select", "fire.out", f"ne{r}{(i-1) % n}.out", f"c{r}{(i-1) % n}.out")
    outs = {"flash": dict(type="scalar", source="fs.out")}
    outs.update({f"c{r}{i}": dict(type="scalar", source=f"c{r}{i}.out") for r, n in (("a", p), ("b", q)) for i in range(n)})
    outs.update({f"e{r}{i}": dict(type="scalar", source=f"e{r}{i}.out") for r, n in (("a", p), ("b", q)) for i in range(n)})
    board = dict(inputs={"tap": "flag"}, nodes=N, outputs=outs)
    return dict(version=1, entry="vote", modules={"vote": board}, cases=[])


def compiled(p, q):
    return engine.Compiler(descriptor(p, q)).build({})


def run(prog, p, q, taps, ticks):
    r = engine.Runner.from_program(prog)
    slot = prog["inputs"]["tap"][0]
    names = list(prog["outputs"])
    flashes, bad = [], 0
    for t in range(ticks):
        out = dict(zip(names, r.step([(slot, t in taps)], encode_output=False)))
        if out["flash"]:
            flashes.append(t)
        bad += sum(out[f"ca{i}"] != 0 for i in range(p)) != 1 or sum(out[f"cb{i}"] != 0 for i in range(q)) != 1
        bad += sum(out[f"ea{i}"] != 0 for i in range(p)) != 1 or sum(out[f"eb{i}"] != 0 for i in range(q)) != 1
    return flashes, bad


def reference(p, q, gaps):
    """plain per-ring vote, indexed by entry cell, ties to the lowest cell (the toy's JS rule)"""
    VA, VB = [0] * p, [0] * q
    for g in gaps:
        VA[(-g) % p] += 1
        VB[(-g) % q] += 1
    ea, eb = VA.index(max(VA)), VB.index(max(VB))
    for b in range(1, p * q + 1):
        if (-b) % p == ea and (-b) % q == eb:
            return b


def learned(prog, p, q, gaps):
    taps = [0]
    for g in gaps:
        taps.append(taps[-1] + g)
    L = taps[-1] + 3 * p * q + 1
    f, bad = run(prog, p, q, set(taps), L)
    after = [t for t in f if t >= taps[-1]]
    beats = sorted({b - a for a, b in zip(after, after[1:])})
    return (beats[0] if len(beats) == 1 else None), bad


def noisy_gaps(rng, T, w, wild, pq, n):
    out = []
    for _ in range(n):
        if rng.random() < wild:
            out.append(rng.randint(1, pq))
        elif rng.random() < 0.5:
            out.append(T)
        else:
            out.append(max(1, T + rng.randint(-w, w)))
    return out


def main():
    res = dict(single={}, agree=[], cost={})
    for p, q in ((3, 4), (4, 5), (5, 7), (7, 8)):
        prog = compiled(p, q)
        res["cost"][f"{p}x{q}"] = dict(nodes=len(descriptor(p, q)["modules"]["vote"]["nodes"]), steps=len(prog["steps"]),
                                       counters=p + q, comparisons=p * (p - 1) + q * (q - 1))
        ok = sum(learned(prog, p, q, [T]) == (T, 0) for T in range(1, p * q + 1))
        res["single"][f"{p}x{q}"] = dict(learned=ok, of=p * q)
        print(f"{p}x{q}: two taps teach {ok}/{p*q}; {res['cost'][f'{p}x{q}']}", flush=True)
    for p, q in ((5, 7), (7, 8)):
        prog = compiled(p, q)
        for w in (1, 2, 3):
            for seed in (0, 1, 2):
                rng = random.Random(1000 * seed + 10 * w + p)
                n = agree = right = right_last = bad_runs = 0
                for _ in range(60):
                    T = rng.randint(1 + w, p * q - w)
                    gaps = noisy_gaps(rng, T, w, 0.1, p * q, 15)
                    got, bad = learned(prog, p, q, gaps)
                    ref = reference(p, q, gaps)
                    n += 1
                    agree += got == ref
                    right += got == T
                    right_last += gaps[-1] == T
                    bad_runs += bad > 0
                row = dict(p=p, q=q, w=w, seed=seed, trials=n, agree=agree, right=right, last_right=right_last,
                           spark_or_latch_errors=bad_runs)
                res["agree"].append(row)
                print(row, flush=True)
    res["certified"] = str(certify())
    print("artifact:", res["certified"])
    (ROOT / "autobrain/out/vote_beat.json").write_text(json.dumps(res, indent=1) + "\n")


def certify(p=5, q=7):
    """noisy taps (gaps 12, 13, 12, 30, 12, 11, 12) teach 12; the compiler builds and replays it exactly"""
    from volumes import artifacts as api
    gaps = [12, 13, 12, 30, 12, 11, 12]
    taps = [0]
    for g in gaps:
        taps.append(taps[-1] + g)
    L = taps[-1] + 4 * 12 + 1
    d = descriptor(p, q)
    d["cases"].append(dict(name="vote12", ticks=L, inputs={"tap": {"default": False, "at": {str(t): True for t in taps}}},
                           checks=[dict(tick=t, port="flash", equals=int((t - taps[-1]) % 12 == 0))
                                   for t in range(taps[-1], L)]))
    art = api.build(d)
    return api.verify(art)


if __name__ == "__main__":
    main()
