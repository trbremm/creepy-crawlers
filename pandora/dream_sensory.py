"""Diagnostic comparison of opposed shifts through the inherited sensory map."""
import copy
import json
import sys
import numpy as np
from volumes.dream_pruning import SensorySleeper
from .dream_pruning import (PATH,DIR,OUT,FRESH,NEW,FOUNDERS,restore,disconnect,
                            dream_pruning,quiet,frozen,save,TOUCH)
from .dream_coverage import project


def run():
    disconnect()
    primary = [json.loads((PATH/name).read_bytes()) for name in ("fresh.json","previous.json")]
    card = dream_pruning.shifts(primary[0]["genome"])
    board = dream_pruning.grow_shifts(card)
    records = []
    for case in NEW+FOUNDERS+FRESH:
        seed,target = case
        folder = PATH if case in NEW else DIR if case in FRESH else OUT
        for swap in (0,1):
            original,c = restore(board,folder/"checkpoints"/f"{seed}_{swap}_288.npz",SensorySleeper)
            ref = next(x["arms"] for p in primary for x in p["records"]
                       if x["seed"]==seed and x["swap"]==swap)
            base = ref["before"]
            keys = []
            history = original.gate.stationary.copy()
            for angle in (np.arange(12)+.5)*np.pi/6:
                history[1] = (.06*np.cos(angle),.06*np.sin(angle))
                for touch in TOUCH[:2]:
                    history[0] = touch
                    keys.extend(original.gate.tissue.key(history,m) for m in original.gate.motors)
            keys = np.array(keys)
            missing = np.sum(project(original.memory[0].T,keys)**2)
            result = dict(seed=seed,swap=swap,fresh=case in NEW)
            for arm in ("aligned","offset"):
                reader = copy.deepcopy(original)
                reader.offset = arm=="offset"
                fields = reader.fields()
                remaining = np.sum(project(fields,keys)**2)
                r = quiet(reader,arm,False)
                check = quiet(copy.deepcopy(original),arm,True)
                assert np.array_equal(r.memory,check.memory) and np.array_equal(r.rows,check.rows)
                ring,good,_ = frozen(r,c,original.gate.rng.bit_generator.state)
                result[arm] = dict(coverage=float(1-remaining/missing),ring=ring.tolist(),
                    changed=int((ring!=base["ring"]).sum()),lost=int((base["success"]&~good).sum()),
                    both=int(good.sum()),removed=np.setdiff1d(original.rows,r.rows).tolist())
            records.append(result)
    return dict(genome=card,records=records)


if __name__=="__main__":
    report = run()
    path = PATH/"sensory.json"
    if "--check" in sys.argv:
        assert json.loads(path.read_bytes())==report
    else:
        save(path,report)
    for fresh in (True,False):
        for arm in ("aligned","offset"):
            rr = [x[arm] for x in report["records"] if x["fresh"]==fresh]
            print(fresh,arm,np.mean([r["coverage"] for r in rr]),
                  *(sum(r[k] for r in rr) for k in ("changed","lost","both")))
