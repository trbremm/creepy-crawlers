"""Audit saved choices independently, including a cold restart from disk."""
import gzip
import json
from collections import defaultdict
import numpy as np
from .associative_explorer import OUT, TASKS, read, restore, search, reserved


def verify():
    frozen = read(OUT/"frozen.json")
    scores = read(OUT/"results.json")
    worlds = {k:np.array(read(OUT/f"{k}.json")["table"]) for k in TASKS}
    restored = {k:list(map(restore,frozen[k])) for k in TASKS}
    groups = defaultdict(list)
    unique = set()
    for task in TASKS:
        for state in frozen[task]:
            assert all(not reserved(p) for h in state["history"] for p in h["path"])
    with gzip.open(OUT/"panels.jsonl.gz","rt") as f:
        for line in f:
            rec = json.loads(line)
            t,n,i,s = [rec[k] for k in ("task","line","design","seed")]
            assert (t,n,i,s) not in unique
            unique.add((t,n,i,s))
            board = worlds[t][i]
            other = TASKS[1-TASKS.index(t)]
            replay = search(board,restored[t][n],restored[other][n],s,n)
            assert json.loads(json.dumps(replay)) == rec["arms"]
            assert set(replay) == set(scores[t])
            for arm,trial in replay.items():
                p = trial["path"]
                assert p[:4] == replay["random"]["path"][:4]
                assert len(set(p)) == len(p) == 6
                costs = [sum(board[x][:2]) for x in p]
                wins = [int(np.argmin(costs[:m])) for m in (4,5,6)]
                assert trial["chosen"] == wins
                held = np.stack([worlds[t][4:,a,b,:2].sum(axis=1)*15 for a,b in p])
                groups[t,arm].append([*held[wins],held.min(axis=0)])
    assert len(unique)==1024
    for (t,k),rows in groups.items():
        assert len(rows)==512
        y = np.array(rows).mean(axis=0)
        np.testing.assert_allclose(y[2],scores[t][k]["exam"],atol=1e-10,rtol=0)
        np.testing.assert_allclose(y.mean(axis=1),[scores[t][k][name] for name in
                                   ("four","five","six","best")],atol=1e-10,rtol=0)
    print("Verified",len(unique),"paired panels,",sum(map(len,groups.values())),"searches")


if __name__=="__main__":
    verify()
