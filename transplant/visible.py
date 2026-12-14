"""Exploratory composition. python -m transplant.visible"""
import json
from pathlib import Path

from basis.language import search, rows, compile_bit, run
from .adapt import read
from .grow import reference


def predict(program, case, mode):
    _, goal, a, b = case
    tags = dict(named=(2,3), crossed=(3,2), blind=(2,2), repaired=(2,2))[mode]
    x,y = [tag if value == "?" else int(value) for tag,value in zip(tags, (a,b))]
    samples = [(int(goal == "X"), x>>i & 1, y>>i & 1) for i in (0,1)]
    low, high = run(program, samples)
    if mode == "repaired" and high:
        return goal
    return "01XY"[2*high + low]


def experiment(world):
    items = [r for r in read("test", world) if r["name"] == "string-tag"]
    assert len(items) == 36
    visible = {(int(g == "X"), int(a), int(b)): r["action"]
               for r in items for order,g,a,b in [r["case"]]
               if order == "XY" and "?" not in (a,b)}
    bits = "".join(visible[x] for x in rows(3))
    if not set(bits) <= set("01"):
        return dict(actions=bits, abstain=True)
    mask = int(bits[::-1], 2)
    shelf = json.loads((Path(__file__).parents[1]/"basis/extended.json").read_text())
    report = dict(actions=bits)
    for name, gates in (("digit", {"digit": shelf["digit"]}), ("extended", shelf)):
        found, tries = search(gates, "gab", 3, [mask])
        cost, tree, first = found[mask]
        program = compile_bit(tree, "gab", gates)
        assert "".join(map(str, run(program, rows(3)))) == bits

        tests = {}
        for mode in ("named", "crossed", "blind", "repaired"):
            answers = [predict(program, r["case"], mode) for r in items]
            score = {}
            for r, answer in zip(items, answers):
                order, g, a, b = r["case"]
                group = "covered" if "?" in (a,b) else order
                counts = score.setdefault(group, [0,0,0])
                counts[0] += 1
                counts[1] += answer == reference(g,a,b,"XY")
                counts[2] += answer == r["action"]
            tests[mode] = score
        report[name] = dict(tree=tree, cost=cost, first=first, tries=tries,
                            steps=len(program["steps"]), tests=tests)
    return report


def rescue():
    shelf = json.loads((Path(__file__).parents[1]/"basis/extended.json").read_text())
    target = int(experiment("qwen")["actions"][::-1], 2)
    observed = int(experiment("smol")["actions"][::-1], 2)
    assert (target ^ observed).bit_count() == 1
    for gates in ({"digit": shelf["digit"]}, shelf):
        found, tries = search(gates, "gab", 1)

        def nearest(label):
            distances = {m: (m ^ label).bit_count() for m in found}
            best = min(distances.values())
            return sorted(m for m in found if distances[m] == best)

        print("trees tried", tries, "distinct", len(found), "nearest", nearest(observed),
              "ties per flipped bit", [len(nearest(target ^ (1 << i))) for i in range(8)])
    programs = {m: compile_bit(found[m][1], "gab", shelf) for m in nearest(observed)}
    for r in read("test", "smol"):
        if r["name"] != "string-tag":
            continue
        case = r["case"]
        options = {m: predict(p, case, "named") for m, p in programs.items()}
        expected = reference(*case[1:], "XY")
        assert options[target] == expected
        if list(options.values()).count(expected) == 1:
            print("separating", case, options, "Smol", r["action"])


if __name__ == "__main__":
    for world in ("qwen","smol"):
        print(world, experiment(world))
    rescue()
