"""Run the original school unmodified and audit the paired action logs. Python -m escher.dream.search.audit805"""
import json
from itertools import product
from pathlib import Path
from time import perf_counter

from pandora import dream_search as school

HERE = Path(__file__).parent
original = school.offline


def audit(name, family, seed):
    panels = list(product(family, repeat=4))
    replays = []

    def observe(board, jobs, world=False):
        result = original(board, jobs, world)
        if world and "replay" in jobs[0] and jobs[0]["budget"] == 6:
            for j, r in zip(jobs, result, strict=True):
                assert school.actions(r) == j["replay"]
                assert all(a["value"] == int(j["rooms"][a["i"]][len(a["keys"])-2])
                           for a in r["log"])
            replays.append([school.actions(r) for r in result])
        return result

    school.offline = observe
    try:
        run = school.trial(seed, panels)
    finally:
        school.offline = original
    prior = json.loads((HERE / (name + ".json")).read_bytes())
    assert prior["worlds"] == list(map(list, panels))
    assert json.loads(json.dumps(run)) == prior["runs"][str(seed)]
    assert len(replays) == 2
    plans = [school.actions(dict(log=x)) for x in run["logs"]]
    arms = run["arms"]
    groups = {}
    for i, world in enumerate(panels):
        donor = panels.index(world[1:] + world[:1])
        assert replays[1][i] == plans[donor]
        assert plans[i][0] == plans[donor][0]
        mismatch = run["logs"][i][0]["error"]
        s = groups.setdefault(str(mismatch), dict(n=0, changed=0, win=0, loss=0, delta=0))
        a, b = [arms[k]["hits"][i] for k in ("branch", "yoked")]
        s["n"] += 1
        s["changed"] += plans[i] != plans[donor]
        s["win"] += a == 12 and b < 12
        s["loss"] += b == 12 and a < 12
        s["delta"] += a-b
    return dict(name=name, seed=seed, fixed=school.fixed(panels), firstError=groups,
                exact={k:v["exact"] for k,v in arms.items()})


if __name__ == "__main__":
    start = perf_counter()
    results = []
    for name, family in [("primary", school.FAMILY), ("late", ("111","101","100","110"))]:
        for seed in school.SEEDS:
            results.append(audit(name, family, seed))
            print(results[-1], flush=True)
    (HERE / "audit805.json").write_text(json.dumps(results, indent=2)+"\n")
    print("seconds", perf_counter()-start)
