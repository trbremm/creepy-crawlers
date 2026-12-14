"""Two delayed registers and a bounded socket. Only the trusted builder emits code."""
from dataclasses import dataclass, replace
from itertools import product
from volumes import engine
from volumes.genome import link, node

READERS = ("left", "right", "indexed", "opposite")
DIALECTS = tuple(product((False, True), repeat=2))


@dataclass(frozen=True)
class Gene:
    retention: bool = True
    reader: str = "left"
    request_flip: bool = False
    reply_flip: bool = False
    assist: str = "asked"

    def __post_init__(self):
        if (any(type(x) is not bool for x in (self.retention, self.request_flip, self.reply_flip))
                or self.reader not in READERS or self.assist not in ("always", "asked", "never")):
            raise ValueError("outside the two-register shelf")


def grow(g):
    inputs = dict(write="flag", a="scalar", b="scalar", query="flag", ask="flag")
    nodes = {}
    zero, one = {"value": 0}, {"value": 1}
    for k in "ab":
        nodes[k] = node("select", "@write", "@"+k, link(k) if g.retention else zero)
    nodes["index"] = node("select", "@query", *([zero, one] if g.request_flip else [one, zero]))
    nodes["head"] = node("nonzero", "index.out")
    choices = {"indexed": "ba", "opposite": "ab", "left": "aa", "right": "bb"}
    nodes["read"] = node("select", "head.out", *(k+".out" for k in choices[g.reader]))
    nodes["bit"] = node("nonzero", "read.out")
    nodes["reply"] = node("select", "bit.out", *([zero, one] if g.reply_flip else [one, zero]))
    gate = "@ask" if g.assist == "asked" else {"value": g.assist == "always"}
    nodes["send"] = node("select", gate, one, zero)
    outputs = {k: dict(type="scalar", source=k+".out") for k in ("a","b","index","read","reply","send")}
    module = dict(inputs=inputs, nodes=nodes, outputs=outputs)
    return engine.Compiler(dict(version=1, entry="pair", modules={"pair": module}, cases=[])).build()


def bits(*values):
    if any(type(x) is not int or x not in (0, 1) for x in values):
        raise ValueError("binary values required")


def run(program, pair, query, gap=1, ask=1):
    a, b = pair
    bits(a, b, query, ask)
    if type(gap) is not int or not 0 <= gap <= 32:
        raise ValueError("gap outside 0..32")
    runner = engine.Runner.from_program(program)
    for t in range(gap+2):
        last = t == gap+1
        values = dict(write=t == 0, a=a if not t else 0, b=b if not t else 0,
                      query=last and bool(query), ask=last and bool(ask))
        out = runner.step([(slot, values[k]) for k,(slot,_) in program["inputs"].items()])
    return dict(zip(program["outputs"], map(int, out), strict=True))


@dataclass(frozen=True)
class Host:
    reverse: bool
    invert: bool

    def request(self, target):
        return target ^ self.reverse

    def decide(self, response, private, local=None):
        value = (0 if local is None else local) if response is None else response ^ self.invert
        return private ^ value

    def show(self, pair, address):
        # A separate, canonical immediate demonstration port.
        return pair[address]

    def accepts(self, pair, raw, reply):
        return self.decide(reply, 0) == self.show(pair, raw ^ self.reverse)


HOSTS = dict(A=Host(False,False), B=Host(True,False), C=Host(False,True), D=Host(True,True))


def teach(host):
    demos = [((0,1), q, host.show((0,1),q)) for q in (0,1)]
    scores = {}
    for name in READERS:
        program = grow(Gene(reader=name))
        scores[name] = sum(run(program,p,q)["read"] == y for p,q,y in demos)
    winners = [k for k,v in scores.items() if v == len(demos)]
    if len(winners) != 1:
        raise ValueError("ambiguous demonstration")
    return Gene(reader=winners[0]), dict(demos=demos, scores=scores)


def calibrate(host, organ):
    candidates = [replace(organ,request_flip=x,reply_flip=y) for x,y in DIALECTS]
    profile = []
    for pair in [(0,1),(0,0)]:
        # Send just one trial response (zero). A yes/no identifies the required bit.
        ok = host.accepts(pair,0,0)
        candidates = [g for g in candidates if (run(grow(g),pair,0)["reply"] == 0) == ok]
        profile.append(dict(pair=pair, raw=0, trial=0, accepted=ok,
                            surviving=[[g.request_flip,g.reply_flip] for g in candidates]))
    if len(candidates) != 1:
        raise ValueError("no unique socket")
    return candidates[0], profile


def exchange(host, program, pair, target, private, gap=1, local=None):
    bits(target,private)
    if local is not None:
        bits(local)
    raw = host.request(target)
    state = run(program,pair,raw,gap,int(local is None)) if program else None
    wire = state["reply"] if state and state["send"] else None
    return dict(raw=raw, state=state, wire=wire, decision=host.decide(wire,private,local),
                steps=(gap+2)*len(program["steps"]) if program else 0)
