"""Run from root after python -B -m pandora verify einstein/forecast."""
import json
from pathlib import Path

from pandora.curved_time import SEEDS, WAITS, dna, tissue, world
from pandora.curved_trace import SAMPLES, probe, samples

ROOT = Path(__file__).parent


def late(row):
    # All three folds only. No start-side target in the primary exam.
    counts = dict(zip(WAITS, row["correct"], strict=True))
    return sum(sum(counts[t]) for t in (9, 12))


def matched(seed):
    board = dna.grow(dna.write(seed))
    tissue.develop(board, True)
    idx, w, level, inlet = circuit = tissue.circuit(board, tissue.pressure(board))
    school, y = samples(board, circuit, world(44370, 32, len(level)))
    pos = SAMPLES.index((3, 3))
    head = tissue.fit(school[pos], 2.*y - 1)
    exam = world(93157, 16, len(level))
    forward, lateral = tissue.lesions(circuit)
    rows = {}
    for label, weights in (("intact", w), ("forward", forward), ("lateral", lateral)):
        data, targets = samples(board, (idx, weights, level, inlet), exam)
        rows[label] = (tissue.predict(data[pos], head) == targets).sum(0).tolist()
    return rows


def main():
    saved = json.loads((ROOT / "trace.json").read_bytes())
    assert saved["samples"] == [list(pair) for pair in SAMPLES]
    for arm in ("ungrown", "flat", "adaptive"):
        for seed, ref in zip(SEEDS, saved["rows"][arm], strict=True):
            result = probe(seed, arm)
            assert result == ref, (seed, arm)
            print(arm, seed, "intact, block2, block3", *(result[k][3] for k in ("None", "2", "3")))
            if arm == "adaptive":
                controls = matched(seed)
                assert controls["intact"] == result["None"][3]
                print("matched", seed, controls)
                print("arrival sides", [x[0] for x in result["None"][:4]])
    for seed in SEEDS:
        data = json.loads((ROOT / f"{seed}.json").read_bytes())
        for growth, graph in data["comparison"].items():
            arms = graph["arms"]
            print("late /1536", seed, growth, {a: late(r) for a, r in arms.items()})
            for a in ("flat", "adaptive"):
                print(a, {k: late(arms[a][k]) for k in ("forward", "lateral", "block")})


if __name__ == "__main__":
    main()
