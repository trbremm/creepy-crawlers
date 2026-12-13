"""Replay #61 through a pulse circuit grown by #46. Run python -m volumes.genome_recall."""
from fractions import Fraction
from itertools import product
import json

from . import engine, genome, rotate_recall as field


def receiver():
    record, desc, _ = genome.develop(genome.gene("Flash every 4 ticks"))
    winner = record["winner"]
    body = tuple((i, 0) for i in range(winner["cells"]))
    for hinge, turn in winner["moves"]:
        body = genome.pivot(body, hinge, turn)
    assert genome.descriptor(body, winner["sign"])["modules"] == desc["modules"]
    # Mount at the centre, scale and rotate 45 degrees. The head faces +x.
    sites = [(2*(1-x-y), 2*(x-y), 0) for x, y in body]
    opposite = [sites.index(tuple(-x for x in p)) for p in sites]
    board = desc["modules"]["ring"]
    board["inputs"].update(near="scalar", far="scalar")
    nodes = board["nodes"]
    nodes["invert"] = genome.node("half", "@far")
    nodes["contrast"] = genome.node("add", "@near", "invert.out")
    for i, axis in enumerate(("real", "imag")):
        nodes[axis+"neg"] = genome.node("half", f"c{opposite[i]}.out")
        nodes[axis+"weight"] = genome.node("add", f"c{i}.out", axis+"neg.out")
        nodes[axis+"term"] = genome.node("mul", "contrast.out", axis+"weight.out")
        # Sum this term and the last three through a chain of local delayed adds.
        prev = axis+"term"
        for n in range(1, 4):
            name = axis+str(n)
            nodes[name] = genome.node("add", axis+"term.out", genome.link(prev))
            prev = name
        board["outputs"][axis] = dict(type="scalar", source=prev+".out")
    del board["outputs"]["flash"]
    program = engine.Compiler(desc).build({}, prune_dead=True)
    return program, dict(winner=winner, sites=sites, opposite=opposite,
                         steps=len(program["steps"]), slots=len(program["names"])*program["depth"])


def poses(build):
    a, b = (build["sites"][i] for i in (0, build["opposite"][0]))
    def turn(p, k):
        return p[-k:]+p[:-k]
    return [(turn(a, k), turn(b, k)) for k in range(3)]


def start_ring(program, cut=False):
    """Warm once and return a lap reader that preserves the circulating packet."""
    run = engine.Runner.from_program(program)
    slots = program["inputs"]
    def tick(u, v):
        vals = dict(open=cut, near=Fraction(float(u)), far=Fraction(float(v)))
        return run.step([(slots[k][0], v) for k, v in vals.items()])
    for _ in range(4):
        tick(0, 0)
    def lap(near, far):
        if len(near) != 4 or len(far) != 4:
            raise ValueError("A lap requires four samples per contact")
        for u, v in zip(near, far):
            out = tick(u, v)
        pair = dict(zip(program["outputs"], out))
        return complex(Fraction(pair["real"]), Fraction(pair["imag"]))
    return lap


def scan(program, waves, contacts, cut=False):
    lap = start_ring(program, cut)
    for a, b in contacts:
        yield lap(field.trace(waves, a), field.trace(waves, b) if b is not None else [0]*4)


def main():
    program, build = receiver()
    xyz = poses(build)
    sources = field.SOURCES
    solo = field.simulate(sources[:1], [[1., 0., 0., 0.]])
    ref = field.read(solo, *xyz[0])
    tests = dict(turn=xyz, fixed=xyz[:1]*3, cut=xyz,
                 collapsed=[(a, a) for a, _ in xyz],
                 diagonal=[((1, 1, 0), (-1, -1, 0))])
    a, b = xyz[0]
    c, d = xyz[1]
    tilted = [(tuple(x-y for x, y in zip(p, q))) for p, q in [(a, c), (b, d)]]
    single = [(a, None)]
    local = {k:next(scan(program, solo, v)) for k, v in
             dict(single=single, tilted=[tilted], diagonal=tests["diagonal"]).items()}
    rows = []
    diagonal = {}
    error = 0.
    for msg in product(range(4), repeat=3):
        pulses = [[float(t == m) for t in range(4)] for m in msg]
        waves = field.simulate(sources, pulses)
        row = dict(msg=msg)
        for name, contacts in tests.items():
            zs = list(scan(program, waves, contacts, cut=name=="cut"))
            row[name] = [field.decode(z, ref) for z in zs]
            if name == "turn":
                row["phasors"] = [[z.real, z.imag] for z in zs]
                for z, pair in zip(zs, xyz):
                    error = max(error, abs(z-field.read(waves, *pair)))
            if name == "diagonal":
                diagonal[msg] = zs[0]
                row["mixed"] = [zs[0].real, zs[0].imag]
                row["mixed_local"] = [field.decode(zs[0], local["diagonal"])]
        loud = field.simulate(sources, [pulses[0], [1e4*x for x in pulses[1]], pulses[2]])
        shifted = field.simulate([sources[0], (2, 2, 0), sources[2]], pulses)
        for key, frames, pair, cal in (
                ("single", waves, single, local["single"]),
                ("loud_single", loud, single, local["single"]),
                ("loud_pair", loud, xyz[:1], ref),
                ("shifted", shifted, xyz[:1], ref),
                ("tilted", shifted, [tilted], ref)):
            z = next(scan(program, frames, pair))
            row[key] = [field.decode(z, cal)]
            row[key+"_raw"] = [z.real, z.imag]
        row["tilted_local"] = [field.decode(z, local["tilted"])]
        rows.append(row)
    keys = list(tests)+["mixed_local","single","loud_single","loud_pair","shifted","tilted","tilted_local"]
    scores = {k:sum(a == b for r in rows for a, b in zip(r[k], r["msg"])) for k in keys}
    swap = max(abs(z-diagonal[y, x, w]) for (x, y, w), z in diagonal.items())
    print(json.dumps(dict(build=build, reference=[ref.real, ref.imag], scores=scores,
                          local={k:[z.real, z.imag] for k, z in local.items()},
                          max_error=error, max_swap_change=swap, rows=rows),
                     default=int, allow_nan=False, separators=(",", ":")))
    assert error < 1e-12 and swap < 1e-12


if __name__ == "__main__":
    main()
