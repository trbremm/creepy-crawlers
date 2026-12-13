"""Change a grown pulse ring's beat by switching which cell docks to the head (owner's open question after #46).

    python autobrain/dna/contact_switch.py   -> autobrain/out/contact_switch.json

Built on volumes/genome.py's lattice and cells and run in volumes/engine (exact scalar replay). A chain of N cells is
folded so that cell a-1 and the tip N-1 both touch the head; a live flag `long` picks which contact feeds the head.
Contact models: "intact" (the docked cell still feeds the tail) and "insulated" (a docked cell stops feeding the tail).
Every switch tick of a lap, both directions, and three local switch rules (head holds the packet; tail empty; the docking cell holds the packet)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from volumes import engine, genome as G   # noqa: E402


def two_contact_shape(n, a, hinges=4):
    """Breadth-first pivots of a straight chain (the grower's moves) until cells a-1 and n-1 both touch cell 0."""
    from collections import deque
    body = tuple((i, 0) for i in range(n))
    q, seen = deque([(body, [])]), {body}
    while q:
        s, moves = q.popleft()
        if G.adjacent(s[0], s[a-1]) and G.adjacent(s[0], s[-1]):
            return s, moves
        if len(moves) == hinges:
            continue
        for i in range(1, n-1):
            for t in (1, -1):
                b = G.pivot(s, i, t)
                if b not in seen and len(set(b)) == n:
                    seen.add(b)
                    q.append((b, moves + [[i, t]]))
    return None, None


def descriptor(n, a, model):
    zero = {"value": 0}
    nodes = {}
    # head: one packet at tick 0 (initial value on the long contact's link), then whichever contact is docked
    nodes["c0"] = G.node("select", "@long", G.link(f"c{n-1}", 1), G.link(f"c{a-1}", 1))
    for i in range(1, n):
        prev = G.link(f"c{i-1}")
        if i == a and model == "insulated":   # the docked short-ring cell stops feeding the tail while docked
            nodes[f"c{i}"] = G.node("select", "@long", prev, zero)
        else:
            nodes[f"c{i}"] = G.node("add", prev, zero)
    board = dict(inputs={"long": "flag"}, nodes=nodes,
                 outputs={**{f"c{i}": dict(type="scalar", source=f"c{i}.out") for i in range(n)}})
    return dict(version=1, entry="ring", modules={"ring": board}, cases=[])


def runner(d):
    prog = engine.Compiler(d).build({})
    r = engine.Runner.from_program(prog)
    return r, prog["inputs"]["long"][0], list(prog["outputs"])


def run(n, a, model, start_long, switch_at, rule, after=4):
    """Run start mode for one full settle lap plus `switch_at` ticks; then request the other mode; the contact flips
    when `rule` allows (now / head holds the packet / tail empty). Returns outcome after `after` new periods."""
    r, slot, outs = runner(descriptor(n, a, "intact" if model == "intact" else "insulated"))
    mode = start_long
    old, new = (n, a) if start_long else (a, n)
    want, flipped, t = not start_long, None, 0
    cells = None
    warm = 2*max(n, a)          # let the start mode settle (intact model: shed copies die at the tip)
    states = []
    total = warm + switch_at + n + after*new + 1
    for t in range(total):
        req = t >= warm + switch_at
        if req and mode != want:
            occupied = [i for i, v in enumerate(cells or []) if v != "0"]
            ok = {"now": True,
                  "head": 0 in occupied,
                  "tail": not any(i >= a for i in occupied),
                  "dock": a-1 in occupied}[rule]      # the docking cell itself holds the packet: fully local
            if ok:
                mode, flipped = want, t
        out = r.step([(slot, mode)])
        cells = [str(x) for x in out]
        states.append(cells)
    if flipped is None:
        return dict(outcome="never switched")
    tail = states[-after*new:]
    counts = [sum(v != "0" for v in s) for s in tail]
    head = [s[0] != "0" for s in tail]
    if max(counts) == 0:
        return dict(outcome="lost", wait=flipped-(warm+switch_at))
    live = counts if model == "insulated" else [sum(v != "0" for v in s[:new]) for s in tail]
    beats = [i for i, h in enumerate(head) if h]
    gaps = {b-c for b, c in zip(beats[1:], beats)}
    if max(live) > 1:
        out = "doubled"
    elif gaps == {new}:
        out = "kept"
    else:
        out = f"wrong beat {sorted(gaps)}"
    return dict(outcome=out, wait=flipped-(warm+switch_at))


def main():
    rows = []
    for a, n in ((4, 6), (8, 10), (6, 10), (4, 8), (4, 10)):   # last two: controls with a <= N - a
        shape, moves = two_contact_shape(n, a)
        print(f"short ring {a} / long ring {n}: lattice shape {'found' if shape else 'NOT found'} {moves}")
        for model in ("intact", "insulated"):
            for start_long in (True, False):
                lap = n if start_long else a
                for rule in ("now", "head", "tail", "dock"):
                    res = [run(n, a, model, start_long, s, rule) for s in range(lap)]
                    tally = {}
                    for x in res:
                        tally[x["outcome"]] = tally.get(x["outcome"], 0) + 1
                    waits = max(x.get("wait", 0) for x in res)
                    rows.append(dict(a=a, n=n, shape=shape, moves=moves, model=model,
                                     direction="shorten" if start_long else "lengthen", rule=rule,
                                     switch_ticks=lap, tally=tally, max_wait=waits))
                    print(f"  {model:9} {'shorten ' if start_long else 'lengthen'} rule {rule:4}: {tally}  max wait {waits}")
    (ROOT/"autobrain/out/contact_switch.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
