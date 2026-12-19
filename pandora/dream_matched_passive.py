"""Match passive observation time to eight probes after dream_arrivals."""
import json
from pathlib import Path
import random
import sys

from .causal_dream import ROOT, SEEDS, mendel, offline, totals
from .check_causal_dream import read
from .dream_arrivals import varied


def compare(out, seed):
    data = read(out, "lag-worlds")
    worlds, qs = data["worlds"], data["questions"]
    assert worlds == list(varied()) and len(worlds) == 64
    assert all({w["lags"][i] for i, p in enumerate(w["parents"]) if p >= 0}
               == {1, 2} for w in worlds)
    records = read(out, f"lag-{seed}-contacts")
    board = mendel.grow(mendel.write(seed, 2))
    rng = random.Random(seed + 823)
    bg = [rng.randrange(2) for _ in range(8)]
    warm = records["passive"]
    assert [r["base"] for r in warm["log"]] == bg[:4]
    passive = [warm] * len(worlds)
    shuffled = passive
    for offset, key in [(0, "one"), (4, "two")]:
        schedule = bg[offset:offset+4]
        passive = offline(board, [
            dict(world=w, mode="passive", saved=r["saved"], backgrounds=schedule)
            for w, r in zip(worlds, passive, strict=True)])
        # Replay rotates the flash address while preserving measured arrivals.
        shuffled = offline(board, [
            dict(saved=r["saved"], replay=a["log"])
            for r, a in zip(shuffled, records[key], strict=True)])
        for p, a in zip(passive, records[key], strict=True):
            for row, changes in [(p, 4), (a, 1)]:
                assert [e["base"] for e in row["log"]] == schedule
                for event in row["log"]:
                    assert sum(x != event["base"] for x in event["flash"]) == changes
                    assert len(event["arrivals"]) == 2

    result = {"backgrounds": bg}
    for mode, rows in [("active", records["two"]), ("passive", passive),
                       ("rotated", shuffled)]:
        pred = offline(board, [dict(saved=r["saved"], questions=qs) for r in rows], True)
        if mode == "active":
            assert pred == read(out, f"lag-{seed}-predictions")
        result[mode] = dict(totals(pred, worlds, qs),
                            distinct=len({json.dumps(x) for x in pred}))
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for the replay checks")
    folder = Path(sys.argv[1])
    for name in ("lag-worlds", "lag-scores", "scores"):
        assert read(folder, name) == read(ROOT / "escher/dream", name), name
    for s in SEEDS:
        print(s, json.dumps(compare(folder, s)), flush=True)
