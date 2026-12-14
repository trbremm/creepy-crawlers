"""Ask a known-library question chooser to recognize a missing reader."""
from collections import defaultdict
from fractions import Fraction
from itertools import permutations, product
import json

from cambrian.inquiry import diagnose
from .adapt import read
from .grow import cases


def panel(labels, strategy="adaptive"):
    inputs = list(cases(labels))
    readers = defaultdict(list)
    for world in ("smol", "qwen"):
        groups = defaultdict(list)
        for r in read("frozen", world) + read("test", world):
            if len(r["case"]) == 4 and r["case"][0] in (labels, labels[::-1]):
                groups[r["name"]].append(r)
        for name, rows in groups.items():
            assert [tuple(r["case"]) for r in rows] == inputs
            readers[tuple(r["action"] for r in rows)].append(world + "/" + name)

    def twin(order, goal, a, b):
        return {"order": (order[::-1], goal, a, b),
                "goal": (order, next(c for c in labels if c != goal), a, b)}

    order = {"adaptive": None, "forward": inputs, "backward": inputs[::-1]}[strategy]
    records = []
    complete = {names[0]: vector for vector, names in readers.items()}
    full = {x: {k: v[i] for k, v in complete.items()} for i, x in enumerate(inputs)}
    known = 0
    for name, vector in complete.items():
        trace = diagnose(complete, full, dict(zip(inputs, vector)).__getitem__, order)
        assert trace[-1][-1] == (name,)
        known += len(trace)
    for missing, aliases in readers.items():
        library = {names[0]: vector for vector, names in readers.items() if vector != missing}
        tests = {x: {k: v[i] for k, v in library.items()} for i, x in enumerate(inputs)}
        actual = dict(zip(inputs, missing))
        trace = diagnose(library, tests, actual.__getitem__, order)
        live = trace[-1][2]
        asked = [x for x, _, _ in trace]
        row = dict(omitted=aliases, asked=asked, chosen=live[0] if live else None)
        records.append(row)
        if live:
            assert len(live) == 1
            unused = set(inputs) - set(asked)
            wrong = {x for x in inputs if tests[x][live[0]] != actual[x]}
            assert wrong and wrong <= unused
            row["random"] = str(Fraction(len(wrong), len(unused)))
            checks = set()
            for key in ("order", "goal"):
                check = next((twin(*x)[key] for x in reversed(asked) if twin(*x)[key] in unused), None)
                if check is not None:
                    checks.add(check)
                row[key] = None if check is None else check in wrong

            n, good = len(unused), len(unused - wrong)
            if len(checks) == 2:
                row["random_two"] = str(1 - Fraction(good*(good-1), n*(n-1)))
    fooled = [r for r in records if r["chosen"]]
    both = [r for r in fooled if "random_two" in r]
    return dict(known_queries=known, paired=len(both),
                either=sum(r["goal"] or r["order"] for r in both),
                random_two=float(sum(Fraction(r["random_two"]) for r in both)),
                distinct=len(records), silent=len(fooled),
                queries=sum(len(r["asked"]) for r in records),
                random=float(sum(Fraction(r["random"]) for r in fooled)),
                hits={k: sum(r[k] is True for r in fooled) for k in ("order", "goal")},
                unavailable={k: sum(r[k] is None for r in fooled) for k in ("order", "goal")},
                records=records)


def triggers():
    words = list(map("".join, permutations("ABCD")))
    # ABCD is the first question. ABC is the only trigger that can say yes.
    missed = [w[:3] for w in words if not "ABCD".startswith(w[:3])]
    def catches(pool):
        return str(Fraction(sum(w.startswith(t) for w in pool for t in missed), len(pool)))
    return dict(negative_first=len(missed), permuted=catches(words[1:]),
                random=catches(["".join(w) for w in product("ABCD", repeat=4) if "".join(w) != "ABCD"]))


def experiment():
    return {**{labels + "_" + strategy: panel(labels, strategy)
               for labels in ("AB", "XY") for strategy in ("adaptive", "forward", "backward")},
            "triggers": triggers()}


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
