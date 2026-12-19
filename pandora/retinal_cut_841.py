"""#841. Replay the same unmarked body path through the original arena."""
import json
from time import perf_counter
from pathlib import Path
from .genesis_inquiry import HERE, EDIT, ONSET, digest, fork, worker, first

FIELDS = ("eye", "steer", "requested", "reply", "join")


def compare(call, archive, onset):
    scene = dict(stream=EDIT + [None]*(onset-len(EDIT)), cue="M", start=[0.]*8,
                 food=[], ticks=ONSET+12)
    blank = call(arena=scene)["trace"]
    visible = [[m] for m in archive["markers"]]
    live = [call(arena=dict(scene, food=m))["trace"] for m in visible]
    hashes = archive["native"]["hashes"] if onset == len(EDIT) else [
        row["hash"] for row in archive["views"]]
    for trace, expected in zip(live, hashes, strict=True):
        assert all(digest([t[k] for t in trace]) == v for k, v in expected.items())

    # Baseline, both marker sides, both retinal cuts. In bug_arena.mjs
    # only bug.eyes reads food. Strip that input at fixed incoming poses.
    paths = [[] for _ in range(5)]
    saved = [None]*5
    for tick, baseline in enumerate(blank):
        body = saved[0]["body"] if tick else None
        for j, food in enumerate([[], *visible, [], []]):
            if tick:
                saved[j]["body"] = body
            out = call(arena=dict(scene, ticks=1, checkpoint=True, resume=saved[j],
                                  food=food, stream=scene["stream"][tick:tick+1]))
            paths[j].append(out["trace"][0])
            saved[j] = out["state"]
        assert paths[0][-1] == baseline
    assert paths[3] == paths[4] == blank

    def delta(a, b):
        return {key: first(a, b, key) for key in FIELDS}

    def panel(paths):
        scores = {}
        for label, rows in archive["rows"].items():
            # Paired differences at fixed nuisance, no fitted side decoder.
            pairs = [[paths[m] for h, q, m in sorted(rows) if q == nuisance]
                     for nuisance in (0, 1)]
            scores[label] = dict(
                steering_pairs=sum(first(*p, "steer") is not None for p in pairs),
                recall_hits=sum(paths[m][onset]["reply"] == archive["targets"][h]
                                for h, q, m in rows))
        return dict(first=delta(*paths), scores=scores,
                    at_cue=[p[onset]["reply"] for p in paths],
                    hashes=[{k:digest([r[k] for r in p]) for k in FIELDS} for p in paths])

    return dict(onset=onset, free=panel(live), matched=panel(paths[1:3]),
                cut=panel(paths[3:]), blank=digest(blank),
                vs_blank=[delta(t, blank) for t in live])


if __name__ == "__main__":
    start = perf_counter()
    archive = json.loads((HERE/"results/2026-12-18/2033-inquiry-port.json").read_bytes())
    state, n = fork()
    assert digest(state) == archive["state"] and n == archive["different"]
    with worker(state) as call:
        data = [compare(call, archive, t) for t in (len(EDIT), ONSET)]
    for row in data:
        for name in ("free", "matched", "cut"):
            arm = row[name]
            print(row["onset"], name, arm["first"], arm["scores"], arm["at_cue"])
    path = Path(__file__).with_suffix(".json")
    if path.exists():
        assert json.loads(path.read_bytes()) == data
    else:
        with path.open("x", encoding="utf8") as f:
            json.dump(data, f, indent=2, allow_nan=False)
            f.write("\n")
    print("seconds", round(perf_counter()-start, 1))
