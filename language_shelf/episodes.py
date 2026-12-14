"""A three-bud discourse. Caller supplies allocation and explicit re-entry addresses."""
from functools import lru_cache
from volumes import engine
from volumes.genome import node, link
from .clause import grow, module, use, parse, S, F, ZERO, ONE
from .school import load

OPS = ("new", "resume", "stop", "forget", "mark")


def develop(size=3):
    if size not in (2, 3):
        raise ValueError(size)
    d = grow()
    ports = dict(queryActor=S, queryTarget=S, first=S, last=S, passive=F, address=S, h0=S, h1=S, h2=S)
    ports.update(dict.fromkeys(OPS, F))
    n = dict(roles=use("orient", first="@first", last="@last", passive="@passive"),
             enter=node("select", "@new", ONE, ZERO),
             switch=node("select", "@resume", ONE, "enter.out"),
             change=node("nonzero", "switch.out"),
             focus=use("store", write="change.out", data="@address"))
    outputs = dict(focus="focus.value")
    for i in range(size):
        p = f"b{i}_"

        def add(k, op, *args):
            n[p+k] = node(op, *args)
            return p+k+".out"

        def equal(k, value):
            diff = add(k+"diff", "add", value, {"value": -i})
            other = add(k+"other", "nonzero", diff)
            return add(k, "select", other, ZERO, ONE)

        here = equal("here", "@address")
        focused = equal("focused", "focus.value")
        for op in OPS:
            pulse = add(op+"pulse", "select", "@"+op, here, ZERO)
            add(op, "nonzero", pulse)
        for k in ("actor", "target"):
            n[p+k] = use("store", write=p+"new.out", data="roles."+k)
        n[p+"need"] = use("read", index=p+"actor.value", x="@h0", y="@h1", z="@h2")
        hungry = add("hungry", "nonzero", p+"need.value")
        # Forget destroys logical access. Clear history even if the lane is reused.
        for k, pulse in (("valid", "new"), ("open", "new"), ("marked", "mark")):
            value = add(k+"set", "select", p+pulse+".out", ONE, link(p+k))
            if k == "open":
                value = add("reopen", "select", p+"resume.out", ONE, value)
                value = add("close", "select", p+"stop.out", ZERO, value)
            if k == "marked":
                value = add("reset", "select", p+"new.out", ZERO, value)
            add(k, "select", p+"forget.out", ZERO, value)
        ready = add("ready", "mul", focused, p+"open.out")
        active = add("active", "select", hungry, ZERO, ready)
        prior = add("prior", "select", p+"new.out", ZERO, link(p+"ever"))
        experienced = add("experienced", "select", p+"forget.out", ZERO, prior)
        running = add("running", "nonzero", active)
        add("ever", "select", running, ONE, experienced)
        add("support", "mul", experienced, here)
        for k in ("valid", "open", "active", "ever", "marked", "support"):
            outputs[p+k] = p+k+".out"
        for k in ("actor", "target"):
            outputs[p+k] = add(k+"visible", "mul", p+"valid.out", p+k+".value")
        # Recover an experienced occurrence by its ordered roles on a late query.
        match = p+"ever.out"
        for k in ("actor", "target"):
            neg = add(k+"neg", "half", "@query"+k.title())
            diff = add(k+"diff", "add", outputs[p+k], neg)
            miss = add(k+"miss", "nonzero", diff)
            match = add(k+"match", "select", miss, ZERO, match)
        hits = add("hits", "add", hits if i else ZERO, match)
        flag = add("found", "nonzero", match)
        index = add("index", "select", flag, {"value":i}, index if i else ZERO)
    n.update(offset=node("add", hits, {"value":-1}),
             ambiguous=node("nonzero", "offset.out"),
             answer=node("select","ambiguous.out",{"value":-1},index))
    outputs.update(matches=hits, answer="answer.out")
    # Composite of two experienced pursuits sharing a follower.
    neg = node("half", outputs["b0_actor"])
    n.update(neg=neg, diff=node("add", "neg.out", outputs["b1_actor"]),
             different=node("nonzero", "diff.out"),
             both=node("mul", outputs["b0_ever"], outputs["b1_ever"]),
             shared=node("select", "different.out", ZERO, "both.out"))
    outputs["shared"] = "shared.out"
    d["modules"]["episodes"] = module(ports, n, **outputs)
    d["entry"] = "episodes"
    return d


@lru_cache(None)
def build(size=3):
    return engine.Compiler(develop(size)).build(prune_dead=True)


def inputs(op="", address=0, text="", hunger="000", query=(0,1)):
    if op not in ("", *OPS) or len(hunger) != 3 or set(hunger)-set("01"):
        raise ValueError((op, hunger))
    r = parse(text, detector()) if text else parse("")
    if bool(text) != (op == "new") or r["stop"] or r["guard"]:
        raise ValueError("Allocate with a plain active or passive clause")
    if len(query)!=2 or any(type(i)!=int or i not in range(3) for i in query) or query[0]==query[1]:
        raise ValueError(query)
    return dict(queryActor=query[0], queryTarget=query[1], first=r["first"], last=r["last"], passive=r["passive"], address=address,
                **{f"h{i}": int(h) for i,h in enumerate(hunger)},
                **{k: op == k for k in OPS})


detector = lru_cache(None)(load)


class Hive:
    def __init__(self, size=3, program=None):
        self.size = size
        self.program = program or build(size)
        self.run = engine.Runner.from_program(self.program)
        self.out = {}

    def tick(self, op="", address=0, text="", hunger="000", query=(0,1)):
        if type(address) != int or not 0 <= address < self.size:
            raise ValueError(address)
        valid = self.out.get(f"b{address}_valid", 0)
        if op and valid == (op == "new"):
            raise ValueError("Allocate an empty lane or edit an occupied lane")
        row = inputs(op, address, text, hunger, query)
        result = self.run.step((j, engine.value_as(row[k], t))
                               for k,(j,t) in self.program["inputs"].items())
        self.out = dict(zip(self.program["outputs"], map(int, result)))
        return self.out
