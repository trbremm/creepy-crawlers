"""A vernier ring that learns a beat from one heard interval: computation setting geometry, in the compiler's engine.

    python autobrain/dna/learn_beat.py   -> autobrain/out/learn_beat.json

Two pairs of rings (p, q cells, coprime), one spark per ring. The TIMER pair is put back at the head by every tap, so
its spark cells hold the time since the last tap mod p and mod q (Chinese remainder: the interval, up to p*q). The
CLOCK pair is a vernier ring (vernier/grow.py): when both sparks reach the head together it flashes and they re-enter
at their entry contacts. Entries are latches. At a tap the clock's entry on cell i is copied from the timer's spark in
the MIRROR cell (-i mod n), and the tap forces a flash. Built with volumes.engine ops only (add, mul, select,
nonzero); every cell is a unit-delay link, so this is an ordinary descriptor the compiler builds and replays exactly."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from volumes import engine   # noqa: E402

ONE, ZERO = {"value": 1}, {"value": 0}


def link(name, initial=0):
    return {"from": name + ".out", "delay": 1, "initial": initial}


def node(op, *args):
    return dict(op=op, inputs=list(args))


def descriptor(p, q, mirror=True):
    """State cells hold this tick's state; `nx_*` nodes compute next tick's from it (two-phase, unit delay)."""
    N = {}
    for r, n in (("a", p), ("b", q)):
        for i in range(n):
            N[f"t{r}{i}"] = node("add", link(f"nt{r}{i}", int(i == 0)), ZERO)     # timer spark at head at tick 0
            N[f"c{r}{i}"] = node("add", link(f"nc{r}{i}", int(i == 0)), ZERO)     # clock spark at head at tick 0
            N[f"e{r}{i}"] = node("add", link(f"ne{r}{i}", int(i == 0)), ZERO)     # entry latch (contact), cell 0
    N["fs"] = node("select", "@tap", ONE, "meet.out")
    N["meet"] = node("mul", "ca0.out", "cb0.out")                                  # the one contact between rings
    N["fire"] = node("nonzero", "fs.out")
    for r, n in (("a", p), ("b", q)):
        for i in range(n):
            src = (-i) % n if mirror else i
            N[f"ne{r}{i}"] = node("select", "@tap", f"t{r}{src}.out", f"e{r}{i}.out")   # copy at a tap
            N[f"nt{r}{i}"] = node("select", "@tap", ONE if i == 1 % n else ZERO, f"t{r}{(i-1) % n}.out")
            N[f"nc{r}{i}"] = node("select", "fire.out", f"ne{r}{(i-1) % n}.out", f"c{r}{(i-1) % n}.out")
    outs = {"flash": dict(type="scalar", source="fs.out")}
    outs.update({f"c{r}{i}": dict(type="scalar", source=f"c{r}{i}.out") for r, n in (("a", p), ("b", q)) for i in range(n)})
    board = dict(inputs={"tap": "flag"}, nodes=N, outputs=outs)
    return dict(version=1, entry="learn", modules={"learn": board}, cases=[])


def compiled(p, q, mirror=True):
    prog = engine.Compiler(descriptor(p, q, mirror)).build({})
    return prog


def run(prog, p, q, taps, ticks):
    r = engine.Runner.from_program(prog)
    slot = prog["inputs"]["tap"][0]
    names = list(prog["outputs"])
    flashes, bad = [], 0
    for t in range(ticks):
        out = dict(zip(names, r.step([(slot, t in taps)])))
        if out["flash"] != "0":
            flashes.append(t)
        ca = sum(out[f"ca{i}"] != "0" for i in range(p))
        cb = sum(out[f"cb{i}"] != "0" for i in range(q))
        bad += ca != 1 or cb != 1
    return flashes, bad


def learn_once(prog, p, q, T, periods=5):
    L = T + periods*T + 1
    f, bad = run(prog, p, q, {0, T}, L)
    return f == [k*T for k in range(periods + 2) if k*T < L] and bad == 0


def main():
    res = dict(once={}, alias={}, control={}, relearn={}, cost={})
    for p, q in ((3, 4), (4, 5), (5, 7), (7, 8)):
        prog = compiled(p, q)
        res["cost"][f"{p}x{q}"] = dict(cells_relay=2*(p+q), latches=p+q, steps=len(prog["steps"]),
                                       slots=len(prog["names"])*prog["depth"], beats=p*q)
        ok = [T for T in range(1, p*q + 1) if learn_once(prog, p, q, T)]
        res["once"][f"{p}x{q}"] = dict(learned=len(ok), of=p*q)
        al = []
        for T in range(p*q + 1, p*q + 6):
            L = 6*T
            f, bad = run(prog, p, q, {0, T}, L)
            al.append(dict(heard=T, gaps=sorted({b - a for a, b in zip(f[1:], f[2:])}), bad=bad))
        res["alias"][f"{p}x{q}"] = al
        ctl = compiled(p, q, mirror=False)
        res["control"][f"{p}x{q}"] = [T for T in range(1, p*q + 1) if learn_once(ctl, p, q, T)]
        print(f"{p}x{q}: learned {len(ok)}/{p*q} beats from one interval; steps {res['cost'][f'{p}x{q}']['steps']}; "
              f"no-mirror control learns only {res['control'][f'{p}x{q}']}; heard {p*q+1} -> gaps {al[0]['gaps']}", flush=True)
    for p, q in ((3, 4), (4, 5)):
        prog = compiled(p, q)
        n = good = 0
        for T1 in range(1, p*q + 1):
            for T2 in range(1, p*q + 1):
                L = T1 + T2 + 5*T2 + 1
                f, bad = run(prog, p, q, {0, T1, T1 + T2}, L)
                want = ([0, T1] + [T1 + k*T1 for k in range(1, 99) if T1 + k*T1 < T1 + T2]
                        + [T1 + T2 + k*T2 for k in range(6) if T1 + T2 + k*T2 < L])
                n += 1
                good += f == want and bad == 0
        res["relearn"][f"{p}x{q}"] = dict(right=good, of=n)
        print(f"{p}x{q}: relearn {good}/{n} (every old and new beat), one spark per ring throughout", flush=True)
    res["certified"] = str(certify())
    print("artifact, 5x7 rings learning 23 ticks:", res["certified"])
    (ROOT/"autobrain/out/learn_beat.json").write_text(json.dumps(res, indent=1) + "\n")


def certify(p=5, q=7, T=23, periods=4):
    """an artifact the compiler builds and replays exactly: two taps T apart, then silence"""
    from volumes import artifacts as api
    d = descriptor(p, q)
    L = T + periods*T + 1
    d["cases"].append(dict(name=f"learn{T}", ticks=L, inputs={"tap": {"default": False, "at": {"0": True, str(T): True}}},
                           checks=[dict(tick=t, port="flash", equals=int(t % T == 0)) for t in range(L)]))
    art = api.build(d)
    return api.verify(art)


if __name__ == "__main__":
    main()

