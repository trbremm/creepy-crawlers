"""Run python -m escher.contour_808 DIR after escher_mosaic DIR."""
from collections import defaultdict
import json
from pathlib import Path
import random
import sys

from pandora.escher_mosaic import SEEDS, escher, worker


def replay(root):
    def read(name):
        return json.loads((root / (name + ".json")).read_text())

    cases = read("cases")
    order = list(range(len(cases)))
    random.Random(808).shuffle(order)
    frames = [cases[i]["pixels"] for i in order]
    rows = {}
    for seed in SEEDS:
        m = read(f"{seed}-memory")
        b = read(f"{seed}-bend")
        board = escher.grow(m["gene"])
        modes = ["raw", "live", "rule", "birth", "cut"]
        jobs = [dict(mode=k, frames=frames, reader=m["reader"],
                     ink=m["birth" if k == "birth" else "ink"]) for k in modes]
        result = dict(zip(modes, worker(board, jobs), strict=True))
        result["bend"], = worker(escher.grow(b["gene"]), [
            dict(mode="bend", frames=frames, reader=m["reader"],
                 ink=b["ink"], eyeBoard=board)])
        rows[seed] = result

    # Decode registration only after all worker calls.
    inverse = {i: j for j, i in enumerate(order)}
    for seed, result in rows.items():
        registered = {k: [v[inverse[i]] for i in range(len(order))]
                      for k, v in result.items()}
        assert registered == read(f"{seed}-results")
        assert registered == json.loads(Path(f"escher/mosaic/{seed}-results.json").read_text())
        assert registered["raw"] == registered["cut"]
        rows[seed] = registered

    groups = defaultdict(list)
    sheets = defaultdict(lambda: defaultdict(list))
    for i, c in enumerate(cases):
        if not c["bend_overlap"]:
            groups[c["detail"]].append(i)
            sheets[tuple(c["frame"])][c["detail"]].append(i)
    for sheet in sheets.values():
        for k in ("straight", "corner"):
            sheet[k].sort(key=lambda i: cases[i]["gap"])
        for s, b in zip(sheet["straight"], sheet["corner"]):
            groups["paired-straight"].append(s)
            groups["paired-corner"].append(b)

    print("group mode n exact raw_correct gains harms harms_after_exact")
    for group, ids in sorted(groups.items()):
        for mode in ["live", "rule", "birth", "bend"]:
            outcomes = []
            for seed, result in rows.items():
                for i in ids:
                    c = cases[i]
                    exact = result[mode][i]["paper"] == c["frame"]
                    before = result["raw"][i]["guess"] == c["label"]
                    after = result[mode][i]["guess"] == c["label"]
                    outcomes.append((exact, before, after and not before,
                                     before and not after, exact and before and not after))
                    if mode == "bend" and before and not after:
                        print("harm", group, seed, i, "exact", exact)
            print(group, mode, len(outcomes), *map(sum, zip(*outcomes)))


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
