"""Let a public trail select a simulated light forecast. No physical inputs."""
from itertools import pairwise
import json
from pathlib import Path
import shutil
from statistics import mean
from tempfile import TemporaryDirectory

from nursery import life, store
from nursery.check import train
from .__main__ import event, read, DRIVER


def infer(script, history, reverse=False):
    rows = []
    for a, b in pairwise(history[-17:]):
        row = event(a, b)
        if row:
            if reverse:
                row["word"] = row["word"][::-1]
                row["x"] = int(row["word"][1])
            rows.append(row)
    q = read(script, rows)
    # Only the two existing, admitted nursery contracts may be proposed.
    rules = q["rules"]
    return rules, {"0101": life.PORT, "0011": life.LAG}.get(rules[0]) if len(rules) == 1 else None


def trial(root, script, seed, room):
    source = root / "source"
    train(source, 1, seed)
    for _ in range(24):
        store.step(source, opt=room)
    history = [{k: r[k] for k in ("accepted", "delta")} for r in store.view(source)["history"]]
    rules, chosen = infer(script, history)
    _, wrong = infer(script, history, True)
    results, matched = {}, None
    for name, contract in (("removed", None), ("reversed", wrong), ("fixed", life.LAG),
                           ("reader", chosen), ("restored", infer(script, history)[1])):
        home = root / name
        shutil.copytree(source, home)
        offered = contract is not None and contract != life.PORT
        if offered:
            store.step(home, "shadow", packet=dict(contract=contract, origin="timing test", memory=None))
        frames = [store.step(home, opt=room) for _ in range(16)]
        shadow = store.view(home)["shadow"]
        if offered:
            store.step(home, "activate" if shadow["eligible"] else "retire")
        fresh = [store.step(home, opt=room) for _ in range(8)]
        observations = [(r["accepted"], r["delta"]) for r in frames + fresh]
        if matched is None:
            matched = observations
        assert matched == observations
        version = store.replay(home)["generation"]
        results[name] = dict(offered=offered, generation=version,
                             mae=round(mean(abs(r["error"]) for r in fresh), 5))
    assert results["reader"] == results["restored"]
    return dict(seed=seed, room=room, rules=rules, arms=results)


def main():
    report = []
    with TemporaryDirectory() as tmp:
        script = Path(tmp) / "reader.mjs"
        script.write_bytes((Path(__file__).resolve().parents[1] / "docs/dreamwalker/mind.js").read_bytes() + DRIVER)
        for room in (dict(slope=0), dict(delay=False), dict(delay=True)):
            for seed in (17, 107, 137):
                result = trial(Path(tmp)/str(len(report)), script, seed, room)
                report.append(result)
                print(result, flush=True)
    file = Path(__file__).with_name("selection.json")
    if file.exists():
        assert json.loads(file.read_text()) == report
    else:
        file.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
