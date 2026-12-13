"""Compile only the conserved taste port. Steering is outside its contract."""
from pathlib import Path
from . import artifacts as api, morph
from .genome import node
from .memory_classes import explore


def taste(adult):
    # Juvenile stores signed flavor. Adult stores a flag-like 0/1 rejection of +.
    initial, other = (0, 1) if adult else (1, -1)
    old = {"from": "store.out", "delay": 1, "initial": initial}
    nodes = dict(sample=node("select", "@positive", {"value": initial}, {"value": other}),
                 store=node("select", "@write", "sample.out", old))
    if adult:
        nodes["minus"] = node("nonzero", "store.out")
        nodes["taste"] = node("select", "minus.out", {"value": -1}, {"value": 1})
    module = dict(inputs={"write": "flag", "positive": "flag"}, nodes=nodes,
                  outputs={"taste": {"type": "scalar", "source": "taste.out" if adult else "store.out"}})
    case = dict(name="overwrite", ticks=5, inputs={
        "write": {"default": False, "at": {"1": True, "3": True}},
        "positive": {"default": False, "at": {"3": True}}},
        checks=[dict(tick=t, port="taste", equals=v) for t, v in enumerate([1,-1,-1,1,1])])
    return api.build(dict(version=1, entry="nose", modules={"nose": module}, cases=[case]))


def compile_memory():
    plan = morph.compile_plan(taste(False), taste(True))
    print(api.verify(plan))
    p = plan["payload"]
    programs = {i: a["payload"]["cases"][0]["program"] for i, a in enumerate(p["sources"])}
    roots, edges, _ = explore(programs, ("write","positive"),
                              [(r["write"],r["positive"]) for r in p["alphabet"]])
    # Emit the reachable transitions and the verified transplant for the JS host.
    def value(key):
        return int(key[1][0][0])
    def transplant(key):
        label = p["tables"][0]["index"][morph.key(key[1])]
        return int(p["tables"][1]["images"][label]["queues"][0][0])
    return dict(plan=plan["sha256"], start=[value(roots[i]) for i in range(2)],
                transfer={str(value(k)):transplant(k) for k in edges if k[0]==0},
                steps=[{str(value(k)):[[value(v),int(out[0])] for out,v in moves.values()]
                        for k,moves in edges.items() if k[0]==i} for i in range(2)])


if __name__ == "__main__":
    path = Path(__file__).with_name("results")/"development_memory.json"
    memory = compile_memory()
    if path.exists():
        if api.read(path) != memory:
            raise ValueError("Saved memory differs from the compiler output")
    else:
        api.write(path,memory)
