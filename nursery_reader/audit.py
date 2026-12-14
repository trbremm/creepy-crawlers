"""Audit the same 16 shadow observations with and without updating estimates."""
from copy import deepcopy
import json
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from nursery import life, store
from nursery.check import train


def compare(home, seed, room):
    train(home, 1, seed)
    for _ in range(24):
        store.step(home, opt=room)
    store.step(home, "shadow", packet=dict(contract=life.LAG, origin="audit", memory=None))
    trial = deepcopy(store.view(home)["experiment"]["memory"])
    frames = [store.step(home, opt=room) for _ in range(16)]
    gate = store.view(home)["shadow"]

    def errors(rows, memory):
        values = []
        for r in rows:
            pred = life.forecast("lag", memory, r["prior"])
            values.append(abs(r["delta"] - pred))
            life.learn("lag", memory, r["prior"], r["delta"])
        return mean(values)

    updating = errors(frames, trial)
    incumbent = mean(abs(r["error"]) for r in frames)
    store.step(home, "activate" if gate["eligible"] else "retire")
    future = [store.step(home, opt=room) for _ in range(8)]
    return dict(seed=seed, room=room, eligible=gate["eligible"],
                frozen=[gate["base"], gate["trial"]], updating=[incumbent, updating],
                deployed=mean(abs(r["error"]) for r in future), replay_fitted=errors(future, trial))


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        rows = [compare(Path(tmp)/str(i)/str(seed), seed, room)
                for i, room in enumerate((dict(delay=False), dict(slope=0), dict(delay=True)))
                for seed in (17, 107, 137)]
    path = Path(__file__).with_name("audit.json")
    if path.exists():
        assert json.loads(path.read_text()) == rows
    else:
        path.write_text(json.dumps(rows, indent=2)+"\n", encoding="utf8")
    for row in rows:
        print(row)
