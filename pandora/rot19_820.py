"""Independent frozen panel intervention #820. Run python -B -m pandora.rot19_820."""
from itertools import combinations
import json
from time import perf_counter

from .escher_wings import cases, worker, stretch, ROOT, SEEDS
from .escher_branches import attach


def scramble(source):
    # First unequal-bit swap preserving both bit count and adjacent 11
    # count. Interpolation adds factor-1 pixels per such adjacency.
    for i, j in combinations(range(len(source)), 2):
        candidate = source.copy()
        candidate[i], candidate[j] = source[j], source[i]
        if candidate in (source, source[::-1], candidate[::-1]):
            continue
        if sum(stretch(candidate, 2)) == sum(stretch(source, 2)):
            return candidate
    raise ValueError(f"No nondegenerate swap for {source}")


def arms(rows):
    frames = [r["frame"] for r in rows]
    invalid, repaired, flip = [], [], []
    for r, f in zip(rows, frames, strict=True):
        badge = scramble(f["badge"])
        witness = stretch(badge[::r["sign"]], r["factor"])
        assert sum(badge) == sum(f["badge"])
        assert sum(witness) == sum(f["witness"])
        invalid.append(dict(f, badge=badge))
        repaired.append(dict(f, badge=badge, witness=witness))
        flip.append(dict(f, badge=f["badge"][::-1]))
    hidden = [dict(f, witness=[0]*len(f["witness"])) for f in frames]
    return dict(original=(frames, {}), bridge=(frames, dict(bridge=True)),
                axis=(frames, dict(mute="axis")), hidden=(hidden, {}),
                scramble=(invalid, dict(bridge=True)), reverse=(flip, dict(bridge=True)),
                repaired=(repaired, dict(bridge=True)))


def assess(rows, replies):
    exact = [p["ink"]==r["target"] for p,r in zip(replies,rows,strict=True)]
    return dict(exact=sum(exact), pairs=sum(a and b for a,b in zip(exact[::2],exact[1::2])),
                opposite=sum(p["ink"]==rows[i^1]["target"] for i,p in enumerate(replies)),
                abstain=sum(p["plan"]["choice"]==0 for p in replies),
                blank=sum(not any(map(any,p["ink"])) for p in replies))


def main():
    start = perf_counter()
    folder = ROOT/"escher/wings"
    rows = list(cases())
    assert rows == json.loads((folder/"cases.json").read_bytes())
    tests = arms(rows)
    jobs = [dict(frames=f, cut=c) for f,c in tests.values()]
    for seed in SEEDS:
        spec = attach(folder, seed)
        replies = dict(zip(tests,worker(spec,jobs),strict=True))
        scores = {k:assess(rows,v) for k,v in replies.items()}
        print(json.dumps(dict(seed=seed,scores=scores)), flush=True)
        assert replies["original"] == json.loads((folder/f"{seed}-trace.json").read_bytes())["live"]
        assert replies["bridge"] == json.loads((folder/f"{seed}-branches.json").read_bytes())[0]
        assert worker(spec,[jobs[1],jobs[4]]) == [replies["bridge"],replies["scramble"]]
    print(f"elapsed seconds {perf_counter()-start:.2f}")


if __name__ == "__main__":
    main()
