"""Future questions over the actual two-bud compiler schedule."""
from collections import deque
from itertools import product
from volumes import engine, memory_classes as mc
from .episodes import build, inputs
from .clause import BASE

MOTH = "The beetle follows the moth."


def classes():
    program = build(2)
    names = list(program["inputs"])
    start, step, _ = mc.transition(program, names)

    def advance(state, *event):
        row = inputs(*event)
        after, values = step(state, tuple(engine.value_as(row[k], program["inputs"][k][1])
                                          for k in names))
        return after, dict(zip(program["outputs"], map(int, values)))

    # Both lanes allocated, first experienced, second born in hunger.
    first, _ = advance(start, "new", 0, BASE)
    root, _ = advance(first, "new", 1, BASE, "100")
    report = {}
    for edits in [False, True]:
        alphabet = [("", 0, "", h) for h in ("000", "100")]
        if edits:
            alphabet += [(op, i, "", h) for op,i,h in
                         product(("stop","resume","mark"),range(2),("000","100"))]
        edges, queue = {}, deque([root])
        while queue:
            s = queue.popleft()
            if s in edges:
                continue
            edges[s] = {}
            for row in alphabet:
                dest, r = advance(s, *row)
                pair = lambda k: tuple(r[f"b{i}_{k}"] for i in range(2))
                obs = (sum(pair("active")), pair("ever"), pair("marked"), r["focus"], pair("open"))
                edges[s][row] = (obs, dest)
                queue.append(dest)
        counts = dict(reachable=len(edges))
        for label, cols in dict(activity=[0], past=[1], progress=[2], full=range(5)).items():
            graph = {s:{row:(tuple(obs[j] for j in cols), dest)
                        for row,(obs,dest) in moves.items()} for s,moves in edges.items()}
            counts[label] = len(set(mc.refine(graph).values()))
            if edits and label=="activity":
                # Both open and experienced, only the connection differs.
                blank = {s:{row:v for row,v in moves.items() if not row[0]}
                         for s,moves in graph.items()}
                counts["weather_same_states"] = len(set(mc.refine(blank).values()))
                # Factor the entire transition graph through one routing edge.
                def edge(s):
                    obs = edges[s][alphabet[0]][0]
                    return obs[3] if obs[0] else None
                checked = 0
                for s, moves in graph.items():
                    for (op,i,_,h),(answer,dest) in moves.items():
                        wire = edge(s)
                        if op == "resume":
                            wire = i
                        if op == "stop" and wire == i:
                            wire = None
                        assert edge(dest) == wire
                        assert answer == (int(wire is not None and h=="000"),)
                        checked += 1
                counts["wire_checks"] = checked
                a = edges[root][alphabet[0]][1]
                b = edges[a][("resume",0,"","000")][1]
                witness = mc.distinguish(graph, a, b)
                assert witness and witness[0][0]=="stop"
                counts["witness"] = witness
        report["edits" if edits else "weather"] = counts
    return report


if __name__ == "__main__":
    print(classes())
