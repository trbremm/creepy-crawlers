"""Run the first BrownianMotion panel in a fresh directory, local simulation only."""
import gzip
import json
import math
from pathlib import Path
import sys

from mendel.brownian import draw
from mendel import curious
from .curious import worker

GOAL = "shake things up and create random brains looking for interesting accidents"


def save(path, data):
    raw = json.dumps(data, allow_nan=False, sort_keys=True).encode()
    path.write_bytes(gzip.compress(raw, mtime=0))


def trial(out, seed, samples):
    card = draw(seed)
    name = str(seed or "stock")
    board = curious.grow(card)
    xyz = board["geometry"]["xyz"]
    x, y = [sum((xyz[b][j]-xyz[a][j])/length for a,b,length in board["bonds"])
            for j in range(2)]
    birth = math.degrees(math.atan2(y, x))

    def run(history, **kwargs):
        return worker([dict(board=board, samples=history, **kwargs)])[0]

    live = run(samples)
    save(out / f"{name}.json.gz", dict(seed=seed, genome=card, initial=None,
                                      birth_deg=birth, live=live))
    first = run(samples[:40])
    resumed = run(samples[40:], saved=first["state"])
    cut = run(samples, cut={"memory": True})
    save(out / f"{name}-control.json.gz", dict(checkpoint=first, cut=cut))
    if (run(samples) != live or first["rows"] + resumed["rows"] != live["rows"]
            or resumed["state"] != live["state"]):
        raise AssertionError("fresh or resumed mismatch")
    rows = live["rows"]
    if rows[:20] != cut["rows"][:20] or any(r["familiar"] for r in cut["rows"]):
        raise AssertionError("cut mismatch")
    def offset(r):
        return math.remainder(math.degrees(r["heading"])-birth, 360)
    peak = max(range(len(rows)), key=lambda i: abs(offset(rows[i])))
    return dict(name=name, cloud=card["founder"]["cloud"], birth=birth,
                initial_error=offset(rows[0]), peak=peak, offset=offset(rows[peak]),
                last=offset(rows[-1]), min_speed=min(r["speed"] for r in rows),
                cut_max=max(abs(offset(r)) for r in cut["rows"]),
                exact_restart=True, exact_repeat=True)


def main(out):
    out.mkdir()
    samples = [dict(t=i/10, light=20, velocity=[.05 if 20 <= i < 40 else 0, 0])
               for i in range(160)]
    save(out / "inputs.json.gz", dict(goal=GOAL, samples=samples))
    failed = False
    with (out / "panel.jsonl").open("x", encoding="utf8", newline="\n") as f:
        for seed in [None, *range(1701, 1713)]:
            try:
                result = trial(out, seed, samples)
            except Exception as exc:
                result = dict(seed=seed, genome=draw(seed), error=type(exc).__name__)
                failed = True
                print(exc, file=sys.stderr)
            print(json.dumps(result, allow_nan=False), file=f, flush=True)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
