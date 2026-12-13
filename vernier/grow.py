"""Grow a beat from a shape in space-time, through the real scalar engine.

Request: a beat of d ticks.  Gene: two ring pitches p, q (coprime, p*q >= d) and
nothing else.  Development: the packets re-enter their rings d mod p and d mod q
cells before the head each time both heads fire together.  That is the vernier
world seen from the travelling packets: the event moves the contact, and the size
of the move is the beat.  Cells: p + q for any beat up to p*q.

Uses the compiler as it is (volumes.artifacts, volumes.engine); changes nothing
in volumes/.

    python -m vernier.grow          # every beat for several pitch pairs + table
"""
import json
import math
import pathlib

from volumes import artifacts as api, engine

OUT = pathlib.Path(__file__).parent / "results"
ZERO = {"value": 0}
ONE = {"value": 1}


def link(name, initial=0):
    return {"from": name + ".out", "delay": 1, "initial": initial}


def node(op, *args):
    return dict(op=op, inputs=list(args))


def pitches(d):
    """Smallest p+q, coprime, p*q >= d (the gene the request folds into)."""
    best = None
    for q in range(2, d + 2):
        for p in range(2, q):
            if math.gcd(p, q) == 1 and p * q >= d and (best is None or p + q < sum(best)):
                best = (p, q)
    return best


def gene(d, pq=None):
    p, q = pq or pitches(d)
    engine.require(math.gcd(p, q) == 1 and 1 <= d <= p * q, "beat must fit the two rings")
    return dict(version=1, beat=d, pitches=[p, q], entries=[d % p, d % q])


def ring(nodes, tag, n, entry):
    """Unit-delay ring of n cells, head = cell 0.  On an event the packet leaves the
    head and re-enters `entry` ticks before the head (0 = a full lap, no contact)."""
    nodes[f"{tag}0"] = node("add", link(f"{tag}{n-1}", 1), ZERO)   # one packet at the head
    if entry:
        # the packet that fired does not travel on
        nodes[f"{tag}gone"] = node("mul", f"{tag}0.out", "quiet.out")
    for i in range(1, n):
        prev = link(f"{tag}gone" if (i == 1 and entry) else f"{tag}{i-1}")
        if i == n - 1:  # tip gate, as in the genome's ring: open cuts the ring
            prev_node = f"{tag}tipin"
            nodes[prev_node] = node("add", prev, ZERO)
            cell = node("select", "@open", ZERO, prev_node + ".out")
        else:
            cell = node("add", prev, ZERO)
        if entry and i == n - entry:
            nodes[f"{tag}{i}pass"] = cell
            cell = node("select", "fire.out", ONE, f"{tag}{i}pass.out")
        nodes[f"{tag}{i}"] = cell


def descriptor(g):
    p, q = g["pitches"]
    ea, eb = g["entries"]
    nodes = {}
    nodes["event"] = node("mul", "a0.out", "b0.out")       # the one contact between the rings
    nodes["fire"] = node("nonzero", "event.out")
    nodes["quiet"] = node("select", "fire.out", ZERO, ONE)
    ring(nodes, "a", p, ea)
    ring(nodes, "b", q, eb)
    board = dict(inputs={"open": "flag"}, nodes=nodes,
                 outputs={"flash": dict(type="scalar", source="event.out")})
    return dict(version=1, entry="vernier", modules={"vernier": board}, cases=[])


def measure(d, beat, laps=4):
    program = engine.Compiler(d).build({}, prune_dead=True)
    runner = engine.Runner.from_program(program)
    slot = program["inputs"]["open"][0]
    ticks = laps * beat + 1
    trace = [runner.step([(slot, False)])[0] for _ in range(ticks)]
    return dict(steps=len(program["steps"]), slots=len(program["names"]) * program["depth"],
                passed=trace == [str(int(t % beat == 0)) for t in range(ticks)])


def certify(d, beat):
    ticks = 4 * beat + 1
    checks = [dict(tick=t, port="flash", equals=int(t % beat == 0)) for t in range(ticks)]
    d["cases"].append(dict(name="beat", ticks=ticks, inputs={"open": {"default": False}}, checks=checks))
    return api.build(d)


def ring_cells(d):
    """What today's genome grows (volumes/genome.py): a plain ring of d cells, or
    d/2 cells with a reversing seam when d/2 is even; even beats only."""
    if d % 2:
        return None
    return d // 2 if d % 4 == 0 and d >= 8 else d


def moire_static(d):
    """Rings that never move their contact: lengths must multiply out to d exactly."""
    f, n, x = [], d, 2
    while x * x <= n:
        if n % x == 0:
            m = 1
            while n % x == 0:
                n //= x; m *= x
            f.append(m)
        x += 1
    if n > 1:
        f.append(n)
    return sum(f) if len(f) > 1 else d


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rows = []
    for p, q in [(2, 3), (3, 4), (3, 5), (4, 5), (5, 6), (5, 7), (7, 8), (9, 10), (12, 13)]:
        ok = []
        for d in range(1, p * q + 1):
            g = gene(d, (p, q))
            m = measure(descriptor(g), d)
            ok.append(m["passed"])
            last = m
        rows.append(dict(p=p, q=q, beats=p * q, passed=sum(ok), cells=p + q, steps=last["steps"], slots=last["slots"]))
        print(rows[-1], flush=True)
    table = []
    for d in list(range(4, 17)) + [24, 30, 35, 48, 60, 97, 100, 120, 156]:
        g = gene(d)
        desc = descriptor(g)
        m = measure(desc, d)
        art = certify(desc, d)
        table.append(dict(beat=d, pitches=g["pitches"], entries=g["entries"], cells=sum(g["pitches"]),
                          steps=m["steps"], slots=m["slots"], passed=m["passed"], verify=str(api.verify(art)),
                          genome_ring_cells=ring_cells(d), static_moire_cells=moire_static(d)))
        print(table[-1], flush=True)
        if d in (10, 35, 97):
            api.write(OUT / f"beat{d}.gene.json", g)
            api.write(OUT / f"beat{d}.circuit.json", art)
    (OUT / "grow.json").write_text(json.dumps(dict(pairs=rows, table=table), indent=1))
