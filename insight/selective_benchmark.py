"""Bounded comparison with #803, independent of the recipe builder."""
import json
from pandora.meaning import SEEDS, LAB, assess, schedule
from pandora.meaning_rank import bound


def benchmark():
    hits = total = joint = trials = fixed = cut = 0
    for seed in SEEDS:
        jobs = [j for j in schedule(seed) if j[0] == "balanced"]
        for reverse, arm in enumerate(("ordinary", "reverse")):
            state = json.loads((LAB/f"{seed}-{arm}.json").read_bytes())
            r = assess(state, bool(reverse), jobs)["balanced"]
            hits += r["hits"]
            total += r["queries"]
            joint += r["joint"]
            trials += r["trials"]
            cut += r["cut_hits"]
            fixed += sum(x["best"] for x in bound(seed, bool(reverse)))
    print(dict(hits=hits, total=total, joint=joint, trials=trials, cut=cut, fixed=fixed))
    if (hits,total,joint,trials,cut,fixed) != (1152,1152,576,576,0,662):
        raise ValueError("Mismatch with #803")


if __name__ == "__main__":
    benchmark()
