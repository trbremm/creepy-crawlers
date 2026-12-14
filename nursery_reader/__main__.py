"""Run python -m nursery_reader from the project root with both Git objects present."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from nursery import store


SOURCE = "55d692d1404d06adfa3bf531945a3c91e1447d46:docs/dreamwalker/mind.js"
DRIVER = b"""
const q = question('Which move predicts brightening?', JSON.parse(process.argv[2]))
console.log(JSON.stringify({rules:q.alternatives, ask:q.next??null}))
"""


def read(script, rows):
    return json.loads(subprocess.check_output(
        ["node", script, json.dumps(rows, separators=(",", ":"))]))


def episode(home, word, delay, seed, **last):
    store.create(home, rng=seed)
    for _ in range(2):
        store.step(home, opt=dict(passive=True, delay=delay))
    for i, bit in enumerate(word, 1):
        switches = last if i == len(word) else {}
        store.step(home, opt=dict(request=2*int(bit)-1, delay=delay, **switches))
    return [{k: row[k] for k in ("age", "accepted", "delta")}
            for row in store.view(home)["history"][2:]]


def sign(move):
    return {-1: "0", 1: "1"}.get(move)


def event(a, b):
    p, x = sign(a["accepted"]), sign(b["accepted"])
    if p is None or x is None or b["delta"] is None:
        return None
    return dict(word=p+x, t=2, x=int(x), y=int(b["delta"] > 5))


def forecast(table, a, b, swap=False):
    p, x = sign(a["accepted"]), sign(b["accepted"])
    if p is None or x is None:
        return None
    return int(table[2*(int(p) ^ swap)+int(x)])


def run(root, script, delay):
    rows, trace = [], []

    def observe(word):
        a, b = episode(root/word, word, delay, 17)
        rows.append(event(a, b))
        q = read(script, rows)
        trace.append(dict(pair=word, age=b["age"], delta=round(b["delta"], 3),
                          y=rows[-1]["y"], **q))
        return q

    observe("00")
    q = observe("11")
    assert len(q["rules"]) == 4 and q["ask"] == "01"
    while q["ask"]:
        q = observe(q["ask"])
    table, = q["rules"]

    # Freeze before generating tests. Predict without passing the current delta.
    fresh = []
    for seed in (71, 83):
        frames = episode(root/str(seed), "100110100110", delay, seed)
        for a, b in zip(frames, frames[1:]):
            now = dict(accepted=b["accepted"])
            guess = forecast(table, a, now)
            swapped = forecast(table, a, now, True)
            row = event(a, b)
            fresh.append(dict(seed=seed, age=b["age"], pair=row["word"],
                              predicted=guess, swapped=swapped, actual=row["y"]))
    cases = {}
    for name, opt in [("free", {}), ("blocked", dict(blocked=True)),
                      ("shade", dict(shade=True)), ("refused", dict(expired=True))]:
        a, b = episode(root/name, "01", delay, 71, **opt)
        cases[name] = dict(accepted=b["accepted"], delta=round(b["delta"], 3),
                           predicted=forecast(table, a, b), actual=int(b["delta"] > 5))
    return dict(trace=trace, table=table, fresh=fresh, cases=cases,
                hits={k:sum(r[k] == r["actual"] for r in fresh)
                      for k in ("predicted", "swapped")})


def main():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        script = folder/"mind.mjs"
        script.write_bytes(subprocess.check_output(["git", "show", SOURCE]) + DRIVER)
        results = {name:run(folder/name, script, delay)
                   for name, delay in [("first", False), ("second", True)]}
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
