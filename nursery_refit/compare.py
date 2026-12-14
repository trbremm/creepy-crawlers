"""Run python -m nursery_refit.compare from the project root. Simulation only."""
from copy import deepcopy
import json
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from nursery import life, store
from nursery.check import train


def observe(home, slope, n):
    return [store.step(home, opt=dict(delay=True, slope=slope)) for _ in range(n)]


def compare(root, seed, during, after):
    home = root / "start"
    train(home, 1, seed)
    observe(home, 1, 24)
    store.step(home, "shadow")
    frozen = store.view(home)["experiment"]["memory"]
    pairs = observe(home, during, 16)
    tested = store.view(home)
    assert tested["age"] == 64 and tested["experiment"]["memory"] == frozen
    store.step(home, "retire")
    observe(home, after, 4)
    snapshot = Path(store.checkpoint(home))
    result = dict(seed=seed, during=during, after=after, original=tested["shadow"])
    common = None
    for name in ("frozen", "refit"):
        target = root / name
        store.recover(home, snapshot, target)
        memory = deepcopy(frozen)
        if name == "refit":
            for pair in pairs:
                assert pair["accepted"] and pair["delta"] is not None
                life.learn("lag", memory, pair["prior"], pair["delta"])
        packet = dict(contract=life.LAG, memory=memory, origin="manual reoffer")
        store.step(target, "shadow", packet=packet)
        proposal = store.view(target)["experiment"]
        assert proposal["replay_ages"] == [65, 66, 67, 68]
        assert proposal["memory"] == memory and proposal["n"] == 0
        try:
            store.step(target, "activate")
        except ValueError as exc:
            assert "eight fresh pairs" in str(exc)
        else:
            raise AssertionError("Reoffer inherited eligibility")
        rows = observe(target, after, 8)
        state = store.view(target)
        assert state["experiment"]["memory"] == memory
        active = (state["memory"], state["active"], state["plant"],
                  [{k:v for k,v in row.items() if k != "trial"} for row in rows])
        if common is not None:
            assert active == common
        common = active
        score = state["shadow"]
        assert score["n"] == 8
        if score["eligible"]:
            store.step(target, "activate")
            assert store.view(target)["memory"] == memory
        assert store.replay(target)["generation"] == 1 + score["eligible"]
        result[name] = dict(score, replay=proposal["replay"],
                            errors=[abs(r["trial"]-r["delta"]) for r in rows])
    return result


if __name__ == "__main__":
    results = []
    for during, after in [(1, 1), (0, 0), (0, 1), (1, 0)]:
        group = []
        for seed in range(1821, 1824):
            with TemporaryDirectory() as tmp:
                group.append(compare(Path(tmp), seed, during, after))
        results.extend(group)
        print(during, after, [(k, round(mean(r[k]["trial"] for r in group), 4),
                              sum(r[k]["eligible"] for r in group))
                             for k in ("original", "frozen", "refit")])
    Path(__file__).with_name("results.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf8")
