"""Practice a write gate separately from the motor school."""
import json
from pathlib import Path
from .reread import SEEDS, dna, split, worker, test


def calibrate(pupil, reverse=False):
    gene = pupil["gene"]
    lessons = [dict(stream=r["observations"], label=[v ^ int(reverse)
                    for a in r["answers"] for v in a])
               for r in split(gene["seed"])[0][:24]]
    return worker(dict(board=dna.grow(gene), links=pupil["links"], lessons=lessons))


def run(folder):
    report = {}
    for seed in SEEDS:
        state = json.loads((folder/f"{seed}-nine.json").read_bytes())
        forward, reverse = calibrate(state), calibrate(state, True)
        state["protect"] = forward["protect"]
        with (folder/f"{seed}-learned.json").open("x") as f:
            json.dump(state, f, separators=(",",":"))
        scores = test(state, split(seed)[1])
        report[seed] = dict(forward=forward, reverse=reverse, scores=scores)
        print(seed, forward, reverse, scores["protected"]["complete"], flush=True)
    with (folder/"gate.json").open("x") as f:
        json.dump(report, f, indent=2)


if __name__ == "__main__":
    import sys
    run(Path(sys.argv[1]))
