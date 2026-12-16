"""Independent finite checks and a compiler continuation test."""
from itertools import permutations, product
import json
from volumes.memory_classes import explore, refine
from .clause import NAMES, Scene, build, parse, BASE, PAUSE, STOP

BITS = ["".join(b) for b in product("01", repeat=3)]


def sentences():
    for a, b in permutations(range(3), 2):
        for passive, mode in product((False, True), ("plain", "guard", "stop")):
            x, y = (b, a) if passive else (a, b)
            verb = ("no longer " if mode == "stop" else "") + ("followed by" if passive else "follows")
            text = f"The {NAMES[x]} " + ("is " if passive else "") + verb + f" the {NAMES[y]}"
            yield text + (" unless it is hungry" if mode == "guard" else "") + ".", a, b, mode, passive


def active(mode, bits, a):
    return int(mode == "plain" or (mode == "guard" and bits[a] == "0"))


def audit():
    count = errors = 0
    for text, a, b, mode, _ in sentences():
        for initial in BITS:
            s = Scene()
            s.tick(text, initial)
            bad = Scene(True)
            bad.tick(text, initial)
            for bits, target in product(BITS, (False, True)):
                positions = tuple(i+10*int(bit) for i, bit in enumerate(bits))
                r = s.tick("", bits, positions, target)
                q = b if target else a
                assert r == dict(valid=1, actor=a, target=b, guard=int(mode=="guard"),
                    stopped=int(mode=="stop"), suspended=int(mode=="guard" and bits[a]=="1"),
                    supported=0, thenActive=active(mode, initial, a), active=active(mode, bits, a),
                    who=q, where=positions[q]), (text, r)
                errors += bad.tick("", bits, positions, target)["active"] != r["active"]
                count += 1
    for before, after in product(sentences(), repeat=2):
        s = Scene()
        s.tick(before[0])
        s.tick()
        s.tick(after[0])
        r = s.tick()
        assert r["supported"] == (before[3]!="stop" and after[3]=="stop" and before[1:3]==after[1:3])
        assert (r["actor"], r["target"]) == after[1:3]
    assert not Scene().tick()["valid"]
    # Change one position at a time, independently of hunger.
    s = Scene()
    s.tick(PAUSE)
    for i, ask in product(range(3), (False, True)):
        assert s.tick(positions=tuple(int(i==j) for j in range(3)), target=ask)["where"] == (i==ask)
    return dict(late=count, crossed_errors=errors, replacements=36**2, position_edits=6)


def classes(varied=False):
    p = build()
    names = tuple(p["inputs"])
    def row(text="", bits="111", ask=False):
        data = dict(parse(text), askTarget=ask, h0=int(bits[0]), h1=int(bits[1]),
                    h2=int(bits[2]), p0=2, p1=7, p2=-4)
        return tuple(data[k] for k in names)
    alphabet = [row(t, h) for t, *_ in sentences() for h in (BITS if varied else ["111"])] + [row("", b, a) for b in BITS for a in (True, False)]
    _, edges, _ = explore({"slot": p}, names, alphabet)
    def project(*keys):
        ids = [list(p["outputs"]).index(k) for k in keys]
        view = {s: {x: (tuple(y[i] for i in ids), dest) for x, (y, dest) in moves.items()}
                for s, moves in edges.items()}
        return len(set(refine(view).values()))
    return dict(states=len(edges), alphabet=len(alphabet), action=project("active"),
                roles=project("valid","who"), full=project(*p["outputs"]))


def collision():
    rows = []
    for text in [PAUSE, STOP, "The light follows the beetle unless it is hungry.",
                 "The beetle follows the moth unless it is hungry."]:
        s = Scene()
        s.tick(BASE)
        rows.append([text, s.tick(text, "111"), s.tick("", "011", target=True)])
    return rows


if __name__ == "__main__":
    print(json.dumps(dict(steps=len(build()["steps"]), checks=audit(), classes=classes(),
                          varied=classes(True), trace=collision()), indent=2))

