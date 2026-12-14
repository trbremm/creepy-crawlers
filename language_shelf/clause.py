"""Run python -m language_shelf.clause from the repository root."""
import re
import sys
from fractions import Fraction
from functools import lru_cache

from volumes import engine
from volumes.genome import node, link

NAMES = ("beetle", "light", "moth")
S, F = "scalar", "flag"
ZERO, ONE = {"value": 0}, {"value": 1}


def module(inputs, nodes, **outputs):
    return dict(inputs=inputs, nodes=nodes, outputs={
        k: dict(type=S, source=v) for k, v in outputs.items()})


def use(part, **inputs):
    return dict(use=part, inputs=inputs)


def grow(cross=False):
    """Develop one role join, repeated registers, and three indexed readers."""
    orient = module(dict(first=S, last=S, passive=F), {
        "a": node("select", "@passive", "@last", "@first"),
        "b": node("select", "@passive", "@first", "@last")
    }, actor="a.out", target="b.out")
    store = module(dict(write=F, data=S), {
        "held": node("select", "@write", "@data", link("held"))
    }, value="held.out")
    read = module(dict(index=S, x=S, y=S, z=S), {
        "upper": node("nonzero", "@index"),
        "offset": node("add", "@index", {"value": -1}),
        "outer": node("nonzero", "offset.out"),
        "tail": node("select", "outer.out", "@z", "@y"),
        "pick": node("select", "upper.out", "tail.out", "@x")
    }, value="pick.out")
    n = {"roles": use("orient", first="@first", last="@last", passive="@passive")}
    for k, data in dict(actor="roles.actor", target="roles.target", guard="@guard",
                        stop="@stop", valid=ONE).items():
        n[k] = use("store", write="@write", data=data)
    actor = "target.value" if cross else "actor.value"
    for name, index, prefix in [("need", actor, "h"), ("here", "actor.value", "p"),
                                ("there", "target.value", "p")]:
        n[name] = use("read", index=index, x="@"+prefix+"0", y="@"+prefix+"1", z="@"+prefix+"2")
    n.update(
        blocked=node("mul", "guard.value", "need.value"),
        quiet=node("add", "blocked.out", "stop.value"),
        silent=node("nonzero", "quiet.out"),
        act=node("select", "silent.out", ZERO, "valid.value"),
        then=use("store", write="@write", data="act.out"),
        query=node("select", "@askTarget", "target.value", "actor.value"),
        position=node("select", "@askTarget", "there.value", "here.value"))
    # Compare both ordered IDs with last tick before replacing the slot.
    prior = link("act")
    for role in ("actor", "target"):
        n[role+"neg"] = node("half", role+".value")
        n[role+"diff"] = node("add", role+"neg.out", {"from": role+".value", "delay": 1})
        n[role+"changed"] = node("nonzero", role+"diff.out")
        n[role+"match"] = node("select", role+"changed.out", ZERO, prior)
        prior = role+"match.out"
    n["support"] = node("mul", "stop.value", prior)
    n["remember"] = use("store", write="@write", data="support.out")
    ports = dict(first=S, last=S, passive=F, guard=S, stop=S, write=F, askTarget=F,
                 h0=S, h1=S, h2=S, p0=S, p1=S, p2=S)
    clause = module(ports, n, valid="valid.value", actor="actor.value", target="target.value",
                    guard="guard.value", stopped="stop.value", suspended="blocked.out",
                    supported="remember.value", thenActive="then.value", active="act.out",
                    who="query.out", where="position.out")
    return dict(version=1, entry="clause", cases=[],
                modules=dict(orient=orient, store=store, read=read, clause=clause))


@lru_cache(None)
def build(cross=False):
    return engine.Compiler(grow(cross)).build(prune_dead=True)


def parse(text, detector=None):
    if not text:
        return dict(write=False, first=0, last=0, passive=False, guard=0, stop=0)
    line = " ".join(text.lower().removesuffix(".").split())
    match = re.fullmatch(r"the (\w+) (follows|no longer follows|is (?:no longer )?followed by) the (\w+)( unless it is hungry)?", line)
    if not match:
        raise ValueError("Outside the follow grammar")
    a, verb, b, suffix = match.groups()
    if a == b or (suffix and "no longer" in verb):
        raise ValueError("Distinct entities and one modifier required")
    if detector is None:
        flags = verb.startswith("is "), bool(suffix), "no longer" in verb
    else:
        flags = detector(line)
    passive, guard, stop = flags
    return dict(write=True, first=NAMES.index(a), last=NAMES.index(b),
                passive=bool(passive), guard=int(guard), stop=int(stop))


class Scene:
    def __init__(self, cross=False, detector=None):
        self.program = build(cross)
        self.run = engine.Runner.from_program(self.program)
        self.detector = detector

    def tick(self, text="", hunger="000", positions=(2, 7, -4), target=False):
        if not re.fullmatch("[01]{3}", hunger) or len(positions) != 3:
            raise ValueError("Supply three hunger bits and three positions")
        row = parse(text, self.detector)
        row.update(askTarget=target)
        for i in range(3):
            row[f"h{i}"] = int(hunger[i])
            row[f"p{i}"] = positions[i]
        out = self.run.step((slot, engine.value_as(row[k], t))
                            for k, (slot, t) in self.program["inputs"].items())
        return {k: int(Fraction(v)) for k, v in zip(self.program["outputs"], out)}


BASE = "The beetle follows the light"
PAUSE = BASE + " unless it is hungry."
STOP = "The beetle no longer follows the light."


if __name__ == "__main__":
    scene = Scene()
    for sentence, bits in [(BASE, "000"), (sys.argv[1] if len(sys.argv)>1 else PAUSE, "111"),
                           ("", "011"), ("", "000")]:
        out = scene.tick(sentence, bits)
        print(sentence or "...", bits, NAMES[out["actor"]], "->", NAMES[out["target"]], out)
