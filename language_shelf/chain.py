"""Develop a path from repeated clause buds. Keep all child ports."""
from itertools import product
import json
from volumes import engine
from volumes.genome import node
from .clause import grow, use, module, parse, Scene, BASE, PAUSE, STOP, ZERO
from .school import load
from .check import sentences, BITS, active


def develop(copies=2):
    if type(copies) is not int or not 1 <= copies <= 8:
        raise ValueError("Choose one to eight clause copies")
    d = grow()
    part = d["modules"]["clause"]
    ports, nodes, outputs = {}, {}, {}
    for i in range(copies):
        label = f"c{i}"
        bindings = {}
        for k, kind in part["inputs"].items():
            name = k if k in ("h0","h1","h2","p0","p1","p2") else label+"_"+k
            ports[name] = kind
            bindings[k] = "@"+name
        nodes[label] = use("clause", **bindings)
        for k in part["outputs"]:
            outputs[label+"_"+k] = label+"."+k
        if not i:
            path = "c0.active"
            continue
        nodes[f"neg{i}"] = node("half", label+".actor")
        nodes[f"diff{i}"] = node("add", f"c{i-1}.target", f"neg{i}.out")
        nodes[f"broken{i}"] = node("nonzero", f"diff{i}.out")
        nodes[f"both{i}"] = node("mul", path, label+".active")
        nodes[f"path{i}"] = node("select", f"broken{i}.out", ZERO, f"both{i}.out")
        path = f"path{i}.out"
    d["modules"]["chain"] = module(ports, nodes, path=path, **outputs)
    d["entry"] = "chain"
    return d


def audit():
    program = engine.Compiler(develop()).build(prune_dead=True)
    detect = load()
    count = hits = 0
    witnesses = {}
    for left, right in product(sentences(), repeat=2):
        run = engine.Runner.from_program(program)
        def step(x, y, hunger):
            row = dict(h0=int(hunger[0]), h1=int(hunger[1]), h2=int(hunger[2]), p0=2,p1=7,p2=-4)
            for i, t in enumerate((x,y)):
                for k,v in dict(parse(t, detect), askTarget=bool(i)).items():
                    row[f"c{i}_{k}"] = v
            values = run.step((j, engine.value_as(row[k], kind))
                              for k,(j,kind) in program["inputs"].items())
            return dict(zip(program["outputs"], map(int, values)))
        step(left[0], "", "111")
        step("", right[0], "111")
        for h in BITS:
            r = step("", "", h)
            for i, (_, a, b, mode, _) in enumerate((left, right)):
                assert [r[f"c{i}_{k}"] for k in ("actor","target","who","active","thenActive")] == [
                    a,b,(a,b)[i],active(mode,h,a),active(mode,"111",a)]
            ok = left[2]==right[1] and active(left[3], h, left[1]) and active(right[3], h, right[1])
            assert r["path"] == ok
            if left[1]==0 and right[2]==2 and h=="000" and r["c0_active"] and r["c1_active"]:
                witnesses.setdefault(int(ok), [left[0], right[0]])
            count += 1
            hits += int(ok)
    assert len(witnesses)==2
    s = Scene(detector=detect)
    history = [s.tick(BASE), s.tick(PAUSE, "100"), s.tick(STOP)]
    assert history[0]["active"] and not history[-1]["supported"]
    return dict(steps=len(program["steps"]), cases=count, paths=hits,
                same_endpoints=witnesses, support_limit=history)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
