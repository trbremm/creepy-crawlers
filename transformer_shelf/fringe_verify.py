"""Independent direct-angle check of saved genomes. No model or compiler needed."""
from itertools import combinations
from math import cos, sin, tau
from pathlib import Path
import json


def verify():
    results = json.loads((Path(__file__).with_name("fringe141")/"growth.json").read_text())
    for n in range(10,14):
        pairs = list(combinations(range(n),2))
        def signal(k,p):
            return tuple(round(round(sum(fn(tau*k*(i+.5)/n) for i in p),10))
                         for fn in (cos,sin))
        signals = {k:[signal(k,p) for p in pairs] for k in range(1,9)}
        def words(genes):
            return [tuple(signals[k][i] for k in genes) for i in range(len(pairs))]
        shortest = next(g for width in range(1,9) for g in combinations(signals,width)
                        if len(set(words(g))) == len(pairs))
        print(n, "minimum",shortest)
        for team in results.values():
            for price in (.5,2.5):
                run = team["laps"][f"{n}-{price}"]
                genes = []
                for row in run["history"]:
                    names = words(genes)
                    clashes = sum(a==b for a,b in combinations(names,2))
                    decoded = [pairs[names.index(x)] for x in names]
                    errors = sum(len(set(p)^set(q)) for p,q in zip(pairs,decoded))
                    assert (clashes,errors) == (row["conflicts"],row["errors"])
                    if row["witness"]:
                        a,b,[q] = row["witness"]
                        assert names[pairs.index(tuple(a))] == names[pairs.index(tuple(b))]
                        assert (q in a) != (q in b)
                    if row["add"]:
                        genes.append(row["add"])
                assert genes == run["genome"]["beats"]
                assert row["add"] == 0
                assert errors == (8 if n==10 and price==2.5 else 0)


if __name__ == "__main__":
    verify()
