"""Local bank of simulated lab recipes. Run python mendel/bank.py check."""
import argparse
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "volumes/results"
BANK = HERE / "bank.json"
sys.path[:0] = [str(ROOT), str(ROOT / "volumes")]
from volumes import artifacts, genome
import moire_genome as grating

FIELDS = ("width", "repeat", "opening", "start")
DOMAINS = (range(1, 9), (4, 8, 16), range(1, 16), range(16))
CLOCKS = ("genome8", "genome10", "metamorphosis8/parent", "metamorphosis8/child")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def legal(g):
    return (len(g) == 4 and all(type(v) is int and v in d for v, d in zip(g, DOMAINS))
            and g[2] < g[1] and g[3] < g[1])


@lru_cache(None)
def light(width):
    return grating.features(width)["overlap"]


@lru_cache(None)
def decisions(g):
    require(legal(g), f"Invalid grating {g}")
    return light(g[0]) @ (2 * grating.grow(g) - 1) > 0


def replace(g, i, v):
    return g[:i] + (v,) + g[i+1:]


def distance(a, b):
    return int(np.count_nonzero(decisions(a) != decisions(b)))


def compare(a, b):
    edits = {}
    for i, field in enumerate(FIELDS):
        changes = {}
        for v in DOMAINS[i]:
            x, y = replace(a, i, v), replace(b, i, v)
            if v not in (a[i], b[i]) and legal(x) and legal(y):
                changes[str(v)] = distance(x, y)
        edits[field] = changes
    result = dict(disagree=distance(a, b), shared_edits=edits)
    if not result["disagree"] and not any(any(v.values()) for v in edits.values()):
        # A change in repeat can unlock values illegal in the original recipe.
        joint = []
        for i, j in combinations(range(4), 2):
            for u, v in product(DOMAINS[i], DOMAINS[j]):
                if u in (a[i], b[i]) or v in (a[j], b[j]):
                    continue
                x, y = [replace(replace(g, i, u), j, v) for g in (a, b)]
                if legal(x) and legal(y):
                    joint.append(dict(edit={FIELDS[i]: u, FIELDS[j]: v}, disagree=distance(x, y)))
        result["joint"] = joint
    return result


def collect_gratings(book):
    source = DATA / "moire_genome.json"
    seen = set()
    genes = {}
    for index, row in enumerate(artifacts.read(source)):
        ref = f"{source.relative_to(ROOT).as_posix()}#/{index}"
        g = tuple(row["gene"])
        seed, period, arm = (row[k] for k in ("seed", "period", "arm"))
        key = seed, period, arm
        require(legal(g) and key not in seen and period in (8, 16)
                and arm in ("free", "half", "once"), ref)
        seen.add(key)
        require((arm != "half" or g[0] == 8) and (arm != "once" or g[1] == 16), ref)
        require(row["mask"] == "".join(map(str, grating.grow(g))), ref + " mask")
        train = row["train"]
        require(len(train) == len(set(train)) and len(train) == 16
                and all(type(i) is int and 0 <= i < 256 for i in train), ref + " split")
        held = np.setdiff1d(np.arange(256), train)
        result = grating.assess(light(g[0]), g, grating.target(period), held)
        require(artifacts.encode(result) == artifacts.encode(row["held"]), ref + " held")
        name = "grid-" + "-".join(map(str, g))
        genes[name] = g
        entry = book.setdefault(name, dict(language="grating", letters=dict(zip(FIELDS, g)),
                                            positives=int(decisions(g).sum()), records=[]))
        entry["records"].append(dict(source=ref, sha256=artifacts.digest(row), seed=seed,
                                     period=period, arm=arm, held=result))
    require(seen == {(s, p, a) for s in (11, 29, 47) for p in (8, 16)
                     for a in ("free", "half", "once")}, "Incomplete grating cohort")
    return genes


def collect_clocks(book):
    builds = {}
    for folder in CLOCKS:
        path = DATA / folder
        g = artifacts.read(path / "genome.json")
        require(artifacts.digest(g) == artifacts.digest(genome.gene(f"Flash every {g['target']} ticks")),
                folder + " recipe")
        saved = artifacts.read(path / "growth.json")
        layout = saved["winner"].get("layout", "auto")
        growth, desc, circuit = genome.variant(g, layout)
        for key, value in zip(("growth", "descriptor", "circuit"), (growth, desc, circuit)):
            require(artifacts.digest(value) == artifacts.digest(artifacts.read(path / (key + ".json"))),
                    folder + " " + key)
        artifacts.verify(circuit)
        winner = growth["winner"]
        record = dict(source=(path / "genome.json").relative_to(ROOT).as_posix(),
                      layout=layout, steps=winner["steps"], flashes=winner["flashes"],
                      payload_sha256=circuit["sha256"])
        builds[folder] = record
        entry = book.setdefault(f"pulse-{g['target']}", dict(language="pulse", letters=g, records=[]))
        entry["records"].append(record)
    child = builds["metamorphosis8/child"]
    parent = builds["metamorphosis8/parent"]
    path = DATA / "metamorphosis8/child/selection.json"
    trace = artifacts.read(path)
    require((trace["ancestor"], trace["selected"], trace["before"], trace["after"]) ==
            (parent["payload_sha256"], child["layout"], parent["steps"], child["steps"]),
            "Broken build ancestry")
    child.update(parent=parent["source"], evidence=path.relative_to(ROOT).as_posix())


def build():
    book = {}
    genes = collect_gratings(book)
    collect_clocks(book)
    relations = []
    for (a, x), (b, y) in combinations(book.items(), 2):
        if x["language"] != y["language"]:
            continue
        different = [k for k, v in x["letters"].items() if y["letters"][k] != v]
        pair = dict(a=a, b=b, different=different)
        if a in genes:
            pair.update(compare(genes[a], genes[b]))
        relations.append(pair)
    return dict(recipes=book, pairs=relations)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "collect", "compare"])
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    if args.action == "compare":
        data = artifacts.read(BANK)
        for pair in data["pairs"]:
            if len(args.ids) == 2 and set(args.ids) == {pair["a"], pair["b"]}:
                print(json.dumps({k: v for k, v in pair.items() if k != "joint"}, indent=2))
                if "joint" in pair:
                    print("Splits among", len(pair["joint"]), "joint edits")
                    for row in pair["joint"]:
                        if row["disagree"]:
                            print(row["edit"], row["disagree"])
                return
        parser.error("Choose two distinct saved IDs in the same language")
    data = build()
    if args.action == "collect":
        with BANK.open("x", encoding="utf-8", newline="\n") as out:
            json.dump(data, out, indent=2, allow_nan=False)
            out.write("\n")
    old = artifacts.read(BANK)
    for name in ("recipes", "pairs"):
        require(artifacts.encode(old[name]) == artifacts.encode(data[name]),
                f"Snapshot drift in {name}. Review sources before collecting.")
    print(len(data["recipes"]), "recipes,", len(data["pairs"]), "within-language pairs verified")
    for name, recipe in data["recipes"].items():
        print(name, len(recipe["records"]), "records")
    for pair in data["pairs"]:
        if pair.get("disagree") == 0:
            print("Equal decisions", pair["a"], pair["b"], pair["shared_edits"])
            joint = pair.get("joint", [])
            splits = [r for r in joint if r["disagree"]]
            print(len(splits), "splits in", len(joint), "joint edits", splits[:1])


if __name__ == "__main__":
    main()
