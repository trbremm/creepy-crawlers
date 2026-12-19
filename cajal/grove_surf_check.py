"""Verify the stored comparisons independently of the training driver."""
import json
import math
from pathlib import Path


def data(v, name):
    return json.loads(Path(f"kraken/results/surf-v{v}/{name}.json").read_bytes())


def check():
    ring = data(2, "ring")
    for t, n in [(0, 0), (3, 0), (4, 1609), (64, 1620), (256, 1620)]:
        rows = [r for r in ring if r["condition"] == "isolated" and r["t"] == t]
        assert len(rows) == 6 and sum(r["peak"] for r in rows) == n
        if t < 4:
            assert all(r["ties"] == 270 for r in rows)
        if t == 256:
            assert all(r["swap"]["correct"] == 0 and r["erase"]["ties"] == 270 for r in rows)
    for i in range(3):
        q = data(2, f"body{i}")
        assert len(q) == 12 and len({r["tape"] for r in q}) == 1
        for j in (4, 7):
            assert (q[0]["torque"][j]-q[1]["torque"][j])*(q[2]["torque"][j]-q[3]["torque"][j]) < 0
    for name in ("stream", "linear"):
        rows = [r for r in data(5, name) if r["n"] == 128]
        assert len({tuple(r["order"]) for r in rows}) == 24
        for r in rows:
            for tests in [r["triples"], *(p["tests"] for p in r["moved"])]:
                assert len({(x["a"], x["b"], x["c"]) for x in tests}) == 35
                assert sum(x["even"] for x in tests) == 9
                assert all(x["ok"] == (name == "stream" or not x["even"]) for x in tests)
    for world in [1, -1]:
        assert data(5, f"school{world}") == data(5, f"school4_{world}")
    pilot = data(5, "wake")
    rerun = [r for r in data(5, "practice1") if r["rounds"] == 4 and r["t"] == 128]
    assert pilot == [{k: r[k] for k in pilot[0]} for r in rerun]
    def key(r):
        return tuple(r[k] for k in ("id", "t", "world", "k", "rounds"))
    groups = {}
    for kind in ("practice", "match"):
        full = [r for i in range(3) for r in data(5, f"{kind}{i}")]
        cut = [r for r in full if r["isolateSurf"]]
        assert len(cut) == (216 if kind == "practice" else 0)
        assert all(r["motion"] == 0 and not r["forecast"] and not any(r["delta"]) for r in cut)
        q = {key(r): r for r in full if not r["isolateSurf"]}
        assert len(q) == 216
        groups[kind] = q
        for r in q.values():
            assert r["out"][r["y"]] == max(r["out"])
            assert r["forecast"] and r["motion"] > 0
            assert r["motor"] == (abs(r["delta"][r["y"]]) == max(map(abs, r["delta"])))
        for n in (4, 128):
            s = [r for r in q.values() if r["rounds"] == n]
            print(kind, n, sum(r["motor"] for r in s), len(s),
                  "absolute work difference", sum(abs(r["work"]-r["baseWork"]) for r in s))
    for k, r in groups["match"].items():
        ref = groups["practice"][(*k[:-1], 132-k[-1])]
        assert abs(math.hypot(*r["out"])-math.hypot(*ref["out"])) < 1e-12
        assert r["baseWork"] == ref["baseWork"]
    print("Stored controls agree")


if __name__ == "__main__":
    check()
